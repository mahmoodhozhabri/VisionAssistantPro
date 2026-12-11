# -*- coding: utf-8 -*-
import os
import sys
import threading
import logging
import base64
import time
import subprocess
import wave
import wx

import addonHandler
import config as nvda_config
import ui
import core

from concurrent.futures import ThreadPoolExecutor

try:
	import fitz
except ImportError:
	fitz = None

from .. import vision_config
from .. import plugin_state
from ..ai.core import AIHandler, is_ai_error, ai_error_message, is_server_busy_error
from ..ai.providers.gemini import GeminiHandler
from ..ai.ocr import ChromeOCREngine
from ..ai.translation import GoogleTranslator
from ..utils.system import (
	clean_markdown,
	get_mime_type,
	show_error_dialog,
	get_file_path,
	is_rtl_text,
	markdown_to_html,
	_is_failed_ocr_page,
	OCRProgressStore,
	ocr_cache_key,
	TEXT_EXTENSIONS,
	split_page_separators,
)
from ..utils.media_capture import GeminiLiveTTS
from ..prompt_utils import get_prompt_text, apply_prompt_template

log = logging.getLogger(__name__)

addonHandler.initTranslation()


class ChatDialog(wx.Dialog):
	instance = None

	def __init__(self, parent, file_path):
		super().__init__(
			parent,
			# Translators: Title of the chat dialog
			title=_("Ask about Document"),
			size=(600, 500),
			style=wx.DEFAULT_DIALOG_STYLE | wx.RESIZE_BORDER,
		)
		ChatDialog.instance = self
		self.file_path = file_path
		self.file_uri = None
		self.mime_type = get_mime_type(file_path)
		self.history = []

		sizer = wx.BoxSizer(wx.VERTICAL)
		# Translators: Label showing the analyzed file name
		lbl_info = wx.StaticText(self, label=_("File: {name}").format(name=os.path.basename(file_path)))
		sizer.Add(lbl_info, 0, wx.ALL, 5)
		self.display = wx.TextCtrl(self, style=wx.TE_MULTILINE | wx.TE_READONLY | wx.TE_RICH2)
		sizer.Add(self.display, 1, wx.EXPAND | wx.ALL, 10)
		# Translators: Status message while uploading
		self.display.SetValue(_("Uploading to AI...\n"))

		input_sizer = wx.BoxSizer(wx.HORIZONTAL)
		input_sizer.Add(
			# Translators: Label for the chat input field
			wx.StaticText(self, label=_("Your Question:")), 0, wx.ALIGN_CENTER_VERTICAL | wx.RIGHT, 5
		)
		self.input = wx.TextCtrl(self, style=wx.TE_PROCESS_ENTER, size=(-1, 30))
		self.input.Bind(wx.EVT_TEXT_ENTER, self.on_send)
		input_sizer.Add(self.input, 1, wx.EXPAND | wx.RIGHT, 5)

		# Translators: Button to send message in a chat dialog
		self.btn_send = wx.Button(self, label=_("Send"))
		self.btn_send.Bind(wx.EVT_BUTTON, self.on_send)
		self.btn_send.Disable()
		input_sizer.Add(self.btn_send, 0)
		sizer.Add(input_sizer, 0, wx.EXPAND | wx.ALL, 10)
		self.SetSizer(sizer)
		self.Bind(wx.EVT_CLOSE, self.on_close)
		self.Bind(wx.EVT_CHAR_HOOK, self._on_char_hook)
		threading.Thread(target=self.init_upload, daemon=True).start()

	def _on_char_hook(self, event):
		# There is no Cancel button, so wx does not map Escape to closing.
		if event.GetKeyCode() == wx.WXK_ESCAPE:
			self.Close()
			return
		event.Skip()

	def on_close(self, event):
		if getattr(self, "mistral_file_id", None):
			threading.Thread(
				target=AIHandler.delete_mistral_file, args=(self.mistral_file_id,), daemon=True
			).start()
		ChatDialog.instance = None
		self.Destroy()

	def init_upload(self):
		try:
			p = nvda_config.conf["VisionAssistant"]["active_provider"]
			if AIHandler.is_gemini():
				uri = GeminiHandler.upload_for_chat(self.file_path, self.mime_type)
				if uri and not is_ai_error(str(uri)):
					self.file_uri = uri
					wx.CallAfter(self.on_ready)
				else:
					# Translators: Error message shown when uploading a video file fails.
					err_msg = ai_error_message(str(uri)) if uri else _("Upload failed.")
					wx.CallAfter(show_error_dialog, err_msg)
					wx.CallAfter(self.Close)
			elif p == "mistral" and "pdf" in self.mime_type.lower():
				file_id, url_or_err = AIHandler.upload_to_mistral_for_chat(self.file_path)
				if file_id:
					self.mistral_file_id = file_id
					self.file_uri = url_or_err
					wx.CallAfter(self.on_ready)
				else:
					err_msg = (
						ai_error_message(url_or_err)
						if url_or_err and is_ai_error(str(url_or_err))
						else _("Upload failed.")
					)
					wx.CallAfter(show_error_dialog, err_msg)
					wx.CallAfter(self.Close)
			else:
				try:
					with open(self.file_path, "rb") as f:
						self.file_data = base64.b64encode(f.read()).decode("utf-8")
					wx.CallAfter(self.on_ready)
				except Exception as e:
					wx.CallAfter(show_error_dialog, str(e))
					wx.CallAfter(self.Close)
		except Exception as e:
			wx.CallAfter(show_error_dialog, str(e))
			wx.CallAfter(self.Close)

	def on_ready(self):
		# Translators: Message shown in the chat area when the file is uploaded and the AI is ready to answer questions.
		self.display.AppendText(_("Ready! Ask your questions.\n"))
		self.btn_send.Enable()
		self.input.SetFocus()

	def on_send(self, event):
		msg = self.input.GetValue().strip()
		if not msg:
			return
		self.input.Clear()
		self.display.AppendText(f"You: {msg}\n")
		# Translators: Message shown while processing in a chat dialog
		ui.message(_("Thinking..."))
		threading.Thread(target=self.do_chat, args=(msg,), daemon=True).start()

	def do_chat(self, msg):
		p = nvda_config.conf["VisionAssistant"]["active_provider"]
		if AIHandler.is_gemini():
			f_data = getattr(self, "file_data", None) if not self.file_uri else None
			resp = GeminiHandler.chat(self.history, msg, self.file_uri, self.mime_type, f_data)
			if is_ai_error(str(resp)):
				wx.CallAfter(show_error_dialog, ai_error_message(resp))
				if plugin_state.plugin_instance:
					plugin_state.plugin_instance.current_status = _("Idle")
				return
			if not self.history:
				u_parts = []
				if self.file_uri:
					u_parts.append({"file_data": {"mime_type": self.mime_type, "file_uri": self.file_uri}})
				elif f_data:
					u_parts.append({"inline_data": {"mime_type": self.mime_type, "data": f_data}})
				u_parts.append({"text": msg})
				self.history.append({"role": "user", "parts": u_parts})
			else:
				self.history.append({"role": "user", "parts": [{"text": msg}]})
			self.history.append({"role": "model", "parts": [{"text": resp}]})
		else:
			messages = list(self.history)
			is_pdf = "pdf" in self.mime_type.lower()

			if is_pdf:
				if p == "mistral":
					if not self.history and self.file_uri:
						content = [
							{"type": "text", "text": msg},
							{"type": "document_url", "document_url": self.file_uri},
						]
						messages.append({"role": "user", "content": content})
					else:
						messages.append({"role": "user", "content": msg})
				else:
					doc_text = ""
					parent_dlg = self.GetParent()
					if hasattr(parent_dlg, "page_cache") and parent_dlg.page_cache:
						cached_keys = sorted(parent_dlg.page_cache.keys())
						doc_text = "\n\n".join(parent_dlg.page_cache[k] for k in cached_keys)
					if not doc_text:
						# Translators: Placeholder text used in document chat when the text is still being extracted or is empty.
						doc_text = _("[Text extraction in progress or empty]")

					system_template = get_prompt_text("document_chat_system")
					system_instr = apply_prompt_template(
						system_template,
						[("response_lang", vision_config.get_lang_name("ai_response_language"))],
					)

					if not self.history:
						messages.append(
							{"role": "user", "content": f"{system_instr}\n\nContext content:\n{doc_text}"}
						)
						messages.append(
							{
								"role": "assistant",
								"content": get_prompt_text("document_chat_ack") or "Context received.",
							}
						)
					messages.append({"role": "user", "content": msg})
			else:
				if not self.history and getattr(self, "file_data", None):
					content = [
						{"type": "text", "text": msg},
						{
							"type": "image_url",
							"image_url": {"url": f"data:{self.mime_type};base64,{self.file_data}"},
						},
					]
					messages.append({"role": "user", "content": content})
				else:
					messages.append({"role": "user", "content": msg})

			resp = AIHandler.call(messages)
			if is_ai_error(resp):
				wx.CallAfter(show_error_dialog, ai_error_message(resp))
				if plugin_state.plugin_instance:
					plugin_state.plugin_instance.current_status = _("Idle")
				return

			if is_pdf:
				if p == "mistral":
					if not self.history and self.file_uri:
						self.history.append(
							{
								"role": "user",
								"content": [
									{"type": "text", "text": msg},
									{"type": "document_url", "document_url": self.file_uri},
								],
							}
						)
					else:
						self.history.append({"role": "user", "content": msg})
				else:
					if not self.history:
						self.history.append(
							{"role": "user", "content": f"{system_instr}\n\nContext content:\n{doc_text}"}
						)
						self.history.append(
							{
								"role": "assistant",
								"content": get_prompt_text("document_chat_ack") or "Context received.",
							}
						)
					self.history.append({"role": "user", "content": msg})
			else:
				if not self.history and getattr(self, "file_data", None):
					self.history.append(
						{
							"role": "user",
							"content": [
								{"type": "text", "text": msg},
								{
									"type": "image_url",
									"image_url": {"url": f"data:{self.mime_type};base64,{self.file_data}"},
								},
							],
						}
					)
				else:
					self.history.append({"role": "user", "content": msg})
			self.history.append({"role": "assistant", "content": resp})

		# Translators: Prefix for an AI message line in the Live Assistant history.
		ai_prefix = _("AI: ")
		disp_resp = clean_markdown(resp) if nvda_config.conf["VisionAssistant"]["clean_markdown_chat"] else resp
		wx.CallAfter(self.display.AppendText, f"{ai_prefix}{disp_resp}\n\n")
		core.callLater(0, ui.message, ai_prefix + disp_resp)
		if plugin_state.plugin_instance:
			plugin_state.plugin_instance.current_status = _("Idle")


class RangeDialog(wx.Dialog):
	def __init__(self, parent, total_pages, initial_start=None, initial_end=None, show_ocr_options=True):
		dlg_height = 320 if show_ocr_options else 260
		# Translators: Title of the PDF and document options dialog (range, translation, etc.)
		super().__init__(parent, title=_("Options"), size=(350, dlg_height))
		from_page = 1
		to_page = total_pages
		if initial_start is not None:
			from_page = max(1, min(total_pages, int(initial_start)))
		if initial_end is not None:
			to_page = max(from_page, min(total_pages, int(initial_end)))
		sizer = wx.BoxSizer(wx.VERTICAL)
		sizer.Add(
			# Translators: Label showing total pages found
			wx.StaticText(self, label=_("Total Pages (All Files): {count}").format(count=total_pages)),
			0,
			wx.ALL,
			10,
		)

		# Translators: Box title for page range selection
		box_range = wx.StaticBoxSizer(wx.VERTICAL, self, _("Range"))
		g_sizer = wx.FlexGridSizer(2, 2, 10, 10)
		# Translators: Label for start page
		g_sizer.Add(wx.StaticText(self, label=_("From:")), 0, wx.ALIGN_CENTER_VERTICAL)
		self.spin_from = wx.SpinCtrl(self, min=1, max=total_pages, initial=from_page)
		g_sizer.Add(self.spin_from, 1, wx.EXPAND)
		# Translators: Label for end page
		g_sizer.Add(wx.StaticText(self, label=_("To:")), 0, wx.ALIGN_CENTER_VERTICAL)
		self.spin_to = wx.SpinCtrl(self, min=1, max=total_pages, initial=to_page)
		g_sizer.Add(self.spin_to, 1, wx.EXPAND)
		box_range.Add(g_sizer, 1, wx.EXPAND | wx.ALL, 5)
		sizer.Add(box_range, 0, wx.EXPAND | wx.ALL, 10)

		box_trans = wx.StaticBoxSizer(wx.VERTICAL, self, _("Translation"))
		# Translators: Checkbox to enable translation
		self.chk_trans = wx.CheckBox(self, label=_("Translate Output"))
		box_trans.Add(self.chk_trans, 0, wx.ALL, 5)
		h_sizer = wx.BoxSizer(wx.HORIZONTAL)
		h_sizer.Add(wx.StaticText(self, label=_("Target:")), 0, wx.ALIGN_CENTER_VERTICAL | wx.RIGHT, 5)
		self.cmb_lang = wx.Choice(self, choices=vision_config.TARGET_NAMES)
		curr_t_code = nvda_config.conf["VisionAssistant"]["target_language"]
		t_idx = next((i for i, x in enumerate(vision_config.TARGET_LIST) if x[1] == curr_t_code), 0)
		self.cmb_lang.SetSelection(t_idx)
		h_sizer.Add(self.cmb_lang, 1)
		box_trans.Add(h_sizer, 1, wx.EXPAND | wx.ALL, 5)
		sizer.Add(box_trans, 0, wx.EXPAND | wx.ALL, 10)

		if show_ocr_options:
			# Translators: Label for the checkbox that enables image descriptions during OCR in the extraction dialog
			self.chk_describe_images = wx.CheckBox(self, label=_("Describe images inline during OCR"))
			self.chk_describe_images.SetValue(
				nvda_config.conf["VisionAssistant"].get("describe_images_ocr", True)
			)
			sizer.Add(self.chk_describe_images, 0, wx.ALL | wx.EXPAND, 10)

			from ..utils.system import is_pdf_compression_supported

			if is_pdf_compression_supported():
				# Translators: Checkbox in PDF page range dialog to compress pages before uploading to AI.
				self.chk_compress_pdf = wx.CheckBox(self, label=_("&Compress PDF pages before processing"))
				self.chk_compress_pdf.SetValue(nvda_config.conf["VisionAssistant"].get("compress_pdf_ocr", False))
				sizer.Add(self.chk_compress_pdf, 0, wx.ALL | wx.EXPAND, 10)
			else:
				self.chk_compress_pdf = None
		else:
			self.chk_describe_images = None
			self.chk_compress_pdf = None

		btn_sizer = wx.BoxSizer(wx.HORIZONTAL)
		# Translators: Button to start processing
		btn_ok = wx.Button(self, wx.ID_OK, label=_("Start"))
		btn_ok.SetDefault()
		btn_cancel = wx.Button(self, wx.ID_CANCEL, label=_("Cancel"))
		btn_sizer.Add(btn_ok, 0, wx.RIGHT, 10)
		btn_sizer.Add(btn_cancel, 0)
		sizer.Add(btn_sizer, 0, wx.ALIGN_CENTER | wx.ALL, 10)
		self.SetSizer(sizer)

		self.chk_trans.Bind(wx.EVT_CHECKBOX, self.on_check)
		self.cmb_lang.Disable()

	def on_check(self, event):
		self.cmb_lang.Enable(self.chk_trans.IsChecked())

	def get_settings(self):
		cfg = sys.modules.get("config") or nvda_config
		if self.chk_describe_images is not None:
			cfg.conf["VisionAssistant"]["describe_images_ocr"] = self.chk_describe_images.IsChecked()
		if self.chk_compress_pdf is not None:
			compress_pdf = self.chk_compress_pdf.IsChecked()
			cfg.conf["VisionAssistant"]["compress_pdf_ocr"] = compress_pdf
		else:
			compress_pdf = False
		s_val = self.spin_from.GetValue()
		e_val = self.spin_to.GetValue()
		start = min(s_val, e_val) - 1
		end = max(s_val, e_val) - 1
		return {
			"start": start,
			"end": end,
			"translate": self.chk_trans.IsChecked(),
			"lang": vision_config.TARGET_LIST[self.cmb_lang.GetSelection()][1],
			"compress_pdf": compress_pdf,
		}


class AudioRangeDialog(wx.Dialog):
	def __init__(self, parent, min_page, max_page, current_page, title=None):
		if not title:
			# Translators: Title of the audio page range dialog
			title = _("Generate Audio - Page Range")
		super().__init__(parent, title=title, size=(320, 220))
		sizer = wx.BoxSizer(wx.VERTICAL)

		# Translators: Box title for page range selection in audio generation
		box_range = wx.StaticBoxSizer(wx.VERTICAL, self, _("Page Range"))
		g_sizer = wx.FlexGridSizer(2, 2, 10, 10)
		g_sizer.AddGrowableCol(1, 1)

		# Translators: Label for start page in audio generation
		g_sizer.Add(wx.StaticText(self, label=_("From:")), 0, wx.ALIGN_CENTER_VERTICAL)
		self.spin_from = wx.SpinCtrl(self, min=min_page, max=max_page, initial=current_page)
		g_sizer.Add(self.spin_from, 1, wx.EXPAND)

		# Translators: Label for end page in audio generation
		g_sizer.Add(wx.StaticText(self, label=_("To:")), 0, wx.ALIGN_CENTER_VERTICAL)
		self.spin_to = wx.SpinCtrl(self, min=min_page, max=max_page, initial=max_page)
		g_sizer.Add(self.spin_to, 1, wx.EXPAND)

		box_range.Add(g_sizer, 1, wx.EXPAND | wx.ALL, 10)
		sizer.Add(box_range, 0, wx.EXPAND | wx.ALL, 10)

		btn_sizer = self.CreateButtonSizer(wx.OK | wx.CANCEL)
		if btn_sizer:
			sizer.Add(btn_sizer, 0, wx.ALIGN_RIGHT | wx.ALL, 10)

		self.SetSizerAndFit(sizer)
		self.CenterOnParent()
		self.spin_from.SetFocus()
		wx.CallAfter(self.spin_from.SetFocus)


def _get_live_output_device():
	import sys

	cfg = sys.modules.get("config")
	conf = getattr(cfg, "conf", {}) if cfg else {}
	va = conf.get("VisionAssistant") if hasattr(conf, "get") else {}
	dev = va.get("live_output_device", "") if hasattr(va, "get") else ""
	if isinstance(dev, str) and dev:
		return dev
	audio = conf.get("audio") if hasattr(conf, "get") else {}
	dev = audio.get("outputDevice", "") if hasattr(audio, "get") else ""
	if isinstance(dev, str) and dev:
		return dev
	speech = conf.get("speech") if hasattr(conf, "get") else {}
	dev = speech.get("outputDevice", "") if hasattr(speech, "get") else ""
	if isinstance(dev, str) and dev:
		return dev
	return "default"


class DocumentViewerDialog(wx.Dialog):
	LIVE_STATE_IDLE = 0
	LIVE_STATE_PLAYING = 1
	LIVE_STATE_PAUSED = 2

	def __init__(self, parent, virtual_doc, settings, resume=None, start_at=None):
		# Translators: Title of settings group for Document Reader features
		title_text = f"{vision_config.ADDON_NAME} - {_('Document Reader')}"
		super().__init__(
			parent,
			title=title_text,
			size=(800, 600),
			style=wx.DEFAULT_DIALOG_STYLE | wx.RESIZE_BORDER | wx.MAXIMIZE_BOX,
		)
		self.v_doc = virtual_doc
		self.start_page = settings["start"]
		self.end_page = settings["end"]
		self.do_translate = settings["translate"]
		self.target_lang = settings["lang"]
		self.range_count = self.end_page - self.start_page + 1
		self._start_at = start_at
		self.is_text_doc = any(p.lower().endswith(TEXT_EXTENSIONS) for p in virtual_doc.file_paths)
		log.info(
			f"Document Reader opened: files={len(virtual_doc.file_paths)}, pages={self.start_page + 1}-{self.end_page + 1}, text_doc={self.is_text_doc}, translate={self.do_translate}"
		)
		self.page_cache = {}
		if resume:
			for k, v in resume.get("pages", {}).items():
				self.page_cache[int(k)] = v
		self.current_page = self.start_page
		self.thread_pool = ThreadPoolExecutor(max_workers=5)
		self.abort = False
		self._retry_batches = []
		self._progress_key = ocr_cache_key("document", list(virtual_doc.file_paths))

		cached_pages = sum(
			1
			for page, text in self.page_cache.items()
			if self.start_page <= page <= self.end_page and text and not _is_failed_ocr_page(text)
		)
		needs_processing = cached_pages < self.range_count
		self._is_scanning = needs_processing

		if plugin_state.plugin_instance:
			plugin_state.plugin_instance._ocr_task_running["document"] = needs_processing
			plugin_state.plugin_instance._ocr_abort["document"] = False
			plugin_state.plugin_instance.doc_viewer_dlg = self

		self._live_state = self.LIVE_STATE_IDLE
		self._live_player = None
		self._live_player_lock = threading.Lock()
		self._live_tts = None
		self._live_stop_event = threading.Event()
		self._live_pause_event = threading.Event()
		self._live_chunks_pending = 0
		self._live_page_gen = 0
		self._live_player_has_on_done = None
		self._live_thread = None
		self._auto_advancing = False

		self.init_ui()
		self.Centre()
		self._update_retry_button()
		if needs_processing:
			threading.Thread(target=self.start_auto_processing, daemon=True).start()

	def _get_failed_pages(self):
		failed = []
		for p in range(self.start_page, self.end_page + 1):
			if p not in self.page_cache:
				failed.append(p)
				log.debug(f"Page {p + 1} marked failed: not in page_cache")
			elif _is_failed_ocr_page(self.page_cache[p]):
				failed.append(p)
				snippet = repr(self.page_cache[p][:60]) if self.page_cache[p] else "empty"
				log.debug(f"Page {p + 1} marked failed: _is_failed_ocr_page (snippet: {snippet})")
		return failed

	def _is_ocr_active(self):
		if getattr(self, "abort", False):
			return False
		if getattr(self, "_is_scanning", False):
			return True
		if plugin_state.plugin_instance and plugin_state.plugin_instance._ocr_task_running.get(
			"document", False
		):
			return True
		return False

	def _set_status_label(self, label):
		try:
			if not getattr(self, "abort", False) and hasattr(self, "lbl_status") and self.lbl_status:
				self.lbl_status.SetLabel(label)
		except Exception:
			pass

	def _enable_save_button(self):
		try:
			if not getattr(self, "abort", False) and hasattr(self, "btn_save") and self.btn_save:
				self.btn_save.Enable()
		except Exception:
			pass

	def _save_doc_progress(self):
		if self.abort:
			return
		OCRProgressStore.save(
			self._progress_key,
			{
				"paths": list(self.v_doc.file_paths),
				"start": self.start_page,
				"end": self.end_page,
				"do_translate": self.do_translate,
				"target_lang": self.target_lang if self.do_translate else "",
				"pages": {str(k): v for k, v in self.page_cache.items() if not _is_failed_ocr_page(v)},
			},
		)

	def _on_extraction_complete(self):
		if len(self.page_cache) >= self.range_count:
			OCRProgressStore.clear(self._progress_key)
			self._is_scanning = False
			if plugin_state.plugin_instance:
				plugin_state.plugin_instance._ocr_task_running["document"] = False
				plugin_state.plugin_instance.current_status = _("Idle")

	def init_ui(self):
		panel = wx.Panel(self)
		vbox = wx.BoxSizer(wx.VERTICAL)
		# Translators: Initial status message
		self.lbl_status = wx.StaticText(panel, label=_("Initializing..."))
		vbox.Add(self.lbl_status, 0, wx.ALL, 5)
		self.txt_content = wx.TextCtrl(panel, style=wx.TE_MULTILINE | wx.TE_READONLY | wx.TE_RICH2)
		self.txt_content.Bind(wx.EVT_KEY_DOWN, self.on_content_key_down)
		vbox.Add(self.txt_content, 1, wx.EXPAND | wx.LEFT | wx.RIGHT, 10)
		hbox_nav = wx.BoxSizer(wx.HORIZONTAL)
		# Translators: Button to go to previous page
		self.btn_prev = wx.Button(panel, label=_("Previous (Ctrl+PageUp)"))
		self.btn_prev.Bind(wx.EVT_BUTTON, self.on_prev)
		hbox_nav.Add(self.btn_prev, 0, wx.RIGHT, 5)
		# Translators: Button to go to next page
		self.btn_next = wx.Button(panel, label=_("Next (Ctrl+PageDown)"))
		self.btn_next.Bind(wx.EVT_BUTTON, self.on_next)
		hbox_nav.Add(self.btn_next, 0, wx.RIGHT, 15)
		# Translators: Label for Go To Page
		hbox_nav.Add(wx.StaticText(panel, label=_("Go to:")), 0, wx.ALIGN_CENTER_VERTICAL | wx.RIGHT, 5)
		choices = [str(i + 1) for i in range(self.start_page, self.end_page + 1)]
		self.cmb_pages = wx.Choice(panel, choices=choices)
		self.cmb_pages.Bind(wx.EVT_CHOICE, self.on_page_select)
		hbox_nav.Add(self.cmb_pages, 0, wx.RIGHT, 15)
		vbox.Add(hbox_nav, 0, wx.ALIGN_CENTER | wx.ALL, 10)

		show_tts = AIHandler.is_tts_supported()

		if show_tts:
			hbox_tts = wx.BoxSizer(wx.HORIZONTAL)
			self.lbl_voice = wx.StaticText(panel, label=_("TTS Voice:"))
			hbox_tts.Add(self.lbl_voice, 0, wx.ALIGN_CENTER_VERTICAL | wx.RIGHT, 5)

			p_name = nvda_config.conf["VisionAssistant"]["active_provider"]
			voices = AIHandler.get_voices(p_name) or (
				vision_config.OPENAI_VOICES if p_name in ["openai", "custom"] else vision_config.GEMINI_VOICES
			)
			self.voice_sel = wx.Choice(panel)
			for v in voices:
				self.voice_sel.Append(f"{v[0]} - {v[1]}", v[0])
			curr_voice = nvda_config.conf["VisionAssistant"]["tts_voice"]
			try:
				v_idx = next(i for i, v in enumerate(voices) if v[0] == curr_voice)
				self.voice_sel.SetSelection(v_idx)
			except Exception:
				self.voice_sel.SetSelection(0)
			if p_name == "minimax":
				threading.Thread(target=self._refresh_minimax_voices_in_format_dialog, daemon=True).start()

			hbox_tts.Add(self.voice_sel, 1, wx.EXPAND)
			vbox.Add(hbox_tts, 0, wx.EXPAND | wx.LEFT | wx.RIGHT | wx.BOTTOM, 10)

			if p_name == "gemini":
				hbox_engine = wx.BoxSizer(wx.HORIZONTAL)
				# Translators: Label for the TTS engine selector in the document reader.
				self.lbl_engine = wx.StaticText(panel, label=_("TTS Engine:"))
				hbox_engine.Add(self.lbl_engine, 0, wx.ALIGN_CENTER_VERTICAL | wx.RIGHT, 5)
				self.engine_sel = wx.Choice(panel)
				# Translators: Option for the standard TTS engine.
				self.engine_sel.Append(_("Standard TTS"), "standard")
				# Translators: Option for the Gemini Live streaming TTS engine.
				self.engine_sel.Append(_("Gemini Live"), "live")
				saved_engine = nvda_config.conf["VisionAssistant"].get("tts_engine", "standard")
				try:
					e_idx = next(
						i
						for i in range(self.engine_sel.GetCount())
						if self.engine_sel.GetClientData(i) == saved_engine
					)
					self.engine_sel.SetSelection(e_idx)
				except Exception:
					self.engine_sel.SetSelection(0)
				self.engine_sel.Bind(wx.EVT_CHOICE, self.on_engine_change)
				hbox_engine.Add(self.engine_sel, 1, wx.EXPAND)
				vbox.Add(hbox_engine, 0, wx.EXPAND | wx.LEFT | wx.RIGHT | wx.BOTTOM, 10)

		hbox_actions = wx.BoxSizer(wx.HORIZONTAL)
		# Translators: Button to Ask questions about the document
		self.btn_ask = wx.Button(panel, label=_("Ask AI (Alt+A)"))
		self.btn_ask.Bind(wx.EVT_BUTTON, self.on_ask)
		hbox_actions.Add(self.btn_ask, 0, wx.RIGHT, 5)

		# Translators: Button to force re-scan
		self.btn_gemini = wx.Button(panel, label=_("Re-scan with AI (Alt+R)"))
		self.btn_gemini.Bind(wx.EVT_BUTTON, self.on_gemini_scan)
		hbox_actions.Add(self.btn_gemini, 0, wx.RIGHT, 5)

		# Translators: Button to retry pages that failed during processing
		self.btn_retry = wx.Button(panel, label=_("&Try Again"))
		self.btn_retry.Bind(wx.EVT_BUTTON, self.on_retry)
		self.btn_retry.Hide()
		hbox_actions.Add(self.btn_retry, 0, wx.RIGHT, 5)
		if self.is_text_doc:
			self.btn_ask.Disable()
			self.btn_gemini.Disable()

		show_live = AIHandler.is_gemini()
		# Translators: Button in the document reader to start or pause live reading with AI voice.
		self.btn_live_play = wx.Button(panel, label=_("Play with Gemini Live (Alt+P)"))
		self.btn_live_play.Bind(wx.EVT_BUTTON, self.on_live_play_toggle)
		self.btn_live_play.Show(show_live)
		hbox_actions.Add(self.btn_live_play, 0, wx.RIGHT, 5)

		# Translators: Button in the document reader to stop live reading.
		self.btn_live_stop = wx.Button(panel, label=_("Stop (Alt+X)"))
		self.btn_live_stop.Bind(wx.EVT_BUTTON, self.on_live_stop)
		self.btn_live_stop.Show(show_live)
		self.btn_live_stop.Disable()
		hbox_actions.Add(self.btn_live_stop, 0, wx.RIGHT, 5)

		# Translators: Button to generate audio
		self.btn_tts = wx.Button(panel, label=_("Generate Audio (Alt+G)"))
		self.btn_tts.Bind(wx.EVT_BUTTON, self.on_tts)
		hbox_actions.Add(self.btn_tts, 0, wx.RIGHT, 5)
		self.btn_tts.Show(show_tts)

		self.btn_view = wx.Button(panel, label=_("View Formatted"))
		self.btn_view.Bind(wx.EVT_BUTTON, self.on_view)
		hbox_actions.Add(self.btn_view, 0, wx.RIGHT, 5)

		# Translators: Button to save text
		self.btn_save = wx.Button(panel, label=_("Save (Alt+S)"))
		self.btn_save.Bind(wx.EVT_BUTTON, self.on_save_all)
		hbox_actions.Add(self.btn_save, 0)

		vbox.Add(hbox_actions, 0, wx.ALIGN_CENTER | wx.ALL, 5)

		# Translators: Button to close chat dialog
		btn_close = wx.Button(panel, wx.ID_CLOSE, label=_("Close"))
		btn_close.Bind(wx.EVT_BUTTON, self.on_close)
		vbox.Add(btn_close, 0, wx.ALIGN_RIGHT | wx.ALL, 10)

		panel.SetSizer(vbox)
		accel_list = [
			(wx.ACCEL_CTRL, wx.WXK_PAGEDOWN, self.btn_next.GetId()),
			(wx.ACCEL_CTRL, wx.WXK_PAGEUP, self.btn_prev.GetId()),
			(wx.ACCEL_CTRL, ord("S"), self.btn_save.GetId()),
			(wx.ACCEL_ALT, ord("S"), self.btn_save.GetId()),
			(wx.ACCEL_ALT, ord("A"), self.btn_ask.GetId()),
			(wx.ACCEL_ALT, ord("R"), self.btn_gemini.GetId()),
		]
		if show_live:
			accel_list.append((wx.ACCEL_ALT, ord("P"), self.btn_live_play.GetId()))
			accel_list.append((wx.ACCEL_ALT, ord("X"), self.btn_live_stop.GetId()))
		if show_tts:
			accel_list.append((wx.ACCEL_ALT, ord("G"), self.btn_tts.GetId()))

		self.SetAcceleratorTable(wx.AcceleratorTable(accel_list))
		self.cmb_pages.SetSelection(0)
		if self._start_at is not None and self.start_page <= self._start_at <= self.end_page:
			self.current_page = self._start_at
			self.cmb_pages.SetSelection(self._start_at - self.start_page)

		self.Bind(wx.EVT_CLOSE, self.on_close)
		self.Bind(wx.EVT_CHAR_HOOK, self._on_char_hook)

		self.update_view()
		self.txt_content.SetFocus()

	def _on_char_hook(self, event):
		# The Close button uses wx.ID_CLOSE, so wx does not map Escape to it.
		if event.GetKeyCode() == wx.WXK_ESCAPE:
			self.Close()
			return
		event.Skip()

	def on_close(self, event):
		self._stop_live_playback(ui_update=False)
		self._record_history()
		self._save_text_cache()
		self._save_doc_progress()
		self.abort = True
		self._is_scanning = False
		self.thread_pool.shutdown(wait=False)
		if plugin_state.plugin_instance:
			plugin_state.plugin_instance._ocr_task_running["document"] = False
			plugin_state.plugin_instance.current_status = _("Idle")
			if getattr(plugin_state.plugin_instance, "doc_viewer_dlg", None) is self:
				plugin_state.plugin_instance.doc_viewer_dlg = None
		self.Destroy()

	def _record_history(self):
		if not nvda_config.conf["VisionAssistant"].get("save_document_history", True):
			return
		try:
			from ..utils.storage import HistoryStore

			paths = list(self.v_doc.file_paths)
			if not paths:
				return
			hist_store = HistoryStore(vision_config.HISTORY_FILE)
			item_id = "document|" + "|".join(sorted(paths))
			existing = hist_store.get(item_id)
			if existing and isinstance(existing, dict) and existing.get("title"):
				title = existing["title"]
			else:
				title = os.path.basename(paths[0])
				if len(paths) > 1:
					title += " +{0}".format(len(paths) - 1)
			item = {
				"id": item_id,
				"type": "document",
				"title": title,
				# Translators: Subtitle for a document history entry showing the current page. {page} is the current page and {total} is the total number of pages.
				"subtitle": _("Page {page} of {total}").format(
					page=self.current_page + 1, total=self.end_page + 1
				),
				"timestamp": time.time(),
				"data": {
					"paths": paths,
					"start": self.start_page,
					"end": self.end_page,
					"current_page": self.current_page,
				},
			}
			hist_store.save(item)
		except Exception as e:
			log.debug(f"Document history save failed: {e}")

	def _save_text_cache(self):
		if not nvda_config.conf["VisionAssistant"].get("cache_document_text", True):
			return
		try:
			from ..utils.storage import OCRTextCache, file_signature

			pages = {str(k): v for k, v in self.page_cache.items() if not _is_failed_ocr_page(v)}
			if not pages:
				return
			cache = OCRTextCache(vision_config.OCR_TEXT_CACHE_FILE)
			existing = None
			try:
				existing = cache.get_valid(self._progress_key)
			except Exception:
				existing = None
			if not existing:
				try:
					legacy_key = "document|" + "|".join(sorted(list(self.v_doc.file_paths)))
					existing = cache.get_valid(legacy_key)
				except Exception:
					existing = None
			merged = {}
			if (
				existing
				and existing.get("do_translate") == self.do_translate
				and (not self.do_translate or existing.get("target_lang") == self.target_lang)
			):
				merged = {
					k: v for k, v in (existing.get("pages") or {}).items() if v and not _is_failed_ocr_page(v)
				}
			merged.update(pages)
			entry = {
				"paths": list(self.v_doc.file_paths),
				"start": self.start_page,
				"end": self.end_page,
				"do_translate": self.do_translate,
				"target_lang": self.target_lang if self.do_translate else "",
				"pages": merged,
				"files": {p: file_signature(p) for p in self.v_doc.file_paths},
				"timestamp": time.time(),
			}
			cache.put(self._progress_key, entry)
		except Exception as e:
			log.debug(f"Text cache save failed: {e}")

	def start_auto_processing(self):
		cached_pages = sum(
			1
			for page, text in self.page_cache.items()
			if self.start_page <= page <= self.end_page and text and not _is_failed_ocr_page(text)
		)
		if cached_pages >= self.range_count:
			OCRProgressStore.clear(self._progress_key)
			if plugin_state.plugin_instance:
				plugin_state.plugin_instance._ocr_task_running["document"] = False
				plugin_state.plugin_instance.current_status = _("Idle")
			return

		if self.page_cache:
			self._save_doc_progress()
		if plugin_state.plugin_instance:
			# Translators: Message reported when extracting text from a file
			plugin_state.plugin_instance.current_status = _("Extracting Text...")
			plugin_state.speak_status(plugin_state.plugin_instance.current_status)

		p = nvda_config.conf["VisionAssistant"]["active_provider"]
		engine = nvda_config.conf["VisionAssistant"]["ocr_engine"]
		log.info(
			f"Document processing started: provider={p}, engine={engine}, text_doc={self.is_text_doc}, pages={self.range_count}"
		)

		self._is_scanning = True
		if engine == "gemini" and AIHandler.is_gemini() and not self.is_text_doc:
			threading.Thread(target=self.gemini_scan_batch_thread, daemon=True).start()
		elif engine == "gemini" and p == "mistral" and not self.is_text_doc:
			threading.Thread(target=self.mistral_scan_batch_thread, daemon=True).start()
		else:
			for i in range(self.start_page, self.end_page + 1):
				if i in self.page_cache:
					continue
				self.thread_pool.submit(self.process_page_worker, i)

	@staticmethod
	def _extract_text_layer_from_page(page):
		blocks = page.get_text("blocks", sort=True)
		processed_blocks = []

		for b in blocks:
			lines = [l.strip() for l in b[4].splitlines() if l.strip()]
			if not lines:
				continue

			if lines[0] == ":" and len(lines) > 1:
				lines[1] = lines[1] + ":"
				lines.pop(0)

			block_text = " ".join(lines)

			if block_text.startswith(":") and any("؀" <= c <= "ۿ" for c in block_text):
				parts = block_text[1:].strip().split(" ", 1)
				if len(parts) > 1:
					block_text = parts[0] + ": " + parts[1]
				else:
					block_text = parts[0] + ":"

			processed_blocks.append(block_text)

		return "\n".join(processed_blocks)

	def process_page_worker(self, page_num):
		if page_num in self.page_cache:
			return
		if self.abort:
			return
		text = self._get_page_text_logic(page_num)
		if self.abort:
			return
		self.page_cache[page_num] = text
		log.debug(f"Page {page_num + 1} processed ({len(text) if text else 0} chars)")
		self._save_doc_progress()

		is_complete = len(self.page_cache) >= self.range_count
		if not is_complete and plugin_state.plugin_instance:
			completed = len(self.page_cache)
			# Translators: Status message showing page-by-page progress during file OCR.
			progress_msg = _("Processing page {current} of {total}...").format(
				current=completed, total=self.range_count
			)
			plugin_state.plugin_instance.current_status = progress_msg

		self._on_extraction_complete()

		if page_num == self.current_page:
			wx.CallAfter(self.update_view)
			# Translators: Spoken message when the current page is ready
			plugin_state.speak_status(_("Page {num} ready").format(num=page_num + 1))

	def _get_page_text_logic(self, page_num):
		file_path, page_idx = self.v_doc.get_page_info(page_num)
		if not file_path:
			return ""
		text_pages = getattr(self.v_doc, "text_pages", {})
		if file_path in text_pages:
			final_text = text_pages[file_path][page_idx]
			if self.do_translate and final_text:
				if nvda_config.conf["VisionAssistant"]["ocr_engine"] == "chrome":
					final_text = GoogleTranslator.translate(final_text, self.target_lang)
				else:
					final_text = AIHandler.translate(final_text, self.target_lang)
			return final_text
		doc = None
		try:
			doc = fitz.open(file_path)
			page = doc.load_page(page_idx)

			engine = nvda_config.conf["VisionAssistant"]["ocr_engine"]
			text = None

			if engine == "none":
				text = self._extract_text_layer_from_page(page)
				if not text:
					# Translators: Message shown when a PDF has no text layer.
					text = _(
						"The 'None (Extract Text Layer)' engine cannot process image-based content. Please change the OCR Engine to 'Chrome' or 'AI (Advanced)' in settings."
					)
			else:
				pix = page.get_pixmap(matrix=fitz.Matrix(2, 2))
				img_bytes = pix.tobytes("jpg")

				if engine == "gemini":
					img_b64 = base64.b64encode(img_bytes).decode("utf-8")
					text = AIHandler.ocr(img_b64, "image/jpeg")
				elif engine == "chrome":
					text = ChromeOCREngine.recognize(img_bytes)

				if not text or not text.strip():
					# Translators: Placeholder text when OCR fails
					text = _("[OCR failed. Try a different AI model or provider.]")

			final_text = str(text) if text else ""
			doc.close()

			if self.do_translate and final_text and not final_text.startswith("["):
				if engine == "chrome":
					final_text = GoogleTranslator.translate(final_text, self.target_lang)
				else:
					final_text = AIHandler.translate(final_text, self.target_lang)

			return final_text
		except Exception as e:
			if doc:
				try:
					doc.close()
				except Exception as e:
					log.debug(f"PDF doc close failed: {e}")
			log.error(f"Page processing failed: {str(e)}")
			# Translators: Error message for page processing failure
			return _("Error processing page.")

	def update_view(self, at_end=False):
		try:
			if not self or not getattr(self, "lbl_status", None):
				return
			rel_page = self.current_page - self.start_page + 1
			self.lbl_status.SetLabel(
				_(
					# Translators: Status label format
					"Page {current} of {total}"
				).format(current=rel_page, total=self.range_count)
			)
			if self.current_page in self.page_cache:
				content = self.page_cache[self.current_page]
				if nvda_config.conf["VisionAssistant"]["clean_markdown_chat"]:
					content = clean_markdown(content)
			else:
				if self._is_ocr_active():
					# Translators: Status when page is loading
					content = _("Processing in background...")
				else:
					# Translators: Status when page failed to process and can be retried.
					content = _("[Page not processed. Press Try Again to retry.]")
			self.txt_content.SetValue(content)
			position = len(content) if at_end else 0
			self.txt_content.SetInsertionPoint(position)
			self.txt_content.ShowPosition(position)
			self.txt_content.SetFocus()
			self.btn_prev.Enable(self.current_page > self.start_page)
			self.btn_next.Enable(self.current_page < self.end_page)
		except (RuntimeError, Exception) as e:
			log.debug(f"update_view ignored exception on destroyed window: {e}")

	def load_page(self, page_num, at_end=False, announce=True):
		if page_num < self.start_page or page_num > self.end_page:
			return
		if getattr(self, "_live_state", 0) in (self.LIVE_STATE_PLAYING, self.LIVE_STATE_PAUSED) and not getattr(self, "_auto_advancing", False):
			self._stop_live_playback()
		self.current_page = page_num
		self.cmb_pages.SetSelection(page_num - self.start_page)
		if announce:
			# Translators: Spoken message when switching pages
			ui.message(_("Page {num}").format(num=page_num + 1))
		self.update_view(at_end=at_end)

	def on_content_key_down(self, event):
		key_code = event.GetKeyCode()
		if key_code not in (wx.WXK_DOWN, wx.WXK_UP):
			event.Skip()
			return
		text = self.txt_content.GetValue()
		pos = self.txt_content.GetInsertionPoint()
		line = text.count("\n", 0, pos)
		if key_code == wx.WXK_DOWN:
			last_line = text.rstrip("\n").count("\n")
			if line >= last_line and self.current_page < self.end_page:
				if text[pos:].strip():
					self.txt_content.SetInsertionPoint(len(text))
					return
				self.on_next(event)
				return
		else:
			lines = text.split("\n")
			first_line = next((i for i, item in enumerate(lines) if item.strip()), 0)
			if line <= first_line and self.current_page > self.start_page:
				if text[:pos].strip():
					self.txt_content.SetInsertionPoint(0)
					return
				self.on_prev(event)
				return
		event.Skip()

	def on_prev(self, event):
		if self.current_page > self.start_page:
			self.load_page(self.current_page - 1, at_end=True)

	def on_next(self, event):
		if self.current_page < self.end_page:
			self.load_page(self.current_page + 1)

	def on_page_select(self, event):
		self.load_page(self.start_page + self.cmb_pages.GetSelection())

	def on_view(self, event):
		include_page_nums = nvda_config.conf["VisionAssistant"].get("document_export_page_numbers", True)
		full_html = []
		for i in range(self.start_page, self.end_page + 1):
			if i in self.page_cache:
				page_text = self.page_cache[i]
				page_content = markdown_to_html(page_text, full_page=False)
				if include_page_nums:
					page_label = _("Page {num}").format(num=i + 1)
					full_html.append(f"<h2>{page_label}</h2>")
				full_html.append(page_content)
				if include_page_nums:
					full_html.append("<hr>")
				elif i != self.end_page:
					full_html.append("<br><br>")

		if not full_html:
			text = self.txt_content.GetValue()
			if not text:
				return
			full_html.append(markdown_to_html(text, full_page=False))

		combined_html = "".join(full_html)
		try:
			if is_rtl_text(combined_html):
				combined_html = (
					f'<div dir="rtl" style="direction: rtl; text-align: right; font-family: Tahoma, \'Segoe UI\', Arial, sans-serif;">'
					f'{combined_html}'
					f'</div>'
				)
			# Translators: Title of the formatted result window
			ui.browseableMessage(combined_html, _("Formatted Content"), isHtml=True)
		except Exception as e:
			show_error_dialog(str(e))

	def on_gemini_scan(self, event):
		if getattr(self, "is_text_doc", False):
			return
		p = nvda_config.conf["VisionAssistant"]["active_provider"]
		keys = AIHandler.get_keys(p)
		if not keys:
			# Translators: Message box content for successful save
			wx.MessageBox(_("No API Keys configured."), _("Error"), wx.ICON_ERROR)
			return

		if self.start_page == self.end_page or self.range_count <= 1:
			self.do_rescan_current(event)
			return

		menu = wx.Menu()
		# Translators: Menu option for current page
		item_curr = menu.Append(wx.ID_ANY, _("Current Page"))
		# Translators: Menu option for all pages
		item_all = menu.Append(wx.ID_ANY, _("All Pages"))
		# Translators: Menu option for custom page range
		item_range = menu.Append(wx.ID_ANY, _("Page Range..."))
		self.Bind(wx.EVT_MENU, self.do_rescan_current, item_curr)
		self.Bind(wx.EVT_MENU, self.do_rescan_all, item_all)
		self.Bind(wx.EVT_MENU, self.do_rescan_range, item_range)
		self.PopupMenu(menu)
		menu.Destroy()

	def do_rescan_current(self, event):
		self._is_scanning = True
		if plugin_state.plugin_instance:
			plugin_state.plugin_instance._ocr_task_running["document"] = True
		if self.current_page in self.page_cache:
			del self.page_cache[self.current_page]
		self.update_view()
		# Translators: Message during manual scan
		msg = _("Scanning with AI...")
		if plugin_state.plugin_instance:
			plugin_state.plugin_instance.report_status(msg)
		else:
			ui.message(msg)
		threading.Thread(
			target=self.gemini_scan_single_thread, args=(self.current_page,), daemon=True
		).start()

	def gemini_scan_single_thread(self, page_num):
		def _run():
			try:
				file_path, page_idx = self.v_doc.get_page_info(page_num)
				doc = fitz.open(file_path)
				page = doc.load_page(page_idx)
				pix = page.get_pixmap(matrix=fitz.Matrix(2, 2))
				img_bytes = pix.tobytes("jpg")
				doc.close()

				img_b64 = base64.b64encode(img_bytes).decode("utf-8")
				text = AIHandler.ocr(img_b64, "image/jpeg")

				if is_ai_error(text):
					# Translators: Error shown when a specific page scan fails.
					self.page_cache[page_num] = _("[Scan failed: {err}]").format(err=ai_error_message(text))
				else:
					if self.do_translate:
						text = AIHandler.translate(text, self.target_lang)
					# Translators: Message shown when OCR returns no text for a page.
					self.page_cache[page_num] = text if text else _("[No text detected]")

				if self.current_page == page_num:
					wx.CallAfter(self.update_view)
					# Translators: Message when scan is complete
					plugin_state.speak_status(_("Scan complete"))
			except Exception as e:
				# Translators: Generic system error message inside the document viewer.
				self.page_cache[page_num] = _("[Error: {msg}]").format(msg=str(e))
				wx.CallAfter(self.update_view)
			finally:
				self._is_scanning = False
				if plugin_state.plugin_instance:
					plugin_state.plugin_instance._ocr_task_running["document"] = False
					plugin_state.plugin_instance.current_status = _("Idle")

		self.thread_pool.submit(_run)

	def _rescan_page_span(self, start_idx, end_idx):
		self._is_scanning = True
		if plugin_state.plugin_instance:
			plugin_state.plugin_instance._ocr_task_running["document"] = True
		for p in range(start_idx, end_idx + 1):
			self.page_cache.pop(p, None)
		self.update_view()
		# Translators: Message during manual scan
		msg = _("Scanning with AI...")
		if plugin_state.plugin_instance:
			plugin_state.plugin_instance.report_status(msg)
		else:
			ui.message(msg)
		p = nvda_config.conf["VisionAssistant"]["active_provider"]
		engine = nvda_config.conf["VisionAssistant"]["ocr_engine"]
		if engine == "gemini" and AIHandler.is_gemini() and not self.is_text_doc:
			threading.Thread(target=self.gemini_scan_batch_thread, daemon=True).start()
		elif engine == "gemini" and p == "mistral" and not self.is_text_doc:
			threading.Thread(target=self.mistral_scan_batch_thread, daemon=True).start()
		else:
			for i in range(start_idx, end_idx + 1):
				self.thread_pool.submit(self.process_page_worker, i)

	def do_rescan_all(self, event):
		self._rescan_page_span(self.start_page, self.end_page)

	def do_rescan_range(self, event):
		min_p = self.start_page + 1
		max_p = self.end_page + 1
		curr_p = self.current_page + 1

		# Translators: Title of the page range dialog for AI rescan
		dlg = AudioRangeDialog(self, min_page=min_p, max_page=max_p, current_page=curr_p, title=_("Rescan with AI - Page Range"))
		if dlg.ShowModal() != wx.ID_OK:
			dlg.Destroy()
			return

		from_p = dlg.spin_from.GetValue()
		to_p = dlg.spin_to.GetValue()
		dlg.Destroy()

		if from_p > to_p:
			from_p, to_p = to_p, from_p

		start_idx = from_p - 1
		end_idx = to_p - 1
		self._rescan_page_span(start_idx, end_idx)

	def gemini_scan_batch_thread(self):
		engine = nvda_config.conf["VisionAssistant"]["ocr_engine"]
		log.info(f"Gemini batch scan started: engine={engine}, pages={self.end_page - self.start_page + 1}")
		self._is_scanning = True

		if engine == "none":
			# Translators: Status message for local text extraction
			msg = _("Extracting text layer...")
			plugin_state.speak_status(msg)
			for i in range(self.start_page, self.end_page + 1):
				self.thread_pool.submit(self.process_page_worker, i)
			return

		try:
			# Translators: Message when batch scan starts
			msg = _("Batch Processing Started")
			if plugin_state.plugin_instance:
				plugin_state.plugin_instance.current_status = msg
			plugin_state.speak_status(msg)

			batches = self._build_retry_batches()
			for i, batch_end in batches:
				if self.abort:
					break
				self._process_ocr_batch(i, batch_end)

			if self.abort:
				return
			self._on_extraction_complete()
			wx.CallAfter(self._update_retry_button)
			self._report_batch_completion_status()
		finally:
			self._is_scanning = False
			if plugin_state.plugin_instance:
				plugin_state.plugin_instance._ocr_task_running["document"] = False
			wx.CallAfter(self._update_retry_button)
			wx.CallAfter(self.update_view)
			log.info(f"Gemini batch scan finished: total_pages={self.range_count}")

	def _process_ocr_batch(self, i, batch_end):
		if self.abort:
			return
		if all(
			(idx in self.page_cache and not _is_failed_ocr_page(self.page_cache[idx]))
			for idx in range(i, batch_end + 1)
		):
			return
		current_batch_count = batch_end - i + 1

		# Translators: Status message showing the progress of document scanning. {start} and {end} are page numbers.
		progress_msg = _("Processing pages {start} to {end}...").format(start=i + 1, end=batch_end + 1)
		if plugin_state.plugin_instance:
			plugin_state.plugin_instance.current_status = progress_msg
		plugin_state.speak_status(progress_msg)
		time.sleep(0.1)

		range_str = f"{i + 1}-{batch_end + 1}"
		log.info(f"Processing batch {range_str} ({current_batch_count} page(s))...")
		upload_path = self.v_doc.create_merged_pdf(i, batch_end)
		if not upload_path:
			log.error(f"Failed to create merged PDF for batch {range_str}")
			return

		try:
			p_text = apply_prompt_template(
				get_prompt_text("ocr_document_translate" if self.do_translate else "ocr_document_extract"),
				[
					("target_lang", self.target_lang),
					("response_lang", nvda_config.conf["VisionAssistant"]["ai_response_language"]),
				],
			)
			results = GeminiHandler.upload_and_process_batch(
				upload_path,
				"application/pdf",
				current_batch_count,
				prompt=p_text,
				page_range_text=range_str,
				abort_checker=lambda: self.abort,
			)
			if self.abort:
				return
			if results and not is_ai_error(str(results[0])):
				while results and not results[-1].strip():
					results.pop()
				log.info(
					f"Gemini batch {range_str} OCR success: received {len(results)} item(s) "
					f"({sum(len(r) for r in results if isinstance(r, str))} chars)"
				)
				for j in range(current_batch_count):
					page_idx = i + j
					if page_idx > self.end_page:
						break
					if j < len(results):
						self.page_cache[page_idx] = results[j].strip()
						log.debug(f"Page {page_idx + 1} cached ({len(results[j].strip())} chars)")
					else:
						self.page_cache.pop(page_idx, None)
						log.warning(
							f"Page {page_idx + 1} omitted from results (received {len(results)} of {current_batch_count})"
						)
				self._save_doc_progress()
				self._on_extraction_complete()
				wx.CallAfter(self.update_view)
				return
			err_msg = ai_error_message(results[0]) if results else "Unknown"
			log.warning(f"Gemini batch {range_str} OCR returned error: {err_msg}")
			if is_server_busy_error(err_msg):
				for j in range(i, batch_end + 1):
					self.page_cache.pop(j, None)
				self._retry_batches.append((i, batch_end))
				# Translators: Status message when a temporary server error interrupts a batch of pages. {range} is the page range that can be retried.
				retry_msg = _("Server busy for pages {range}. Retry available.").format(range=range_str)
				if plugin_state.plugin_instance:
					plugin_state.plugin_instance.current_status = retry_msg
				plugin_state.speak_status(retry_msg)
			else:
				for j in range(i, batch_end + 1):
					# Translators: Error shown in the document reader when a page is dropped because the AI output exceeded its limit during batch processing.
					self.page_cache[j] = _("[Scan failed: {err}]").format(err=err_msg)
			wx.CallAfter(self.update_view)
		finally:
			if upload_path and os.path.exists(upload_path):
				try:
					os.remove(upload_path)
				except Exception as e:
					log.debug(f"Upload temp file removal failed: {e}")

	def _build_retry_batches(self):
		failed = self._get_failed_pages()
		if not failed:
			return []
		raw_batch_size = nvda_config.conf["VisionAssistant"].get("ocr_batch_size", 20)
		total_pages = self.end_page - self.start_page + 1
		batch_size = total_pages if raw_batch_size == 0 else max(1, raw_batch_size)
		batches = []
		curr = [failed[0]]
		for p in failed[1:]:
			if p == curr[-1] + 1 and len(curr) < batch_size:
				curr.append(p)
			else:
				batches.append((curr[0], curr[-1]))
				curr = [p]
		if curr:
			batches.append((curr[0], curr[-1]))
		return batches

	def on_retry(self, event):
		batches = self._build_retry_batches()
		if not batches:
			return
		self._is_scanning = True
		if plugin_state.plugin_instance:
			plugin_state.plugin_instance._ocr_task_running["document"] = True
		self._update_retry_button()
		self.update_view()
		# Translators: Status message when the user retries pages that previously failed.
		msg = _("Retrying failed pages...")
		if plugin_state.plugin_instance:
			plugin_state.plugin_instance.current_status = msg
		plugin_state.speak_status(msg)
		threading.Thread(target=self._retry_scan_thread, args=(batches,), daemon=True).start()

	def _retry_scan_thread(self, batches):
		self._is_scanning = True
		try:
			for i, batch_end in batches:
				if self.abort:
					break
				self._process_ocr_batch(i, batch_end)
		finally:
			self._is_scanning = False
			if plugin_state.plugin_instance:
				plugin_state.plugin_instance._ocr_task_running["document"] = False
			wx.CallAfter(self._update_retry_button)
			wx.CallAfter(self.update_view)
			if not self.abort:
				self._on_extraction_complete()
				self._report_batch_completion_status()

	def _update_retry_button(self):
		try:
			if self._is_ocr_active():
				has = False
			else:
				has = bool(self._get_failed_pages())
			if hasattr(self, "btn_retry") and self.btn_retry:
				self.btn_retry.Show(has)
				self.btn_retry.Enable(has)
				self.Layout()
		except (RuntimeError, Exception):
			pass

	def _report_batch_completion_status(self):
		failed_pages = self._get_failed_pages()
		if failed_pages:
			log.warning(
				f"Document batch completed with failures: total={self.range_count}, "
				f"failed={len(failed_pages)} (pages: {[p + 1 for p in failed_pages]})"
			)
			msg = _(
				# Translators: Status message when batch document processing completes with some failed pages. {failed} is the count of failed pages, {total} is total pages in the selected range.
				"Processing finished with {failed} of {total} page(s) failed. Press Try Again to retry."
			).format(
				failed=len(failed_pages),
				total=self.range_count,
			)
			if plugin_state.plugin_instance:
				plugin_state.plugin_instance.current_status = msg
			plugin_state.speak_status(msg)
		else:
			log.info(f"Document batch completed successfully: all {self.range_count} page(s) processed.")
			if plugin_state.plugin_instance:
				plugin_state.plugin_instance.current_status = _("Idle")
			# Translators: Success message shown when all batches of the document have been processed.
			plugin_state.speak_status(_("All document pages have been processed."))

	def mistral_scan_batch_thread(self):
		log.info(f"Mistral batch scan started: pages={self.end_page - self.start_page + 1}")
		self._is_scanning = True
		try:
			msg = _("Batch Processing Started")
			if plugin_state.plugin_instance:
				plugin_state.plugin_instance.current_status = msg
			plugin_state.speak_status(msg)

			batches = self._build_retry_batches()
			for i, batch_end in batches:
				if self.abort:
					break
				current_batch_count = batch_end - i + 1

				progress_msg = _("Processing pages {start} to {end}...").format(
					start=i + 1, end=batch_end + 1
				)
				if plugin_state.plugin_instance:
					plugin_state.plugin_instance.current_status = progress_msg
				plugin_state.speak_status(progress_msg)
				time.sleep(0.1)

				upload_path = self.v_doc.create_merged_pdf(i, batch_end)
				if not upload_path:
					continue

				try:
					res = AIHandler.ocr(upload_path, "application/pdf")
					if self.abort:
						break

					if res and not is_ai_error(res):
						results = split_page_separators(res)
						is_empty_response = len(results) == 1 and not results[0].strip()

						for j in range(current_batch_count):
							page_idx = i + j
							if page_idx <= self.end_page:
								if is_empty_response:
									self.page_cache[page_idx] = _(
										# Translators: Error shown in the document reader when the AI returns an empty response for a batch of pages.
										"[Error: Empty response received from AI. Try reducing the batch size in settings or scanning page-by-page.]"
									)
								elif j < len(results):
									page_text = results[j].strip()
									if self.do_translate and page_text:
										page_text = AIHandler.translate(page_text, self.target_lang)
									self.page_cache[page_idx] = page_text
								else:
									self.page_cache[page_idx] = _(
										# Translators: Error placeholder when a page is skipped during batch processing due to model output token limits.
										"[Error: Page skipped during batch processing due to model output limits. Try a smaller batch size in settings.]"
									)

						self._save_doc_progress()
						self._on_extraction_complete()
						wx.CallAfter(self.update_view)
					else:
						err_msg = ai_error_message(res) if res else "Unknown"
						for j in range(i, batch_end + 1):
							self.page_cache[j] = _("[Scan failed: {err}]").format(err=err_msg)
						wx.CallAfter(self.update_view)

				except Exception as e:
					log.error(f"Error in Mistral batch scan: {e}", exc_info=True)
					err_msg = str(e)
					for j in range(i, batch_end + 1):
						self.page_cache[j] = _("[Scan failed: {err}]").format(err=err_msg)
					wx.CallAfter(self.update_view)

				finally:
					if upload_path and os.path.exists(upload_path):
						try:
							os.remove(upload_path)
						except Exception as e:
							log.debug(f"Upload temp file removal failed: {e}")

			if self.abort:
				return
			self._on_extraction_complete()
			wx.CallAfter(self._update_retry_button)
			self._report_batch_completion_status()
		finally:
			self._is_scanning = False
			if plugin_state.plugin_instance:
				plugin_state.plugin_instance._ocr_task_running["document"] = False
			wx.CallAfter(self._update_retry_button)
			wx.CallAfter(self.update_view)

	def on_engine_change(self, event):
		nvda_config.conf["VisionAssistant"]["tts_engine"] = self.engine_sel.GetClientData(
			self.engine_sel.GetSelection()
		)
		event.Skip()

	def _create_live_player(self, dev=None):
		import nvwave

		if dev is None:
			dev = _get_live_output_device()
		try:
			return nvwave.WavePlayer(
				channels=1, samplesPerSec=24000, bitsPerSample=16, outputDevice=dev or "default"
			)
		except Exception as e:
			log.warning(f"Document Reader: WavePlayer failed with device '{dev}' ({e}); using default.")
			return nvwave.WavePlayer(channels=1, samplesPerSec=24000, bitsPerSample=16)

	def on_live_play_toggle(self, event=None):
		if not AIHandler.is_gemini():
			return
		if self._live_state == self.LIVE_STATE_IDLE:
			self._start_live_playback()
		elif self._live_state == self.LIVE_STATE_PLAYING:
			self._pause_live_playback()
		elif self._live_state == self.LIVE_STATE_PAUSED:
			self._resume_live_playback()

	def _start_live_playback(self):
		keys = AIHandler.get_keys("gemini")
		if not keys:
			show_error_dialog(
				# Translators: Error message shown when attempting live reading without a configured Gemini API key.
				_("Gemini API key is required for live reading. Please configure a key in settings.")
			)
			return

		voice = ""
		if hasattr(self, "voice_sel") and self.voice_sel:
			sel = self.voice_sel.GetSelection()
			if sel != wx.NOT_FOUND:
				voice = self.voice_sel.GetClientData(sel)
		if not voice:
			voice = nvda_config.conf["VisionAssistant"].get("tts_voice", "Puck")
		gemini_voices = {v[0] for v in vision_config.GEMINI_VOICES}
		if voice not in gemini_voices:
			voice = "Puck"

		self._live_state = self.LIVE_STATE_PLAYING
		# Translators: Button in the document reader to pause live AI reading.
		self.btn_live_play.SetLabel(_("Pause (Alt+P)"))
		self.btn_live_stop.Enable()
		# Each playback gets its own stop event. Clearing the shared one would
		# wake up a reader thread that is still finishing the previous playback.
		stop_event = threading.Event()
		self._live_stop_event = stop_event
		self._live_pause_event.set()

		with self._live_player_lock:
			self._live_player_has_on_done = None
			self._current_live_device = _get_live_output_device()
			self._live_player = self._create_live_player(self._current_live_device)

		self._live_thread = threading.Thread(
			target=self._live_read_loop, args=(voice, self.current_page, stop_event), daemon=True
		)
		self._live_thread.start()

	def _pause_live_playback(self):
		if self._live_state != self.LIVE_STATE_PLAYING:
			return
		self._live_state = self.LIVE_STATE_PAUSED
		self._live_pause_start = time.time()
		self._live_pause_event.clear()
		with self._live_player_lock:
			if self._live_player:
				try:
					self._live_player.pause(True)
				except Exception as e:
					log.debug(f"Live player pause failed: {e}")
		# Translators: Button in the document reader to resume live AI reading.
		self.btn_live_play.SetLabel(_("Resume (Alt+P)"))
		# Translators: Spoken announcement when live reading is paused.
		ui.message(_("Paused."))

	def _resume_live_playback(self):
		if self._live_state != self.LIVE_STATE_PAUSED:
			return
		self._live_state = self.LIVE_STATE_PLAYING
		with self._live_player_lock:
			pause_start = getattr(self, "_live_pause_start", None)
			pause_dur = (time.time() - pause_start) if isinstance(pause_start, (int, float)) else 0.0
			curr_until = getattr(self, "_live_play_until", None)
			base_until = curr_until if isinstance(curr_until, (int, float)) else time.time()
			self._live_play_until = base_until + pause_dur

			curr_dev = _get_live_output_device()
			if curr_dev != getattr(self, "_current_live_device", None):
				if self._live_player:
					try:
						self._live_player.stop()
						self._live_player.close()
					except Exception:
						pass
				self._current_live_device = curr_dev
				self._live_player = self._create_live_player(curr_dev)
			elif self._live_player:
				try:
					self._live_player.pause(False)
				except Exception as e:
					log.debug(f"Live player resume failed: {e}")
		self._live_pause_event.set()
		# Translators: Button in the document reader to pause live AI reading.
		self.btn_live_play.SetLabel(_("Pause (Alt+P)"))
		# Translators: Spoken announcement when live reading is resumed.
		ui.message(_("Resumed."))

	def on_live_stop(self, event=None):
		if self._live_state == self.LIVE_STATE_IDLE:
			return
		self._stop_live_playback()
		# Translators: Spoken announcement when live reading is stopped.
		ui.message(_("Stopped."))

	def _stop_live_playback(self, ui_update=True):
		self._live_state = self.LIVE_STATE_IDLE
		self._live_stop_event.set()
		self._live_pause_event.set()

		with self._live_player_lock:
			self._live_page_gen += 1
			self._live_chunks_pending = 0
			self._live_play_until = 0.0
			self._live_pause_start = 0.0
			self._live_player_has_on_done = None
			if self._live_player:
				try:
					self._live_player.stop()
					self._live_player.close()
				except Exception as e:
					log.debug(f"Live player stop failed: {e}")
				self._live_player = None

		if self._live_tts:
			try:
				self._live_tts.close()
			except Exception as e:
				log.debug(f"Live TTS close failed: {e}")
			self._live_tts = None

		if ui_update and hasattr(self, "btn_live_play") and self.btn_live_play:
			# Translators: Button in the document reader to start or pause live reading with AI voice.
			self.btn_live_play.SetLabel(_("Play with Gemini Live (Alt+P)"))
			self.btn_live_stop.Disable()

	def _live_read_loop(self, voice, start_page, stop_event):
		tts = GeminiLiveTTS(voice=voice)
		self._live_tts = tts
		cur_p = start_page
		log.debug(f"Live reader started at page {start_page + 1}/{self.end_page + 1} with voice '{voice}'")

		while (
			cur_p <= self.end_page
			and not stop_event.is_set()
			and not getattr(self, "abort", False)
		):
			while not self._live_pause_event.is_set():
				if stop_event.is_set() or getattr(self, "abort", False):
					break
				time.sleep(0.05)
			if stop_event.is_set() or getattr(self, "abort", False):
				break

			wait_ocr = 0
			if cur_p not in self.page_cache and self._is_ocr_active():
				log.debug(f"Live reader: waiting for OCR on page {cur_p + 1}")
			while cur_p not in self.page_cache and wait_ocr < 600:
				if stop_event.is_set() or getattr(self, "abort", False):
					break
				if not self._is_ocr_active():
					break
				time.sleep(0.1)
				wait_ocr += 1

			if stop_event.is_set() or getattr(self, "abort", False):
				break

			raw_content = self.page_cache.get(cur_p, "")
			page_text = raw_content.strip() if isinstance(raw_content, str) else ""

			if not page_text or _is_failed_ocr_page(page_text):
				log.debug(f"Live reader: skipping empty or failed page {cur_p + 1}")
				cur_p += 1
				if cur_p <= self.end_page:
					wx.CallAfter(self._advance_live_page, cur_p, stop_event)
				continue

			log.debug(f"Live reader: streaming page {cur_p + 1}/{self.end_page + 1} ({len(page_text)} chars)")
			with self._live_player_lock:
				self._live_page_gen += 1
				gen_id = self._live_page_gen
				self._live_chunks_pending = 0
				self._live_play_until = time.time()

			def on_chunk(chunk_data):
				if stop_event.is_set() or getattr(self, "abort", False):
					return
				with self._live_player_lock:
					if gen_id != self._live_page_gen:
						return
					curr_dev = _get_live_output_device()
					if curr_dev != getattr(self, "_current_live_device", None):
						if self._live_player:
							try:
								self._live_player.stop()
								self._live_player.close()
							except Exception:
								pass
						self._current_live_device = curr_dev
						self._live_player = self._create_live_player(curr_dev)
						self._live_player_has_on_done = None
					if not self._live_player:
						return
					duration = len(chunk_data) / 48000.0
					self._live_play_until = max(time.time(), getattr(self, "_live_play_until", 0.0)) + duration
					player = self._live_player
					has_on_done = getattr(self, "_live_player_has_on_done", None)

				if has_on_done is False:
					try:
						player.feed(chunk_data)
					except Exception as feed_err:
						log.debug(f"Live player feed error: {feed_err}")
					return

				def on_done(*args, _gen=gen_id, **kwargs):
					with self._live_player_lock:
						if _gen == self._live_page_gen and self._live_chunks_pending > 0:
							self._live_chunks_pending -= 1

				with self._live_player_lock:
					self._live_chunks_pending += 1

				try:
					player.feed(chunk_data, onDone=on_done)
					self._live_player_has_on_done = True
				except TypeError:
					with self._live_player_lock:
						if gen_id == self._live_page_gen and self._live_chunks_pending > 0:
							self._live_chunks_pending -= 1
					self._live_player_has_on_done = False
					try:
						player.feed(chunk_data)
					except Exception as feed_err:
						log.debug(f"Live player feed error: {feed_err}")
				except Exception as feed_err:
					with self._live_player_lock:
						if gen_id == self._live_page_gen and self._live_chunks_pending > 0:
							self._live_chunks_pending -= 1
					log.debug(f"Live player feed error: {feed_err}")

			def abort_check():
				return stop_event.is_set() or getattr(self, "abort", False)

			try:
				tts.stream(page_text, on_audio_chunk=on_chunk, abort_checker=abort_check)
			except Exception as e:
				log.warning(f"Live TTS stream exception on page {cur_p + 1}: {e}")
				if stop_event.is_set() or getattr(self, "abort", False):
					break

			log.debug(f"Live reader: TTS stream completed for page {cur_p + 1}, waiting for audio playback to finish")
			while True:
				if stop_event.is_set() or getattr(self, "abort", False):
					break
				while not self._live_pause_event.is_set():
					if stop_event.is_set() or getattr(self, "abort", False):
						break
					time.sleep(0.05)
				if stop_event.is_set() or getattr(self, "abort", False):
					break

				with self._live_player_lock:
					pending = self._live_chunks_pending
					play_until = getattr(self, "_live_play_until", 0.0)
					has_on_done = getattr(self, "_live_player_has_on_done", None)
				now = time.time()
				if has_on_done is True:
					if pending <= 0 and now >= play_until + 0.1:
						break
					elif now >= play_until + 0.5:
						log.debug(f"Live reader: audio drain completed by timeout fallback on page {cur_p + 1} (pending={pending})")
						break
				else:
					if now >= play_until + 0.1:
						break
				time.sleep(0.05)

			if stop_event.is_set() or getattr(self, "abort", False):
				break

			log.debug(f"Live reader: page {cur_p + 1} playback finished")
			cur_p += 1
			if cur_p <= self.end_page:
				log.debug(f"Live reader: advancing to page {cur_p + 1}/{self.end_page + 1}")
				wx.CallAfter(self._advance_live_page, cur_p, stop_event)
			else:
				log.debug("Live reader: reached end of document")
				break

		wx.CallAfter(self._on_live_finished, stop_event)

	def _advance_live_page(self, next_page, stop_event=None):
		if getattr(self, "abort", False):
			return
		if stop_event is not None and stop_event.is_set():
			return
		self._auto_advancing = True
		try:
			self.load_page(next_page, at_end=False, announce=False)
			self._record_history()
		finally:
			self._auto_advancing = False

	def _on_live_finished(self, stop_event=None):
		if getattr(self, "abort", False):
			return
		# A reader thread from an earlier playback must not stop the current one.
		if stop_event is not None and stop_event is not self._live_stop_event:
			return
		if self._live_state != self.LIVE_STATE_IDLE:
			self._stop_live_playback()
			# Translators: Spoken announcement when live reading of the document is finished.
			ui.message(_("Reading complete."))

	def on_tts(self, event):
		if not AIHandler.is_tts_supported():
			wx.MessageBox(
				# Translators: Error message when trying to use TTS with an unsupported provider
				_("TTS is not supported by the current provider or configuration."), _("Error"), wx.ICON_ERROR
			)
			return

		p = nvda_config.conf["VisionAssistant"]["active_provider"]
		keys = AIHandler.get_keys(p)
		if not keys and p != "custom":
			wx.MessageBox(_("No API Keys configured."), _("Error"), wx.ICON_ERROR)
			return

		if self.start_page == self.end_page or self.range_count <= 1:
			self.do_tts_current(event)
			return

		menu = wx.Menu()
		# Translators: Menu option for TTS current page
		item_curr = menu.Append(wx.ID_ANY, _("Generate for Current Page"))
		# Translators: Menu option for TTS all pages
		item_all = menu.Append(wx.ID_ANY, _("Generate for All Pages"))
		# Translators: Menu option for TTS custom page range
		item_range = menu.Append(wx.ID_ANY, _("Generate for Page Range..."))
		self.Bind(wx.EVT_MENU, self.do_tts_current, item_curr)
		self.Bind(wx.EVT_MENU, self.do_tts_all, item_all)
		self.Bind(wx.EVT_MENU, self.do_tts_range, item_range)
		self.PopupMenu(menu)
		menu.Destroy()

	def do_tts_current(self, event):
		text = self.txt_content.GetValue().strip()
		if not text:
			# Translators: Error message when text field is empty
			wx.MessageBox(_("No text to read."), "Error")
			return
		self._save_tts(text)

	def do_tts_range(self, event):
		min_p = self.start_page + 1
		max_p = self.end_page + 1
		curr_p = self.current_page + 1

		dlg = AudioRangeDialog(self, min_page=min_p, max_page=max_p, current_page=curr_p)
		if dlg.ShowModal() != wx.ID_OK:
			dlg.Destroy()
			return

		from_p = dlg.spin_from.GetValue()
		to_p = dlg.spin_to.GetValue()
		dlg.Destroy()

		if from_p > to_p:
			from_p, to_p = to_p, from_p

		start_idx = from_p - 1
		end_idx = to_p - 1

		failed_pages = [p for p in self._get_failed_pages() if start_idx <= p <= end_idx]
		if failed_pages:
			total_selected = end_idx - start_idx + 1
			msg = _(
				# Translators: Confirmation message when user attempts to save or export a document that has missing or failed pages. {missing} is the number of unprocessed/failed pages, {total} is the total selected pages.
				"There are {missing} pages out of {total} that are not processed or failed.\nDo you want to continue anyway?"
			).format(missing=len(failed_pages), total=total_selected)
			# Translators: Title of the confirmation dialog when saving an incomplete document.
			title = _("Incomplete Document")
			if wx.MessageBox(msg, title, wx.YES_NO | wx.ICON_WARNING, self) != wx.YES:
				return

		threading.Thread(target=self.tts_batch_thread, args=(start_idx, end_idx), daemon=True).start()

	def do_tts_all(self, event):
		failed_pages = self._get_failed_pages()
		if failed_pages:
			msg = _(
				# Translators: Confirmation message when user attempts to save or export a document that has missing or failed pages. {missing} is the number of unprocessed/failed pages, {total} is the total selected pages.
				"There are {missing} pages out of {total} that are not processed or failed.\nDo you want to continue anyway?"
			).format(
				missing=len(failed_pages),
				total=self.range_count,
			)
			# Translators: Title of the confirmation dialog when saving an incomplete document.
			title = _("Incomplete Document")
			if wx.MessageBox(msg, title, wx.YES_NO | wx.ICON_WARNING, self) != wx.YES:
				return
		threading.Thread(target=self.tts_batch_thread, args=(self.start_page, self.end_page), daemon=True).start()

	def tts_batch_thread(self, range_start=None, range_end=None):
		if range_start is None:
			range_start = self.start_page
		if range_end is None:
			range_end = self.end_page

		page_texts = []
		# Translators: Message while gathering text
		plugin_state.speak_status(_("Gathering text for audio..."))
		for i in range(range_start, range_end + 1):
			if getattr(self, "abort", False):
				return
			wait_count = 0
			while i not in self.page_cache and wait_count < 600:
				if getattr(self, "abort", False):
					return
				if not self._is_ocr_active():
					break
				time.sleep(0.1)
				wait_count += 1
			if getattr(self, "abort", False):
				return
			# Translators: Placeholder text shown in the document reader when processing takes too long
			page_texts.append(self.page_cache.get(i, _("[Processing timeout]")))
		if getattr(self, "abort", False):
			return
		if not any((p or "").strip() for p in page_texts):
			return
		wx.CallAfter(self._save_tts, page_texts)

	def _save_tts(self, text):
		default_name = ""
		default_dir = ""
		if self.v_doc and self.v_doc.file_paths:
			first_path = self.v_doc.file_paths[0]
			base = os.path.basename(first_path)
			name, _ext = os.path.splitext(base)
			default_name = name + ".mp3"
			src_dir = os.path.dirname(first_path)
			if src_dir and os.path.isdir(src_dir):
				default_dir = src_dir
		if not default_dir:
			cfg_dir = nvda_config.conf["VisionAssistant"].get("exportPath", "")
			if cfg_dir and os.path.isdir(cfg_dir):
				default_dir = cfg_dir
		path = get_file_path(
			# Translators: File dialog title for saving audio
			_("Save Audio"),
			"MP3 Files (*.mp3)|*.mp3|WAV Files (*.wav)|*.wav",
			mode="save",
			default_name=default_name,
			default_dir=default_dir,
		)
		if path:
			voice = nvda_config.conf["VisionAssistant"]["tts_voice"]
			if hasattr(self, "voice_sel") and self.voice_sel:
				sel = self.voice_sel.GetSelection()
				if sel != wx.NOT_FOUND:
					voice = self.voice_sel.GetClientData(sel)
			engine = "standard"
			if hasattr(self, "engine_sel") and self.engine_sel:
				engine = self.engine_sel.GetClientData(self.engine_sel.GetSelection())
			threading.Thread(target=self.tts_worker, args=(text, voice, path, engine), daemon=True).start()

	def tts_worker(self, text, voice, path, engine="standard"):
		pages = text if isinstance(text, list) else [text]
		total_chars = sum(len(p or "") for p in pages)
		log.info(
			f"TTS started: engine={engine}, voice={voice}, chars={total_chars}, pages={len(pages)}, output={path}"
		)
		# Translators: Message while generating audio
		msg = _("Generating Audio...")
		if plugin_state.plugin_instance:
			plugin_state.plugin_instance.current_status = msg
		plugin_state.speak_status(msg)
		try:
			if engine == "live":
				live_tts = GeminiLiveTTS(voice)
				pcm_parts = []
				try:
					for idx, page_text in enumerate(pages, 1):
						page_text = (page_text or "").strip()
						if not page_text:
							continue
						# Translators: Status message showing per-page audio generation progress. {current} and {total} are page numbers.
						page_msg = _("Generating audio for page {current} of {total}...").format(
							current=idx, total=len(pages)
						)
						if plugin_state.plugin_instance:
							plugin_state.plugin_instance.current_status = page_msg
						plugin_state.speak_status(page_msg)
						data = live_tts.generate(page_text, timeout=180)
						if not data:
							wx.CallAfter(
								wx.MessageBox,
								# Translators: Error message when the Gemini Live TTS engine returns no audio.
								_("TTS Error: Gemini Live returned no audio."),
								_("Error"),
								wx.ICON_ERROR,
							)
							if plugin_state.plugin_instance:
								plugin_state.plugin_instance.current_status = _("Idle")
							return
						pcm_parts.append(data)
				finally:
					live_tts.close()
				audio_data = b"".join(pcm_parts)
				if not audio_data:
					wx.CallAfter(
						wx.MessageBox,
						# Translators: Error message when the Gemini Live TTS engine returns no audio.
						_("TTS Error: Gemini Live returned no audio."),
						_("Error"),
						wx.ICON_ERROR,
					)
					if plugin_state.plugin_instance:
						plugin_state.plugin_instance.current_status = _("Idle")
					return
				is_raw_pcm = True
			else:
				full_text = "\n".join(p for p in pages if p and p.strip()).strip()
				audio_b64, is_raw_pcm = AIHandler.generate_speech(full_text, voice)
				if not audio_b64 or is_ai_error(audio_b64):
					# Translators: Fallback error message during text-to-speech generation.
					err_msg = ai_error_message(audio_b64) if audio_b64 else _("Unknown Error")
					wx.CallAfter(
						wx.MessageBox,
						_("TTS Error: {error}").format(error=err_msg),
						_("Error"),
						wx.ICON_ERROR,
					)
					if plugin_state.plugin_instance:
						plugin_state.plugin_instance.current_status = _("Idle")
					return

				missing_padding = len(audio_b64) % 4
				if missing_padding:
					audio_b64 += "=" * (4 - missing_padding)
				audio_data = base64.b64decode(audio_b64)

			if not is_raw_pcm:
				with open(path, "wb") as f:
					f.write(audio_data)
			else:
				if path.lower().endswith(".mp3"):
					lame_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), "lib", "lame.exe")
					if not os.path.exists(lame_path):
						wx.CallAfter(
							# Translators: Error message when the MP3 encoder (LAME) is missing.
							wx.MessageBox, _("lame.exe not found in lib folder."), "Error", wx.ICON_ERROR
						)
						if plugin_state.plugin_instance:
							plugin_state.plugin_instance.current_status = _("Idle")
						return
					process = subprocess.Popen(
						[
							lame_path,
							"-r",
							"-s",
							"24",
							"-m",
							"m",
							"-b",
							"128",
							"--bitwidth",
							"16",
							"--resample",
							"24",
							"-q",
							"0",
							"-",
							path,
						],
						stdin=subprocess.PIPE,
						stdout=subprocess.PIPE,
						stderr=subprocess.PIPE,
						creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
					)
					process.communicate(input=audio_data)
				else:
					with wave.open(path, "wb") as wf:
						wf.setnchannels(1)
						wf.setsampwidth(2)
						wf.setframerate(24000)
						wf.writeframes(audio_data)

			# Translators: Spoken message when audio is saved
			res_msg = _("Audio Saved")
			if plugin_state.plugin_instance:
				plugin_state.plugin_instance.current_status = _("Idle")
			plugin_state.speak_status(res_msg)
			wx.CallAfter(
				wx.MessageBox,
				# Translators: Success message shown when narration generation is successfully completed with silence detection.
				_("Audio file generated and saved successfully."),
				_("Success"),
				wx.OK | wx.ICON_INFORMATION,
			)
		except Exception as e:
			log.error(f"TTS generation failed: {e}", exc_info=True)
			if plugin_state.plugin_instance:
				plugin_state.plugin_instance.current_status = _("Idle")
			# Translators: Success message after generating TTS audio.
			wx.CallAfter(wx.MessageBox, _("TTS Error: {error}").format(error=e), _("Error"), wx.ICON_ERROR)

	def on_ask(self, event):
		if getattr(self, "is_text_doc", False):
			return
		p = nvda_config.conf["VisionAssistant"]["active_provider"]
		keys = AIHandler.get_keys(p)
		if not keys and p != "custom":
			wx.MessageBox(_("No API Keys configured."), _("Error"), wx.ICON_ERROR)
			return
		if ChatDialog.instance:
			ChatDialog.instance.Raise()
			ChatDialog.instance.SetFocus()
			return
		file_path, _unused = self.v_doc.get_page_info(self.current_page)
		if file_path:
			dlg = ChatDialog(self, file_path)
			dlg.Show()

	def on_save_all(self, event):
		failed_pages = self._get_failed_pages()
		if failed_pages:
			msg = _(
				# Translators: Confirmation message when user attempts to save or export a document that has missing or failed pages. {missing} is the number of unprocessed/failed pages, {total} is the total selected pages.
				"There are {missing} pages out of {total} that are not processed or failed.\nDo you want to continue anyway?"
			).format(
				missing=len(failed_pages),
				total=self.range_count,
			)
			# Translators: Title of the confirmation dialog when saving an incomplete document.
			title = _("Incomplete Document")
			if wx.MessageBox(msg, title, wx.YES_NO | wx.ICON_WARNING, self) != wx.YES:
				return

		wildcard = "Text File (*.txt)|*.txt|HTML File (*.html)|*.html"
		default_name = ""
		default_dir = ""
		if self.v_doc and self.v_doc.file_paths:
			first_path = self.v_doc.file_paths[0]
			base = os.path.basename(first_path)
			name, _ext = os.path.splitext(base)
			default_name = name + ".txt"
			src_dir = os.path.dirname(first_path)
			if src_dir and os.path.isdir(src_dir):
				default_dir = src_dir
		if not default_dir:
			cfg_dir = nvda_config.conf["VisionAssistant"].get("exportPath", "")
			if cfg_dir and os.path.isdir(cfg_dir):
				default_dir = cfg_dir
		# Translators: File dialog title for saving
		path = get_file_path(_("Save"), wildcard, mode="save", default_name=default_name, default_dir=default_dir)
		if path:
			is_html = path.lower().endswith(".html")
			self.btn_save.Disable()
			threading.Thread(target=self.save_thread, args=(path, is_html), daemon=True).start()

	def save_thread(self, path, is_html):
		full_content = []
		log.info(
			f"Document save started: path={path}, format={'html' if is_html else 'txt'}, pages={self.start_page + 1}-{self.end_page + 1}"
		)
		try:
			for i in range(self.start_page, self.end_page + 1):
				if getattr(self, "abort", False):
					log.info("Document save aborted.")
					return

				if i not in self.page_cache:
					# Translators: Message showing save progress
					wx.CallAfter(self._set_status_label, _("Saving Page {num}...").format(num=i + 1))

				wait_count = 0
				while i not in self.page_cache and wait_count < 600:
					if getattr(self, "abort", False):
						return
					if not self._is_ocr_active():
						break
					time.sleep(0.1)
					wait_count += 1

				if getattr(self, "abort", False):
					return

				txt = self.page_cache.get(i, _("[Processing timeout]"))

				include_page_nums = nvda_config.conf["VisionAssistant"].get(
					"document_export_page_numbers", True
				)

				if is_html:
					h = markdown_to_html(txt)
					if "<body>" in h:
						h = h.split("<body>")[1].split("</body>")[0]
					sep = (
						"" if i == self.start_page else '<br clear="all" style="page-break-before:always" />'
					)
					div_dir = 'dir="rtl" style="direction: rtl; text-align: right;"' if is_rtl_text(txt) else 'dir="auto"'
					if include_page_nums:
						page_label = _("Page {num}").format(num=i + 1)
						full_content.append(f'{sep}<div {div_dir}><h2>{page_label}</h2>{h}</div>')
					else:
						full_content.append(f'{sep}<div {div_dir}>{h}</div>')
				else:
					if include_page_nums:
						sep = "" if i == self.start_page else "\n"
						full_content.append(f"{sep}--- Page {i + 1} ---\n{txt}\n")
					else:
						sep = "" if i == self.start_page else "\n"
						full_content.append(f"{sep}{txt}\n")
			if getattr(self, "abort", False):
				return
			with open(path, "w", encoding="utf-8-sig") as f:
				if is_html:
					raw_body = "".join(full_content)
					is_doc_rtl = is_rtl_text(raw_body)
					if is_doc_rtl:
						f.write(
							f'<!DOCTYPE html><html lang="fa" dir="rtl"><head><meta charset="UTF-8">'
							f'<style>'
							f'body{{font-family:Tahoma,"Segoe UI",Arial,sans-serif;direction:rtl;text-align:right;line-height:1.6;padding:20px;color:#333;margin:0 auto}}'
							f'h1,h2,h3{{color:#2c3e50;border-bottom:1px solid #eee;padding-bottom:5px;direction:rtl;text-align:right}}'
							f'table{{direction:rtl;text-align:right;width:100%;border-collapse:collapse;margin-bottom:10px}}'
							f'td,th{{border:1px solid #ccc;padding:8px;text-align:right;direction:rtl}}'
							f'pre{{background-color:#f4f4f4;padding:10px;border-radius:5px;overflow-x:auto;font-family:Consolas,monospace;direction:ltr;text-align:left}}'
							f'code{{background-color:#f4f4f4;padding:2px 5px;border-radius:3px;font-family:Consolas,monospace;direction:ltr}}'
							f'</style>'
							f'</head><body dir="rtl" style="direction: rtl; text-align: right; font-family: Tahoma, \'Segoe UI\', Arial, sans-serif;">{raw_body}</body></html>'
						)
					else:
						f.write(
							f'<!DOCTYPE html><html lang="en" dir="ltr"><head><meta charset="UTF-8">'
							f'<style>'
							f'body{{font-family:"Segoe UI",Arial,sans-serif;line-height:1.6;padding:20px;color:#333;margin:0 auto}}'
							f'h1,h2,h3{{color:#2c3e50;border-bottom:1px solid #eee;padding-bottom:5px}}'
							f'table{{width:100%;border-collapse:collapse;margin-bottom:10px}}'
							f'td,th{{border:1px solid #ccc;padding:8px;text-align:left}}'
							f'pre{{background-color:#f4f4f4;padding:10px;border-radius:5px;overflow-x:auto;font-family:Consolas,monospace}}'
							f'code{{background-color:#f4f4f4;padding:2px 5px;border-radius:3px;font-family:Consolas,monospace}}'
							f'</style>'
							f'</head><body>{raw_body}</body></html>'
						)
				else:
					f.write("\n".join(full_content))
			# Translators: Status label when save is complete
			wx.CallAfter(self._set_status_label, _("Saved"))
			# Translators: Message shown when a document file has been successfully saved to disk.
			file_saved_msg = _("File saved successfully.")
			if not getattr(self, "abort", False):
				wx.CallAfter(wx.MessageBox, file_saved_msg, _("Success"), wx.OK | wx.ICON_INFORMATION)
		except Exception as e:
			log.error(f"Document save failed: {e}", exc_info=True)
			if not getattr(self, "abort", False):
				wx.CallAfter(
					# Translators: Error message when saving a document fails. {error} is the error details.
					wx.MessageBox, _("Save Error: {error}").format(error=e), _("Error"), wx.ICON_ERROR
				)
		finally:
			wx.CallAfter(self._enable_save_button)

	def _refresh_minimax_voices_in_format_dialog(self):
		try:
			nvda_config.conf["VisionAssistant"]["minimax_voices_cache"] = ""
			nvda_config.conf["VisionAssistant"]["minimax_voices_cache_time"] = 0
			voices = AIHandler.get_voices("minimax")
			if voices and hasattr(self, "voice_sel") and self.voice_sel:
				wx.CallAfter(self._populate_format_voice_sel, voices)
		except Exception as e:
			log.warning(f"Background MiniMax voice refresh (format dialog) failed: {e}")

	def _populate_format_voice_sel(self, voices):
		try:
			if not hasattr(self, "voice_sel") or not self.voice_sel:
				return
			self.voice_sel.Clear()
			for v in voices:
				self.voice_sel.Append(f"{v[0]} - {v[1]}", v[0])
			curr_voice = nvda_config.conf["VisionAssistant"].get("tts_voice", "English_expressive_narrator")
			for i in range(self.voice_sel.GetCount()):
				if self.voice_sel.GetClientData(i) == curr_voice:
					self.voice_sel.SetSelection(i)
					return
			if self.voice_sel.GetCount() > 0:
				self.voice_sel.SetSelection(0)
		except Exception as e:
			log.warning(f"Failed to populate format voice_sel: {e}")
