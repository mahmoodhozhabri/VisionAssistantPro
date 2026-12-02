# -*- coding: utf-8 -*-
import base64
import logging
import os
import re
import subprocess
import threading
import time
import wave
import addonHandler
import config as nvda_config
import ui
import wx

from .. import vision_config
from ..ai.core import AIHandler
from ..ai.live_session import LiveSession
from ..dialogs.document import _get_live_output_device
from ..utils.system import clean_markdown, get_file_path, is_rtl_text, markdown_to_html, show_error_dialog

addonHandler.initTranslation()
log = logging.getLogger(__name__)


class LiveDocumentReaderDialog(wx.Dialog):
	STATE_IDLE = 0
	STATE_PLAYING = 1
	STATE_PAUSED = 2
	instance = None

	@property
	def start_page(self):
		val = getattr(self, "_start_page", 0)
		return val if isinstance(val, int) else 0

	@start_page.setter
	def start_page(self, val):
		self._start_page = val

	@property
	def end_page(self):
		val = getattr(self, "_end_page", None)
		if isinstance(val, int):
			return val
		tot = getattr(self, "total_pages", 1)
		return tot - 1 if isinstance(tot, int) else 0

	@end_page.setter
	def end_page(self, val):
		self._end_page = val

	@property
	def range_count(self):
		val = getattr(self, "_range_count", None)
		return val if isinstance(val, int) else (self.end_page - self.start_page + 1)

	@range_count.setter
	def range_count(self, val):
		self._range_count = val

	def __init__(self, parent, v_doc, start_page=0, end_page=None, do_translate=False, target_lang=""):
		# Translators: Dialog title for Live Document Reader.
		title = _("{name} - Live Document Reader").format(name=vision_config.ADDON_NAME)
		super().__init__(
			parent,
			title=title,
			size=(800, 600),
			style=wx.DEFAULT_DIALOG_STYLE | wx.RESIZE_BORDER,
		)
		LiveDocumentReaderDialog.instance = self
		self.v_doc = v_doc
		self.total_pages = max(1, getattr(v_doc, "total_pages", 1))
		self.start_page = max(0, min(self.total_pages - 1, int(start_page)))
		if end_page is None:
			self.end_page = self.total_pages - 1
		else:
			self.end_page = max(self.start_page, min(self.total_pages - 1, int(end_page)))
		self.range_count = self.end_page - self.start_page + 1
		self.current_page = self.start_page
		self.do_translate = do_translate
		self.target_lang = target_lang
		self.page_cache = {}
		self.audio_cache = {}
		self.session = None
		self._live_state = self.STATE_PLAYING
		self._is_stopped = False
		self._is_paused = False
		self._closing = False
		self._page_cancelled = False
		self._connection_dropped = False
		self._page_error = False
		self._turn_completed = threading.Event()
		self._reading_thread = None
		self._current_page_text = ""

		panel = wx.Panel(self)
		vbox = wx.BoxSizer(wx.VERTICAL)

		# Translators: Status message shown when establishing connection to Gemini Live.
		self.lbl_status = wx.StaticText(panel, label=_("Connecting to Gemini Live..."))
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

		# Translators: Subtitle for a document history entry showing the current page. {page} is the current page and {total} is the total number of pages.
		page_label = _("Page {page} of {total}").format(page=self.current_page + 1, total=self.total_pages)
		self.lbl_page = wx.StaticText(panel, label=page_label)
		self.lbl_page.Hide()

		# Translators: Label for Go To Page
		hbox_nav.Add(wx.StaticText(panel, label=_("Go to:")), 0, wx.ALIGN_CENTER_VERTICAL | wx.RIGHT, 5)
		choices = [str(i + 1) for i in range(self.start_page, self.end_page + 1)]
		self.cmb_pages = wx.Choice(panel, choices=choices)
		self.cmb_pages.SetSelection(self.current_page - self.start_page)
		self.cmb_pages.Bind(wx.EVT_CHOICE, self.on_page_select)
		hbox_nav.Add(self.cmb_pages, 0, wx.RIGHT, 15)
		vbox.Add(hbox_nav, 0, wx.ALIGN_CENTER | wx.ALL, 10)

		self.btn_next.MoveAfterInTabOrder(self.btn_prev)
		self.cmb_pages.MoveAfterInTabOrder(self.btn_next)

		hbox_voice = wx.BoxSizer(wx.HORIZONTAL)
		# Translators: Label for the TTS voice selector in settings.
		lbl_voice = wx.StaticText(panel, label=_("Voice:"))
		hbox_voice.Add(lbl_voice, 0, wx.ALIGN_CENTER_VERTICAL | wx.RIGHT, 5)
		self.voice_sel = wx.Choice(panel)
		for v in vision_config.GEMINI_VOICES:
			self.voice_sel.Append(f"{v[0]} - {v[1]}", v[0])
		curr_voice = nvda_config.conf["VisionAssistant"].get("tts_voice", "Puck")
		try:
			v_idx = next(i for i, v in enumerate(vision_config.GEMINI_VOICES) if v[0] == curr_voice)
			self.voice_sel.SetSelection(v_idx)
		except Exception:
			self.voice_sel.SetSelection(0)
		self.voice_sel.Bind(wx.EVT_CHOICE, self.on_voice_change)
		hbox_voice.Add(self.voice_sel, 1, wx.EXPAND)
		vbox.Add(hbox_voice, 0, wx.EXPAND | wx.LEFT | wx.RIGHT | wx.BOTTOM, 10)

		hbox_thinking = wx.BoxSizer(wx.HORIZONTAL)
		# Translators: Label for Thinking Depth selection in the Live Assistant window.
		lbl_thinking = wx.StaticText(panel, label=_("Thinking &Depth:"))
		hbox_thinking.Add(lbl_thinking, 0, wx.ALIGN_CENTER_VERTICAL | wx.RIGHT, 5)

		from ..utils.media_capture import (
			live_thinking_choices,
			live_thinking_level,
			live_thinking_supported,
			resolve_live_model,
		)

		live_model = resolve_live_model()
		self.thinking_choices = live_thinking_choices(live_model)
		self.thinking_sel = wx.Choice(panel, choices=[x[0] for x in self.thinking_choices])
		curr_thinking = live_thinking_level(
			live_model, nvda_config.conf["VisionAssistant"].get("live_thinking_level", "medium")
		)
		self.thinking_sel.SetSelection(
			next((i for i, x in enumerate(self.thinking_choices) if x[1] == curr_thinking), 0)
		)
		if not live_thinking_supported(live_model):
			self.thinking_sel.Enable(False)
			self.thinking_sel.SetSelection(
				next((i for i, x in enumerate(self.thinking_choices) if x[1] == "medium"), 0)
			)

		self.thinking_sel.Bind(wx.EVT_CHOICE, self.on_thinking_change)
		hbox_thinking.Add(self.thinking_sel, 1, wx.EXPAND)
		vbox.Add(hbox_thinking, 0, wx.EXPAND | wx.LEFT | wx.RIGHT | wx.BOTTOM, 10)

		hbox_actions = wx.BoxSizer(wx.HORIZONTAL)
		# Translators: Button in Live Document Reader to pause reading.
		self.btn_play = wx.Button(panel, label=_("Pause (Alt+P)"))
		self.btn_play.Bind(wx.EVT_BUTTON, self.on_play_toggle)
		hbox_actions.Add(self.btn_play, 0, wx.RIGHT, 5)

		# Translators: Button in Live Document Reader to stop reading.
		self.btn_stop = wx.Button(panel, label=_("Stop (Alt+X)"))
		self.btn_stop.Bind(wx.EVT_BUTTON, self.on_stop)
		hbox_actions.Add(self.btn_stop, 0, wx.RIGHT, 5)

		# Translators: Button to save text
		self.btn_save = wx.Button(panel, label=_("Save (Alt+S)"))
		self.btn_save.Bind(wx.EVT_BUTTON, self.on_save)
		hbox_actions.Add(self.btn_save, 0, wx.RIGHT, 5)

		# Translators: Button to save audio in Live Document Reader.
		self.btn_save_audio = wx.Button(panel, label=_("Save Audio (Alt+A)"))
		self.btn_save_audio.Bind(wx.EVT_BUTTON, self.on_save_audio)
		hbox_actions.Add(self.btn_save_audio, 0, wx.RIGHT, 5)

		# Translators: Button to close chat dialog
		self.btn_close = wx.Button(panel, wx.ID_CLOSE, label=_("Close"))
		self.btn_close.Bind(wx.EVT_BUTTON, self.on_close)
		hbox_actions.Add(self.btn_close, 0)
		vbox.Add(hbox_actions, 0, wx.ALIGN_CENTER | wx.ALL, 5)

		panel.SetSizer(vbox)

		accel_list = [
			(wx.ACCEL_CTRL, wx.WXK_PAGEDOWN, self.btn_next.GetId()),
			(wx.ACCEL_CTRL, wx.WXK_PAGEUP, self.btn_prev.GetId()),
			(wx.ACCEL_ALT, ord("P"), self.btn_play.GetId()),
			(wx.ACCEL_ALT, ord("X"), self.btn_stop.GetId()),
			(wx.ACCEL_CTRL, ord("S"), self.btn_save.GetId()),
			(wx.ACCEL_ALT, ord("S"), self.btn_save.GetId()),
			(wx.ACCEL_ALT, ord("A"), self.btn_save_audio.GetId()),
			(wx.ACCEL_NORMAL, wx.WXK_ESCAPE, self.btn_close.GetId()),
		]
		self.SetAcceleratorTable(wx.AcceleratorTable(accel_list))
		self.Bind(wx.EVT_CLOSE, self.on_close)
		self.CenterOnScreen()
		self._update_nav_buttons()
		self.voice_sel.MoveAfterInTabOrder(self.cmb_pages)
		self.thinking_sel.MoveAfterInTabOrder(self.voice_sel)
		self.txt_content.SetFocus()
		wx.CallAfter(self.start_reading)

	def _update_nav_buttons(self):
		self.btn_prev.Enable(self.current_page > self.start_page)
		self.btn_next.Enable(self.current_page < self.end_page)

	def _set_status_label(self, text):
		if hasattr(self, "lbl_status") and self.lbl_status:
			self.lbl_status.SetLabel(text)

	def _get_selected_voice(self):
		if hasattr(self, "voice_sel") and self.voice_sel:
			sel = self.voice_sel.GetSelection()
			if sel != wx.NOT_FOUND:
				return vision_config.GEMINI_VOICES[sel][0]
		return nvda_config.conf["VisionAssistant"].get("tts_voice", "Puck")

	def on_voice_change(self, event=None):
		voice = self._get_selected_voice()
		nvda_config.conf["VisionAssistant"]["tts_voice"] = voice
		if self.session and hasattr(self.session, "voice"):
			self.session.voice = voice

	def _get_selected_thinking(self):
		if hasattr(self, "thinking_sel") and self.thinking_sel:
			sel = self.thinking_sel.GetSelection()
			if sel != wx.NOT_FOUND and sel < len(self.thinking_choices):
				return self.thinking_choices[sel][1]
		return nvda_config.conf["VisionAssistant"].get("live_thinking_level", "medium")

	def on_thinking_change(self, event=None):
		if not hasattr(self, "thinking_sel") or not self.thinking_sel:
			return
		sel = self.thinking_sel.GetSelection()
		if sel != wx.NOT_FOUND:
			from ..utils.media_capture import live_thinking_level, resolve_live_model

			value = live_thinking_level(resolve_live_model(), self.thinking_choices[sel][1])
			nvda_config.conf["VisionAssistant"]["live_thinking_level"] = value
			index = next((i for i, x in enumerate(self.thinking_choices) if x[1] == value), sel)
			if index != sel:
				self.thinking_sel.SetSelection(index)
			if self.session and hasattr(self.session, "thinking_level"):
				self.session.thinking_level = value

	def start_reading(self):
		keys = AIHandler.get_keys("gemini")
		if not keys:
			show_error_dialog(
				# Translators: Error message shown when attempting live reading without a configured Gemini API key.
				_("Gemini API key is required for live reading. Please configure a key in settings.")
			)
			self.Close()
			return

		self._init_session()
		self._live_state = self.STATE_PLAYING
		self._is_stopped = False
		self._is_paused = False
		# Translators: Button in Live Document Reader to pause reading.
		self.btn_play.SetLabel(_("Pause (Alt+P)"))
		self.btn_stop.Enable()
		threading.Thread(target=self._start_session_worker, daemon=True).start()
		self._reading_thread = threading.Thread(target=self._document_read_loop, daemon=True)
		self._reading_thread.start()

	def _init_session(self):
		prompt_key = "live_document_reader_translate" if self.do_translate else "live_document_reader"
		resolved_lang = self.target_lang
		if resolved_lang:
			try:
				import languageHandler
				resolved_lang = languageHandler.getLanguageDescription(resolved_lang) or resolved_lang
			except Exception:
				pass
		self.session = LiveSession(
			on_text=self._on_live_text,
			on_status=self._on_live_status,
			on_closed=self._on_live_closed,
			on_stream=self._on_live_stream,
			on_turn_complete=self._on_turn_complete,
			on_audio_chunk=self._on_live_audio_chunk,
			prompt_key=prompt_key,
			target_lang=resolved_lang,
			greet=False,
			announce_start=False,
			audio_source="silence",
			push_to_talk=False,
			barge_in=False,
			voice_enabled=True,
			thinking_level=self._get_selected_thinking(),
			output_device=_get_live_output_device(),
			voice=self._get_selected_voice(),
		)

	def _on_live_audio_chunk(self, chunk):
		if not chunk or getattr(self, "_page_cancelled", False) is True:
			return
		self.audio_cache.setdefault(self.current_page, []).append(chunk)

	def _start_session_worker(self):
		session = self.session
		if session and not session.start():
			wx.CallAfter(self._on_live_closed)

	def _reconnect_session(self):
		if self.session:
			try:
				self.session.on_closed = None
				self.session.stop()
			except Exception:
				pass
		self._connection_dropped = False
		self._page_error = False
		self._init_session()
		if not self.session.start():
			return False
		wait_count = 0
		while not getattr(self.session, "ready", False) and wait_count < 100:
			if self._is_stopped or self._closing:
				return False
			time.sleep(0.05)
			wait_count += 1
		self._connection_dropped = False
		self._page_error = False
		return bool(getattr(self.session, "ready", False))

	def _get_image_prompt(self):
		from ..prompt_utils import get_prompt_text, apply_prompt_template
		resolved_lang = self.target_lang
		if resolved_lang:
			try:
				import languageHandler
				resolved_lang = languageHandler.getLanguageDescription(resolved_lang) or resolved_lang
			except Exception:
				pass
		if self.do_translate and resolved_lang:
			template = get_prompt_text("live_document_reader_page_turn_translate") or (
				"Please read all visible content and every piece of text on this page out loud, translating everything into {target_lang} for the blind listener without skipping or omitting anything. Voice every piece of text found."
			)
			return apply_prompt_template(template, [("target_lang", resolved_lang)])
		template = get_prompt_text("live_document_reader_page_turn") or (
			"Please read all visible content and every piece of text on this page out loud for the blind listener without skipping or omitting anything. Voice every piece of text found."
		)
		return apply_prompt_template(template, [])

	def _send_page(self, page_idx):
		try:
			import fitz
			f_path, f_idx = self.v_doc.get_page_info(page_idx)
			ext = os.path.splitext(f_path)[1].lower()
			if ext in (".txt", ".html", ".htm") and f_path in self.v_doc.text_pages:
				pages = self.v_doc.text_pages[f_path]
				text = pages[f_idx] if f_idx < len(pages) else ""
				if not text.strip():
					self._turn_completed.set()
					return True
				return self.session.send_client_text(text)
			else:
				doc = fitz.open(f_path)
				page = doc[f_idx]
				rect = page.rect
				max_dim = max(rect.width, rect.height)
				scale = min(1.5, max(1.0, 1024.0 / max_dim)) if max_dim > 0 else 1.2
				pix = page.get_pixmap(matrix=fitz.Matrix(scale, scale))
				if isinstance(pix, fitz.Pixmap) and (pix.alpha or pix.n >= 4):
					pix = fitz.Pixmap(fitz.csRGB, pix)
				jpeg_bytes = pix.tobytes("jpg", jpg_quality=75)
				doc.close()
				jpeg_b64 = base64.b64encode(jpeg_bytes).decode("utf-8")
				prompt = self._get_image_prompt()
				return self.session.send_image_turn(jpeg_b64, prompt)
		except Exception as e:
			log.error(f"Error preparing page {page_idx + 1}: {e}", exc_info=True)
			return False

	def _document_read_loop(self):
		wait_ready = 0
		while not self._is_stopped and not self._closing:
			if self.session and getattr(self.session, "ready", False):
				break
			time.sleep(0.05)
			wait_ready += 1
			if wait_ready > 300:
				# Translators: Error when connection times out
				wx.CallAfter(self._set_status_label, _("Connection timed out."))
				return

		page_retries = 0
		while self.current_page <= self.end_page and not self._is_stopped and not self._closing:
			while self._is_paused and not self._is_stopped and not self._closing:
				time.sleep(0.05)
			if self._is_stopped or self._closing:
				break

			cur_p = self.current_page
			self._page_cancelled = False
			self._connection_dropped = False
			self._page_error = False
			self._turn_completed.clear()
			self._current_page_text = ""
			self.audio_cache[cur_p] = []

			wx.CallAfter(self._on_start_page_ui, cur_p)

			if not self.session or not getattr(self.session, "_running", False) or not getattr(self.session, "ready", False):
				if not self._reconnect_session():
					page_retries += 1
					if page_retries > 3:
						# Translators: Error when connection is lost
						wx.CallAfter(self._set_status_label, _("Connection lost."))
						break
					time.sleep(1.0)
					continue

			success = self._send_page(cur_p)
			if not success:
				log.warning(f"Live document reader: failed to send page {cur_p + 1}")
				page_retries += 1
				if page_retries > 3:
					wx.CallAfter(self._set_status_label, _("Connection lost."))
					if self.current_page < self.end_page:
						self.current_page += 1
						page_retries = 0
						continue
					else:
						break
				self._reconnect_session()
				time.sleep(1.0)
				continue

			while not self._turn_completed.is_set():
				if self._is_stopped or self._closing or getattr(self, "_page_cancelled", False) is True or self._connection_dropped:
					break
				while self._is_paused and not self._is_stopped and not self._closing:
					time.sleep(0.05)
				time.sleep(0.05)

			if self._is_stopped or self._closing:
				break
			if getattr(self, "_page_cancelled", False) is True:
				page_retries = 0
				if self.session:
					self._reconnect_session()
				continue

			if self._connection_dropped or self._page_error:
				page_retries += 1
				if page_retries <= 3:
					log.warning(f"Connection dropped or error on page {cur_p + 1}, retrying (attempt {page_retries}/3)...")
					self._reconnect_session()
					continue
				else:
					log.error(f"Max retries reached on page {cur_p + 1}")
					if self.current_page < self.end_page:
						self.current_page += 1
						page_retries = 0
						continue
					else:
						break

			wait_audio_ticks = 0
			while not self.audio_cache.get(cur_p) and wait_audio_ticks < 40:
				if self._is_stopped or self._closing or getattr(self, "_page_cancelled", False) is True or self._connection_dropped:
					break
				while self._is_paused and not self._is_stopped and not self._closing:
					time.sleep(0.05)
				time.sleep(0.05)
				wait_audio_ticks += 1

			if self._is_stopped or self._closing:
				break
			if getattr(self, "_page_cancelled", False) is True:
				page_retries = 0
				if self.session:
					self._reconnect_session()
				continue

			if self._connection_dropped:
				page_retries += 1
				if page_retries <= 3:
					log.warning(f"Connection dropped during audio wait on page {cur_p + 1}, retrying (attempt {page_retries}/3)...")
					self._reconnect_session()
					continue
				else:
					log.error(f"Max retries reached on page {cur_p + 1}")
					if self.current_page < self.end_page:
						self.current_page += 1
						page_retries = 0
						continue
					else:
						break

			cached_audio = self.audio_cache.get(cur_p, [])
			total_audio_bytes = sum(len(c) for c in cached_audio) if cached_audio else 0
			audio_duration = total_audio_bytes / 2 / 24000.0
			text_to_read = (self._current_page_text.strip() or self.page_cache.get(cur_p, "").strip())
			word_count = len(text_to_read.split())
			is_truncated = (
				not cached_audio
				or (word_count >= 15 and audio_duration < 2.5)
				or (word_count >= 30 and audio_duration < 4.0)
			)
			if text_to_read and is_truncated and page_retries < 3:
				page_retries += 1
				log.warning(
					f"Audio missing or truncated ({audio_duration:.1f}s for {word_count} words) "
					f"on page {cur_p + 1}, retrying (attempt {page_retries}/3)..."
				)
				self.audio_cache[cur_p] = []
				self._current_page_text = ""
				self._reconnect_session()
				continue

			page_retries = 0
			self._record_history()

			if self.current_page < self.end_page:
				lead_time = 1.8
				while self.session and self.session.is_speaking():
					rem = getattr(self.session, "_speaking_until", 0.0) - time.time()
					if rem <= lead_time:
						break
					if self._is_stopped or self._closing or getattr(self, "_page_cancelled", False) is True:
						break
					while self._is_paused and not self._is_stopped and not self._closing:
						time.sleep(0.05)
					time.sleep(0.05)

				if self._is_stopped or self._closing:
					break
				if getattr(self, "_page_cancelled", False) is True:
					if self.session:
						self._reconnect_session()
					continue

				self.current_page += 1
			else:
				while self.session and (self.session.is_speaking() or self.session._audio_playing()):
					if self._is_stopped or self._closing or getattr(self, "_page_cancelled", False) is True:
						break
					while self._is_paused and not self._is_stopped and not self._closing:
						time.sleep(0.05)
					time.sleep(0.05)

				if self._is_stopped or self._closing:
					break
				if getattr(self, "_page_cancelled", False) is True:
					if self.session:
						self._reconnect_session()
					continue

				wx.CallAfter(self._on_document_completed)
				break

	def _on_start_page_ui(self, page_idx):
		if self._closing:
			return
		# Translators: Status message shown when reading a document page in Live Document Reader. {cur} is current page, {total} is total pages.
		msg = _("Reading page {cur} of {total}...").format(cur=page_idx + 1, total=self.total_pages)
		self._set_status_label(msg)
		self.lbl_page.SetLabel(_("Page {page} of {total}").format(page=page_idx + 1, total=self.total_pages))
		sel_idx = page_idx - self.start_page
		if hasattr(self, "cmb_pages") and self.cmb_pages:
			try:
				count = self.cmb_pages.GetCount()
				if not isinstance(count, int) or (0 <= sel_idx < count):
					has_focus = False
					try:
						has_focus = self.cmb_pages.HasFocus()
					except Exception:
						pass
					if not has_focus and self.cmb_pages.GetSelection() != sel_idx:
						self.cmb_pages.SetSelection(sel_idx)
			except Exception:
				pass
		self._update_nav_buttons()
		cached_text = self.page_cache.get(page_idx, "")
		display_text = clean_markdown(cached_text) if nvda_config.conf["VisionAssistant"]["clean_markdown_chat"] else cached_text
		self.txt_content.SetValue(display_text)

	def _on_live_text(self, line):
		pass

	def _on_live_status(self, msg):
		if msg.startswith("ERROR:"):
			err = msg[6:].strip()
			# Translators: Error status message
			wx.CallAfter(self._set_status_label, _("Error: {msg}").format(msg=err))
			self._page_error = True
			self._turn_completed.set()
		elif msg.startswith("STATUS:"):
			status_text = msg[7:].strip()
			wx.CallAfter(self._set_status_label, status_text)

	def _on_live_closed(self):
		if not self._is_stopped and not self._closing:
			log.info("Live session closed unexpectedly, will attempt reconnect and retry current page.")
			self._connection_dropped = True
			self._turn_completed.set()

	def _on_live_stream(self, chunk):
		if not chunk or getattr(self, "_page_cancelled", False) is True:
			return
		if not self._current_page_text.strip():
			ai_prefix = _("AI: ")
			if chunk.strip() in (ai_prefix.strip(), "AI:", "AI"):
				return
			pattern = r'^(?:AI:\s*|' + re.escape(ai_prefix) + r'\s*)'
			chunk = re.sub(pattern, '', chunk, flags=re.IGNORECASE)
			if not self._current_page_text:
				chunk = chunk.lstrip()
			if not chunk:
				return
		self._current_page_text += chunk
		self.page_cache[self.current_page] = self._current_page_text
		wx.CallAfter(self._append_stream_text, chunk)

	def _append_stream_text(self, chunk):
		if not self.txt_content:
			return
		curr_pos = self.txt_content.GetInsertionPoint()
		last_pos = self.txt_content.GetLastPosition()
		if isinstance(curr_pos, (int, float)) and isinstance(last_pos, (int, float)) and curr_pos < last_pos:
			self.txt_content.AppendText(chunk)
			self.txt_content.SetInsertionPoint(curr_pos)
		else:
			self.txt_content.AppendText(chunk)

	def _set_cleaned_content(self, text):
		if not self.txt_content:
			return
		curr_pos = self.txt_content.GetInsertionPoint()
		self.txt_content.SetValue(text)
		pos = min(curr_pos, len(text))
		self.txt_content.SetInsertionPoint(pos)
		self.txt_content.ShowPosition(pos)

	def _on_turn_complete(self):
		if nvda_config.conf["VisionAssistant"]["clean_markdown_chat"] and self._current_page_text:
			cleaned = clean_markdown(self._current_page_text)
			wx.CallAfter(self._set_cleaned_content, cleaned)
		self._turn_completed.set()

	def _on_document_completed(self):
		self._live_state = self.STATE_IDLE
		# Translators: Button in Live Document Reader to start reading.
		self.btn_play.SetLabel(_("Play (Alt+P)"))
		self.btn_stop.Disable()
		# Translators: Spoken announcement when live reading of the document is finished.
		status_msg = _("Reading complete.")
		self._set_status_label(status_msg)
		ui.message(status_msg)

	def on_play_toggle(self, event=None):
		if self._live_state == self.STATE_PLAYING:
			self._pause_reading()
		elif self._live_state == self.STATE_PAUSED:
			self._resume_reading()
		else:
			self._restart_reading()

	def _pause_reading(self):
		if self._live_state != self.STATE_PLAYING:
			return
		self._live_state = self.STATE_PAUSED
		self._is_paused = True
		if self.session:
			self.session.pause(True)
		# Translators: Button in Live Document Reader to resume reading.
		self.btn_play.SetLabel(_("Resume (Alt+P)"))
		# Translators: Status label when reading is paused.
		self._set_status_label(_("Paused"))
		# Translators: Spoken announcement when live reading is paused.
		ui.message(_("Paused."))

	def _resume_reading(self):
		if self._live_state != self.STATE_PAUSED:
			return
		self._live_state = self.STATE_PLAYING
		self._is_paused = False
		if self.session:
			self.session.pause(False)
		# Translators: Button in Live Document Reader to pause reading.
		self.btn_play.SetLabel(_("Pause (Alt+P)"))
		msg = _("Reading page {cur} of {total}...").format(cur=self.current_page + 1, total=self.total_pages)
		self._set_status_label(msg)
		# Translators: Spoken announcement when live reading is resumed.
		ui.message(_("Resumed."))

	def _restart_reading(self):
		self._live_state = self.STATE_PLAYING
		self._is_stopped = False
		self._is_paused = False
		# Translators: Button in Live Document Reader to pause reading.
		self.btn_play.SetLabel(_("Pause (Alt+P)"))
		self.btn_stop.Enable()
		if not self.session or not getattr(self.session, "_running", False):
			self._init_session()
			threading.Thread(target=self._start_session_worker, daemon=True).start()
		self._reading_thread = threading.Thread(target=self._document_read_loop, daemon=True)
		self._reading_thread.start()

	def on_stop(self, event=None):
		if self._live_state == self.STATE_IDLE:
			return
		self._live_state = self.STATE_IDLE
		self._is_stopped = True
		self._is_paused = False
		self._page_cancelled = True
		self._turn_completed.set()
		if self.session:
			try:
				self.session.on_closed = None
				self.session.stop()
			except Exception as e:
				log.debug(f"LiveSession stop failed: {e}")
			self.session = None
		# Translators: Button in Live Document Reader to start reading.
		self.btn_play.SetLabel(_("Play (Alt+P)"))
		self.btn_stop.Disable()
		# Translators: Status label when reading is stopped.
		self._set_status_label(_("Stopped"))
		# Translators: Spoken announcement when live reading is stopped.
		ui.message(_("Stopped."))

	def load_page(self, page_idx, announce=True, at_end=False):
		page_idx = max(self.start_page, min(self.end_page, page_idx))
		if page_idx == self.current_page and not self._is_stopped:
			return
		self.current_page = page_idx
		self.lbl_page.SetLabel(_("Page {page} of {total}").format(page=page_idx + 1, total=self.total_pages))
		sel_idx = page_idx - self.start_page
		if hasattr(self, "cmb_pages") and self.cmb_pages:
			try:
				count = self.cmb_pages.GetCount()
				if not isinstance(count, int) or (0 <= sel_idx < count):
					if self.cmb_pages.GetSelection() != sel_idx:
						self.cmb_pages.SetSelection(sel_idx)
			except Exception:
				pass
		self._update_nav_buttons()
		cached_text = self.page_cache.get(page_idx, "")
		display_text = clean_markdown(cached_text) if nvda_config.conf["VisionAssistant"]["clean_markdown_chat"] else cached_text
		self.txt_content.SetValue(display_text)
		self._current_page_text = cached_text
		position = len(display_text) if at_end else 0
		self.txt_content.SetInsertionPoint(position)
		self.txt_content.ShowPosition(position)
		self.txt_content.SetFocus()
		if announce:
			ui.message(_("Page {page} of {total}").format(page=page_idx + 1, total=self.total_pages))
		self._record_history()

		if self._live_state in (self.STATE_PLAYING, self.STATE_PAUSED):
			if self.session:
				self.session.flush_playback()
			self._page_cancelled = True
			self._turn_completed.set()

	def on_prev(self, event=None, at_end=False):
		if self.current_page > self.start_page:
			self.load_page(self.current_page - 1, announce=True, at_end=at_end)

	def on_next(self, event=None, at_end=False):
		if self.current_page < self.end_page:
			self.load_page(self.current_page + 1, announce=True, at_end=at_end)

	def on_page_select(self, event=None):
		sel = self.cmb_pages.GetSelection()
		if sel != wx.NOT_FOUND:
			target_page = self.start_page + sel
			if target_page != self.current_page:
				self.load_page(target_page, announce=True)
			else:
				self.txt_content.SetFocus()

	def on_content_key_down(self, event):
		key_code = event.GetKeyCode()
		if key_code not in (wx.WXK_DOWN, wx.WXK_UP):
			event.Skip()
			return
		if self._live_state == self.STATE_PLAYING and not self._turn_completed.is_set():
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
				self.on_next(at_end=False)
				return
		else:
			lines = text.split("\n")
			first_line = next((i for i, item in enumerate(lines) if item.strip()), 0)
			if line <= first_line and self.current_page > self.start_page:
				if text[:pos].strip():
					self.txt_content.SetInsertionPoint(0)
					return
				self.on_prev(at_end=True)
				return
		event.Skip()

	def on_save(self, event=None):
		unprocessed = [p for p in range(self.start_page, self.end_page + 1) if not self.page_cache.get(p)]
		if unprocessed:
			msg = _(
				# Translators: Confirmation message when user attempts to save or export a document that has missing or failed pages. {missing} is the number of unprocessed/failed pages, {total} is the total selected pages.
				"There are {missing} pages out of {total} that are not processed or failed.\nDo you want to continue anyway?"
			).format(
				missing=len(unprocessed),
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
			is_html = path.lower().endswith((".html", ".htm"))
			self._disable_save_buttons()
			threading.Thread(target=self._save_thread, args=(path, is_html), daemon=True).start()

	def on_save_audio(self, event=None):
		unprocessed = [p for p in range(self.start_page, self.end_page + 1) if not self.audio_cache.get(p)]
		if unprocessed:
			msg = _(
				# Translators: Confirmation message when user attempts to save or export a document that has missing or failed pages. {missing} is the number of unprocessed/failed pages, {total} is the total selected pages.
				"There are {missing} pages out of {total} that are not processed or failed.\nDo you want to continue anyway?"
			).format(
				missing=len(unprocessed),
				total=self.range_count,
			)
			# Translators: Title of the confirmation dialog when saving an incomplete document.
			title = _("Incomplete Document")
			if wx.MessageBox(msg, title, wx.YES_NO | wx.ICON_WARNING, self) != wx.YES:
				return

		all_audio = []
		for p in range(self.start_page, self.end_page + 1):
			chunks = self.audio_cache.get(p, [])
			if chunks:
				all_audio.append(b"".join(chunks))
		if not all_audio:
			# Translators: Error message when Gemini Live audio buffer is empty.
			show_error_dialog(_("No audio recorded to save."))
			return
		audio_data = b"".join(all_audio)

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
			self._disable_save_buttons()
			threading.Thread(target=self._save_audio_thread, args=(path, audio_data), daemon=True).start()

	def _disable_save_buttons(self):
		if hasattr(self, "btn_save") and self.btn_save:
			self.btn_save.Disable()
		if hasattr(self, "btn_save_audio") and self.btn_save_audio:
			self.btn_save_audio.Disable()

	def _enable_save_buttons(self):
		if hasattr(self, "btn_save") and self.btn_save:
			self.btn_save.Enable()
		if hasattr(self, "btn_save_audio") and self.btn_save_audio:
			self.btn_save_audio.Enable()

	def _save_thread(self, path, is_html):
		try:
			include_page_nums = nvda_config.conf["VisionAssistant"].get("document_export_page_numbers", True)
			full_content = []
			for i in range(self.start_page, self.end_page + 1):
				if getattr(self, "_is_stopped", False) and getattr(self, "_closing", False):
					return
				txt = self.page_cache.get(i, "")
				if is_html:
					h = markdown_to_html(txt)
					if "<body>" in h:
						h = h.split("<body>")[1].split("</body>")[0]
					sep = "" if i == self.start_page else '<br clear="all" style="page-break-before:always" />'
					div_dir = 'dir="rtl" style="direction: rtl; text-align: right;"' if is_rtl_text(txt) else 'dir="auto"'
					if include_page_nums:
						# Translators: Page header label in saved document.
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
			wx.CallAfter(wx.MessageBox, file_saved_msg, _("Success"), wx.OK | wx.ICON_INFORMATION)
		except Exception as e:
			log.error(f"Live document save failed: {e}", exc_info=True)
			# Translators: Error message when saving a document fails. {error} is the error details.
			wx.CallAfter(wx.MessageBox, _("Save Error: {error}").format(error=e), _("Error"), wx.ICON_ERROR)
		finally:
			wx.CallAfter(self._enable_save_buttons)

	def _save_audio_thread(self, path, audio_data):
		try:
			if path.lower().endswith(".mp3"):
				lame_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), "lib", "lame.exe")
				if not os.path.exists(lame_path):
					wx.CallAfter(
						# Translators: Error message when the MP3 encoder (LAME) is missing.
						wx.MessageBox, _("lame.exe not found in lib folder."), _("Error"), wx.ICON_ERROR
					)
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
			ui.message(res_msg)
			wx.CallAfter(self._set_status_label, res_msg)
			wx.CallAfter(
				wx.MessageBox,
				# Translators: Success message shown when narration generation is successfully completed with silence detection.
				_("Audio file generated and saved successfully."),
				_("Success"),
				wx.OK | wx.ICON_INFORMATION,
			)
		except Exception as e:
			log.error(f"Live document audio save failed: {e}", exc_info=True)
			# Translators: Error message when saving a document fails. {error} is the error details.
			wx.CallAfter(wx.MessageBox, _("Save Error: {error}").format(error=e), _("Error"), wx.ICON_ERROR)
		finally:
			wx.CallAfter(self._enable_save_buttons)

	def _record_history(self):
		pass

	def on_close(self, event=None):
		self._closing = True
		self._is_stopped = True
		self._page_cancelled = True
		self._turn_completed.set()
		if self.session:
			try:
				self.session.stop()
			except Exception:
				pass
			self.session = None
		LiveDocumentReaderDialog.instance = None
		self.Destroy()
