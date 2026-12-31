# -*- coding: utf-8 -*-
import base64
import io
import logging
import threading
import time

import wx
import addonHandler
import config as nvda_config
import gui
import tones

from .. import vision_config
from ..ai.core import AIHandler, ai_error_message, is_ai_error
from ..ai.live_session import LiveSession
from ..dialogs.live_assistant import LiveAssistantDialog
from ..prompt_utils import get_prompt_text
from ..utils.media_capture import resolve_live_model
from ..utils.system import show_error_dialog, check_screen_curtain_active
from .ambient import _get_reporting_instruction
from .live_operator import LIVE_OPERATOR_TOOLS, LIVE_OPERATOR_WELCOME_PROMPT
from .screen_capture import enumerate_webcams, find_ffmpeg_silent, is_camera_privacy_blocked

log = logging.getLogger(__name__)

addonHandler.initTranslation()


class LiveAssistantMixin:
	LIVE_RESUME_MAX_ATTEMPTS = 5
	LIVE_FRAME_KEEPALIVE = 15.0

	def _end_live_session(self):
		self._stop_live_operator()
		self._webcam_observer = False
		self._webcam_initial_reported = False
		self._live_user_stop = True
		self._live_resume_handle = ""
		self._live_resume_attempts = 0
		if self.live_session:
			try:
				self.live_session.stop()
			except Exception as e:
				log.debug(f"Live session stop failed: {e}")
			self.live_session = None

	def _live_append(self, line):
		self._live_history += line + "\n"
		if getattr(self, "live_dlg", None):
			try:
				self.live_dlg.append_line(line)
			except Exception as e:
				log.debug(f"Live dialog append_line failed: {e}")

	def _live_on_closed(self):
		session = self.live_session
		resume_handle = getattr(session, "resumption_handle", "") if session else ""
		resuming = bool(
			resume_handle
			and getattr(session, "resumable", False)
			and not getattr(self, "_live_user_stop", False)
			and getattr(self, "_live_resume_attempts", 0) < self.LIVE_RESUME_MAX_ATTEMPTS
		)
		if getattr(self, "_live_history", ""):
			self._last_live_history = self._live_history
		self.live_session = None
		if getattr(self, "_live_video_timer", None):
			try:
				self._live_video_timer.Stop()
				gui.mainFrame.Unbind(
					wx.EVT_TIMER, handler=self._on_live_video_tick, source=self._live_video_timer
				)
			except Exception as e:
				log.debug(f"Live video timer cleanup failed: {e}")
			self._live_video_timer = None
		if getattr(self, "live_dlg", None) and LiveAssistantDialog.instance:
			try:
				self.live_dlg.set_active(False)
				if not resuming:
					# Translators: Line appended to the conversation when the live session has ended.
					self._live_history += _("--- Session ended ---") + "\n"
					self.live_dlg.append_line(_("--- Session ended ---"))
			except Exception as e:
				log.debug(f"Live dialog session-ended append failed: {e}")
		else:
			self.live_dlg = None
		self._webcam_wanted = False
		self._webcam_gen = getattr(self, "_webcam_gen", 0) + 1
		self._stop_webcam_source()
		if getattr(self, "live_dlg", None) and LiveAssistantDialog.instance:
			try:
				self.live_dlg.set_webcam_active(False)
			except Exception as e:
				log.debug(f"Live webcam state reset failed: {e}")
		if resuming:
			self._live_resume_handle = resume_handle
			self._live_resume_attempts = getattr(self, "_live_resume_attempts", 0) + 1
			log.info(
				"Live: session ended by the server; resuming with the previous handle "
				f"(attempt {self._live_resume_attempts})."
			)
			tones.beep(660, 120)
			wx.CallLater(1200, self._start_live_session, True)
			return
		self._live_resume_handle = ""
		self._live_resume_attempts = 0
		self._webcam_observer = False
		self._webcam_initial_reported = False
		tones.beep(440, 120)
		# Translators: Message announced by NVDA when the live voice conversation ends.
		self.report_status(_("Live conversation ended."))

	def _live_status(self, msg):
		if is_ai_error(msg):
			show_error_dialog(ai_error_message(msg))
			self._end_live_session()
		elif msg.startswith("STATUS:"):
			self.report_status(msg[7:])

	def _live_stream(self, chunk):
		self._live_history += chunk
		if getattr(self, "live_dlg", None):
			try:
				self.live_dlg.append_raw(chunk)
			except Exception as e:
				log.debug(f"Live dialog append_raw failed: {e}")

	def _on_live_video_tick(self, event):
		self._send_live_frame()

	def _send_live_frame(self, force=False):
		if force:
			self._next_webcam_report_at = max(getattr(self, "_next_webcam_report_at", 0), time.time() + 7.0)
		session = self.live_session
		if not session:
			return
		if getattr(self, "_live_frame_in_flight", False):
			return
		self._live_frame_in_flight = True
		threading.Thread(target=self._live_frame_worker, args=(session, force), daemon=True).start()

	def _live_keepalive_due(self):
		return time.time() - getattr(self, "_live_frame_sent_at", 0) >= self.LIVE_FRAME_KEEPALIVE

	def _log_frame_sent(self, source, size):
		self._live_frame_sent_at = time.time()
		self._live_frame_skip_reason = None
		now = time.time()
		if now - getattr(self, "_live_frame_log_at", 0) >= self.LIVE_FRAME_LOG_INTERVAL:
			self._live_frame_log_at = now
			log.debug("Live frame sent: source=%s size=%s", source, size)

	def _log_frame_skip(self, reason):
		if getattr(self, "_live_frame_skip_reason", None) == reason:
			return
		self._live_frame_skip_reason = reason
		log.debug("Live frame not sent: %s", reason)

	def _live_frame_worker(self, session, force=False):
		try:
			if not getattr(self, "_webcam_observer", False):
				if not force and session.user_speaking() and not self._live_keepalive_due():
					self._log_frame_skip("push to talk is idle")
					return
			jpeg_b64 = None
			size = "-"
			source = "screen"
			if getattr(self, "_webcam_wanted", False):
				source = "webcam"
				src = getattr(self, "_webcam_source", None)
				if src:
					jpeg_b64 = src.get_frame()
				if not jpeg_b64:
					is_phone = getattr(src, "is_phone", False) or getattr(self, "_webcam_device", "") == vision_config.PHONE_CAMERA_DEVICE_ID
					if not getattr(self, "_webcam_no_frame_logged", False):
						self._webcam_no_frame_logged = True
						if is_phone:
							log.debug("Live phone camera is waiting for phone browser connection.")
						else:
							log.warning(
								f"Live webcam is enabled but no camera frame is available; no frame will be sent (source: {'running' if src else 'not started'}). Check camera availability and the ffmpeg dshow device."
							)
					self._log_frame_skip("phone camera waiting for connection" if is_phone else "webcam produced no frame")
					return
				self._webcam_no_frame_logged = False
			else:
				self._webcam_no_frame_logged = False
				jpeg_b64, width, height, _mime = self._capture_fullscreen(quality=85, max_width=1600)
				size = "{0}x{1}".format(width, height)
			if jpeg_b64:
				session.send_video_frame(jpeg_b64)
				self._log_frame_sent(source, size)
				if getattr(self, "_webcam_observer", False) and getattr(self, "_webcam_wanted", False):
					self._check_webcam_observer_report(session, jpeg_b64=jpeg_b64)
			else:
				self._log_frame_skip("screen capture returned no image")
		except Exception as e:
			log.warning(f"Live video frame capture failed: {e}")
		finally:
			self._live_frame_in_flight = False

	def _send_live_frame_when_ready(self, attempt=0):
		session = self.live_session
		if not session:
			return
		if getattr(session, "ready", False):
			self._send_live_frame(force=True)
			return
		if attempt < 12:
			wx.CallLater(400, self._send_live_frame_when_ready, attempt + 1)

	def _show_live_window(self, force_show=False, is_recall=False):
		self._last_result_data = (self._show_live_window, ())
		if getattr(self, "live_dlg", None) and LiveAssistantDialog.instance is self.live_dlg:
			self.live_dlg.update_ptt_ui()
			self.live_dlg.set_active(bool(self.live_session))
		else:
			if is_recall:
				self._live_history = getattr(self, "_last_live_history", "") or ""
			self.live_dlg = LiveAssistantDialog(
				gui.mainFrame,
				self._start_live_session,
				self._end_live_session,
				initial_history=self._live_history,
				webcam_callback=self._set_live_source,
				webcam_device_callback=self._set_live_device,
			)
			self.live_dlg.set_active(bool(self.live_session))
			self.live_dlg.Show()
		self.live_dlg.Raise()
		self.live_dlg.history.SetFocus()
		threading.Thread(target=self._check_webcam_availability, args=(self.live_dlg,), daemon=True).start()

	def _extract_frame_signature(self, jpeg_b64):
		if not jpeg_b64:
			return None
		try:
			raw = base64.b64decode(jpeg_b64)
			stream = io.BytesIO(raw)
			img = wx.Image(stream)
			if not img.IsOk():
				return None
			scaled = img.Rescale(16, 16)
			return scaled.GetData()
		except Exception as e:
			log.debug(f"Frame signature extraction failed: {e}")
			return None

	def _frame_diff_ratio(self, sig1, sig2):
		if not sig1 or not sig2 or len(sig1) != len(sig2):
			return 1.0
		total = len(sig1) // 3
		if total <= 0:
			return 0.0
		diff_count = 0
		for i in range(0, len(sig1), 3):
			dr = abs(sig1[i] - sig2[i])
			dg = abs(sig1[i + 1] - sig2[i + 1])
			db = abs(sig1[i + 2] - sig2[i + 2])
			if (dr + dg + db) > 36:
				diff_count += 1
		return diff_count / float(total)

	def _check_webcam_observer_report(self, session, jpeg_b64=None):
		if not session or not getattr(session, "ready", False) or getattr(session, "_stopped", False):
			return
		try:
			interval_sec = float(
				nvda_config.conf["VisionAssistant"].get(
					"live_frame_interval",
					nvda_config.conf["VisionAssistant"].get("ambient_frame_interval", 3),
				)
			)
		except Exception:
			interval_sec = 3.0
		interval_sec = max(1.0, min(10.0, interval_sec))

		if getattr(session, "is_user_actively_speaking", lambda: False)():
			self._next_webcam_report_at = max(getattr(self, "_next_webcam_report_at", 0), time.time() + interval_sec)
			return
		if session.model_busy() or session.is_speaking():
			return
		now = time.time()
		speaking_until = getattr(session, "_speaking_until", 0)
		if now < speaking_until + 1.5:
			return

		if not getattr(self, "_webcam_initial_reported", False):
			self._webcam_initial_reported = True
			self._next_webcam_report_at = now + interval_sec
			if jpeg_b64:
				self._prev_webcam_sig = self._extract_frame_signature(jpeg_b64)
			task_desc = getattr(self, "_webcam_observer_context", "") or "Observe camera"
			turn_text = (
				f"Camera observation started for task: {task_desc}.\n"
				"Inspect the current camera frame. Report any information directly relevant to this task now clearly and concisely. "
				"If nothing related to this task is visible, produce zero speech."
			)
			try:
				session.send_client_text(turn_text)
				log.debug("Webcam observer initial report requested")
			except Exception as e:
				log.debug(f"Webcam observer initial report request failed: {e}")
			return

		if now < getattr(self, "_next_webcam_report_at", 0):
			return

		if jpeg_b64:
			cur_sig = self._extract_frame_signature(jpeg_b64)
			prev_sig = getattr(self, "_prev_webcam_sig", None)
			if cur_sig is not None and prev_sig is not None:
				diff = self._frame_diff_ratio(prev_sig, cur_sig)
				if diff < 0.04:
					return
			if cur_sig is not None:
				self._prev_webcam_sig = cur_sig

		self._next_webcam_report_at = now + interval_sec
		task_desc = getattr(self, "_webcam_observer_context", "") or "Observe camera"
		turn_text = (
			f"Camera observation check for task: {task_desc}.\n"
			"Inspect the current camera frame. If you see relevant information answering this task (e.g. text, dates, medicine details, or object), report it now clearly and concisely. "
			"If nothing related to this task is visible, produce zero speech."
		)
		try:
			session.send_client_text(turn_text)
			log.debug("Webcam observer proactive report requested")
		except Exception as e:
			log.debug(f"Webcam observer proactive report request failed: {e}")

	def _start_live_session(
		self,
		resume=False,
		webcam=False,
		push_to_talk=None,
		context="",
		operator=False,
		style=None,
		webcam_observer=False,
	):
		if self.live_session or not AIHandler.is_gemini():
			return
		if (not webcam or operator) and check_screen_curtain_active():
			return
		if not resume:
			self._live_user_stop = False
			self._live_resume_handle = ""
			self._live_resume_attempts = 0
			self._set_live_operator_session(bool(operator))
			self._webcam_observer = bool(webcam_observer or getattr(self, "_webcam_observer", False))
			self._webcam_observer_style = style or getattr(self, "_webcam_observer_style", "brief")
			self._webcam_initial_reported = False
			self._next_webcam_report_at = time.time() + 2.0
		dlg = getattr(self, "live_dlg", None)
		restarting = False
		if dlg and LiveAssistantDialog.instance is dlg:
			restarting = bool(getattr(dlg, "_restarting", False))
			dlg._restarting = False
		if not restarting and not resume:
			self._live_history = ""
			if dlg and LiveAssistantDialog.instance is dlg:
				try:
					dlg.clear_history()
				except Exception as e:
					log.debug(f"Live dialog history clear failed: {e}")
		tones.beep(660, 120)
		direct = nvda_config.conf["VisionAssistant"]["live_direct_output"]
		live_kwargs = {"resume_handle": getattr(self, "_live_resume_handle", "")}
		if push_to_talk is not None:
			live_kwargs["push_to_talk"] = push_to_talk
		if getattr(self, "_webcam_observer", False):
			reporting_instruction = _get_reporting_instruction(getattr(self, "_webcam_observer_style", "brief"))
			live_kwargs["reporting_style"] = reporting_instruction
			live_kwargs["welcome_prompt"] = _(
				# Translators: Welcome prompt spoken by the observer when starting webcam observation.
				"Say only this, in one short sentence: that camera observation has started. Do not add anything else. Speak strictly in {lang}."
			)
			base_context = context or "The user is pointing the camera at their physical surroundings."
			self._webcam_observer_context = base_context
			self._prev_webcam_sig = None
			live_kwargs["context"] = (
				"You are a focused ambient vision assistant for a blind user observing physical surroundings through a camera.\n"
				f"ASSIGNED TASK: {base_context}\n"
				f"REPORTING STYLE: {reporting_instruction}\n"
				"MANDATORY OPERATIONAL INVARIANTS:\n"
				"1. STRICT TASK BOUNDARY: Focus EXCLUSIVELY and ONLY on the assigned task above. Never describe unrelated background objects, the room, furniture, floor, or the user's body, legs, hands, or clothing unless explicitly required by the task. Ignore everything else.\n"
				"2. ZERO SPEECH ON ABSENCE OR NO CHANGE: If the target item or text is not clearly visible in the frame, or if nothing new or relevant has appeared or changed since your last report, remain COMPLETELY SILENT. Do not speak. Never say 'no changes detected', never say 'remaining silent', and never announce that an item or change is missing.\n"
				"3. USER QUESTIONS: If the user speaks to you, answer their specific question directly, concisely, and helpfully based on the current camera view."
			)
		elif context:
			live_kwargs["context"] = context
		elif webcam:
			live_kwargs["context"] = "The video frames are being streamed from the user's camera/webcam, showing their physical environment instead of the computer screen."
		operator_enabled = self._live_operator_on()
		if operator_enabled:
			live_kwargs["welcome_prompt"] = LIVE_OPERATOR_WELCOME_PROMPT
			webcam = False
		if getattr(self, "_webcam_observer", False) or operator_enabled:
			live_kwargs["model"] = resolve_live_model(allow_duplex=False)
		tool_instruction = get_prompt_text("live_operator_system") if operator_enabled else ""
		self.live_session = LiveSession(
			on_text=lambda line: wx.CallAfter(self._live_append, line),
			on_status=lambda msg: wx.CallAfter(self._live_status, msg),
			on_closed=lambda: wx.CallAfter(self._live_on_closed),
			on_stream=lambda chunk: wx.CallAfter(self._live_stream, chunk),
			on_user_speech=lambda: wx.CallAfter(self._send_live_frame, True),
			tools=LIVE_OPERATOR_TOOLS if operator_enabled else None,
			tool_instruction=tool_instruction,
			on_tool_call=lambda session, call: wx.CallAfter(self._live_operator_call, session, call),
			on_tool_cancel=self._live_operator_cancel,
			**live_kwargs,
		)
		if webcam or not direct:
			self._show_live_window()
		if webcam:
			self._set_live_source(True)
			dlg = getattr(self, "live_dlg", None)
			if dlg and LiveAssistantDialog.instance is dlg:
				try:
					dlg.set_webcam_active(True)
				except Exception as e:
					log.debug(f"Webcam UI state update failed: {e}")
		self._live_video_timer = wx.Timer(gui.mainFrame)
		gui.mainFrame.Bind(wx.EVT_TIMER, self._on_live_video_tick, self._live_video_timer)
		try:
			sec = int(
				nvda_config.conf["VisionAssistant"].get(
					"live_frame_interval",
					nvda_config.conf["VisionAssistant"].get("ambient_frame_interval", 3),
				)
			)
		except Exception:
			sec = 3
		interval_ms = max(1, min(10, sec)) * 1000
		self._live_video_timer.Start(interval_ms)
		self._live_frame_sent_at = 0
		self._live_frame_log_at = 0
		self._live_frame_skip_reason = None
		wx.CallLater(400, self._send_live_frame_when_ready)
		threading.Thread(target=self._start_live_worker, daemon=True).start()

	def _start_live_worker(self):
		session = self.live_session
		if session and not session.start():
			wx.CallAfter(self._live_on_closed)

	def _check_webcam_availability(self, dlg):
		try:
			privacy_blocked = is_camera_privacy_blocked()
		except Exception as e:
			log.debug(f"Webcam privacy check failed: {e}")
			privacy_blocked = False
		try:
			ffmpeg_path = find_ffmpeg_silent()
			devices = enumerate_webcams(ffmpeg_path) if ffmpeg_path else []
		except Exception as e:
			log.debug(f"Webcam availability check failed: {e}")
			devices = []
			ffmpeg_path = None
		self._webcam_devices = devices
		self._webcam_ffmpeg_path = ffmpeg_path
		phone_cam_enabled = nvda_config.conf["VisionAssistant"].get("phone_camera_enabled", True)
		saved = nvda_config.conf["VisionAssistant"].get("live_webcam_device", "")
		if phone_cam_enabled and (saved in (vision_config.PHONE_CAMERA_DEVICE_ID, vision_config.PHONE_CAMERA_DEVICE_LABEL) or not devices):
			saved = vision_config.PHONE_CAMERA_DEVICE_ID
		elif devices and saved not in devices:
			saved = devices[0]
			try:
				nvda_config.conf["VisionAssistant"]["live_webcam_device"] = saved
			except Exception as e:
				log.debug(f"Webcam default device save failed: {e}")
		self._webcam_device = saved
		wx.CallAfter(self._apply_webcam_availability, dlg, devices, ffmpeg_path, privacy_blocked)

	def _set_live_source(self, enabled):
		if enabled and self._live_operator_on():
			# Translators: The webcam cannot be used while Live operator control is switched on.
			self.report_status(_("The webcam is not available while operator control is on."))
			dlg = getattr(self, "live_dlg", None)
			if dlg and LiveAssistantDialog.instance is dlg:
				try:
					dlg.set_webcam_active(False)
				except Exception as e:
					log.debug(f"Webcam checkbox reset failed: {e}")
			return
		self._webcam_wanted = bool(enabled)
		if enabled:
			self._start_webcam_worker()
		else:
			self._webcam_gen = getattr(self, "_webcam_gen", 0) + 1
			self._stop_webcam_source()

	def _set_live_device(self, device):
		if not device:
			return
		self._webcam_device = device
		try:
			nvda_config.conf["VisionAssistant"]["live_webcam_device"] = device
		except Exception as e:
			log.debug(f"Webcam device preference save failed: {e}")
		if self._webcam_wanted:
			self._start_webcam_worker()
