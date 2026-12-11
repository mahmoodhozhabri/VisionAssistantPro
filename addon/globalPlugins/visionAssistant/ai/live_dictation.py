# -*- coding: utf-8 -*-
import base64
import json
import logging
import threading
import urllib.parse

from .. import vision_config
from ..ai.core import AIHandler
from ..ai.providers.gemini import GeminiHandler
from ..utils.media_capture import _MinimalWebSocket, _MicCapture

log = logging.getLogger(__name__)


class LiveDictationSession:
	def __init__(self, on_text=None, on_error=None, language_code=None, model=None):
		self.on_text = on_text
		self.on_error = on_error
		self.language_code = language_code
		self.model = model or vision_config.DEFAULT_LIVE_TRANSCRIBE_MODEL
		self.ws = None
		self.mic = None
		self._running = False
		self._ws_ready = False
		self._pending_audio = []
		self._audio_lock = threading.Lock()
		self._connect_thread = None
		self._recv_thread = None
		self._accumulated_text = []
		self._last_interim_text = ""
		self._lock = threading.Lock()
		self._finished_event = threading.Event()
		self._finish_requested = False

	def start(self):
		api_keys = AIHandler.get_keys("gemini")
		if not api_keys:
			if self.on_error:
				# Translators: Error message shown when no Gemini API keys are configured.
				self.on_error(vision_config._("No API Keys configured."))
			return False

		self._running = True
		try:
			self.mic = _MicCapture(self._on_mic_data, block_ms=100)
			self.mic.start()
		except Exception as e:
			log.error(f"Live dictation mic start failed: {e}")
			self.stop()
			return False

		self._connect_thread = threading.Thread(target=self._connect_worker, daemon=True)
		self._connect_thread.start()
		return True

	def _connect_worker(self):
		api_keys = AIHandler.get_keys("gemini")
		host = vision_config.DEFAULT_API_URLS["gemini"].replace("https://", "")
		port = 443
		is_ssl = True
		try:
			base = AIHandler.get_base_url("gemini")
			p_base = urllib.parse.urlparse(base)
			if p_base.hostname:
				host = p_base.hostname
				port = p_base.port or (443 if p_base.scheme == "https" else 80)
				is_ssl = p_base.scheme != "http"
		except Exception as e:
			log.debug(f"Live dictation URL parse error: {e}")

		num_keys = len(api_keys)
		start_idx = getattr(GeminiHandler, "_working_key_idx", 0)

		ws = None
		for i in range(num_keys):
			if not self._running:
				return
			idx = (start_idx + i) % num_keys
			api_key = api_keys[idx]
			path = f"/ws/google.ai.generativelanguage.v1beta.GenerativeService.BidiGenerateContent?key={api_key}"
			try:
				ws_cand = _MinimalWebSocket(host, path, port=port, is_ssl=is_ssl)
				ws_cand.connect()
				ws = ws_cand
				GeminiHandler._working_key_idx = idx
				break
			except Exception as e:
				log.debug(f"Live dictation connect failed (Key {idx}): {e}")
				continue

		if not ws or not self._running:
			if not self._running:
				if ws:
					try:
						ws.close()
					except Exception:
						pass
				return
			if self.on_error:
				# Translators: Error message shown when connection fails for all keys.
				self.on_error(vision_config._("WebSocket connection failed for all available API keys."))
			self.stop()
			return

		self.ws = ws

		bcp47_list = vision_config.get_transcribe_bcp47(self.language_code)
		model_name = self.model or vision_config.DEFAULT_LIVE_TRANSCRIBE_MODEL
		model_id = f"models/{model_name}" if not model_name.startswith("models/") else model_name

		setup_payload = {
			"setup": {
				"model": model_id,
				"generationConfig": {
					"responseModalities": ["TEXT"],
				},
				"inputAudioTranscription": {
					"languageCodes": bcp47_list,
					"mode": "SMART",
				},
			},
		}

		try:
			self.ws.send_text(json.dumps(setup_payload))
		except Exception as e:
			log.error(f"Live dictation setup send failed: {e}")
			self.stop()
			return

		self._recv_thread = threading.Thread(target=self._recv_loop, daemon=True)
		self._recv_thread.start()

		# Send the buffered audio before marking the socket ready. The mic thread
		# appends under the same lock, so new chunks wait until the buffered ones
		# have gone out and the opening words stay in order.
		with self._audio_lock:
			for chunk in self._pending_audio:
				self._send_audio_chunk(chunk)
			self._pending_audio = []
			self._ws_ready = True

	def _send_audio_chunk(self, pcm_bytes):
		if not self._running or not self.ws or getattr(self.ws, "closed", True):
			return
		try:
			b64 = base64.b64encode(pcm_bytes).decode("ascii")
			msg = {
				"realtimeInput": {
					"mediaChunks": [
						{
							"mimeType": "audio/pcm;rate=16000",
							"data": b64,
						}
					]
				},
			}
			self.ws.send_text(json.dumps(msg))
		except Exception as e:
			log.debug(f"Live dictation audio send error: {e}")

	def _on_mic_data(self, pcm_bytes):
		if not self._running:
			return
		if self._ws_ready:
			self._send_audio_chunk(pcm_bytes)
		else:
			with self._audio_lock:
				if self._ws_ready:
					self._send_audio_chunk(pcm_bytes)
				else:
					self._pending_audio.append(pcm_bytes)

	def is_alive(self):
		return bool(
			self._running
			and self.ws is not None
			and not getattr(self.ws, "closed", True)
			and self._recv_thread is not None
			and self._recv_thread.is_alive()
		)

	def start_turn(self):
		if not self.is_alive():
			return False
		with self._lock:
			self._accumulated_text = []
			self._last_interim_text = ""
		self._finish_requested = False
		self._finished_event.clear()
		try:
			self.mic = _MicCapture(self._on_mic_data, block_ms=100)
			self.mic.start()
			return True
		except Exception as e:
			log.error(f"Live dictation mic start failed in warm turn: {e}")
			return False

	def finish_and_wait(self, timeout=3.5, keep_alive=True):
		self._finish_requested = True
		if self.mic:
			try:
				self.mic.stop()
			except Exception:
				pass
			self.mic = None

		if self._connect_thread and self._connect_thread.is_alive():
			self._connect_thread.join(timeout=2.0)

		if self.ws and not getattr(self.ws, "closed", True):
			try:
				end_msg = {"realtimeInput": {"audioStreamEnd": True}}
				self.ws.send_text(json.dumps(end_msg))
			except Exception as e:
				log.debug(f"Live dictation audioStreamEnd send failed: {e}")

		self._finished_event.wait(timeout=timeout)
		if not keep_alive:
			self.stop()
		with self._lock:
			res = " ".join(part.strip() for part in self._accumulated_text if part.strip()).strip()
			if not res and self._last_interim_text:
				res = self._last_interim_text.strip()
			return res

	def stop(self):
		self._running = False
		self._ws_ready = False
		self._finished_event.set()
		if self.mic:
			try:
				self.mic.stop()
			except Exception:
				pass
			self.mic = None
		if self.ws:
			try:
				self.ws.close()
			except Exception:
				pass
			self.ws = None

	def _recv_loop(self):
		try:
			while self._running and self.ws and not getattr(self.ws, "closed", True):
				try:
					opcode, payload = self.ws.recv()
				except Exception as e:
					log.debug(f"Live dictation WS recv ended: {e}")
					break
				if opcode is None:
					break
				if opcode == 0x9:
					try:
						self.ws._send_frame(0xA, payload or b"")
					except Exception as e:
						log.debug(f"Live dictation ping reply failed: {e}")
					continue
				if opcode not in (0x1, 0x2) or not payload:
					continue
				try:
					text_data = payload.decode("utf-8", "replace")
					data = json.loads(text_data)
				except Exception:
					continue

				sc = data.get("serverContent") or data.get("server_content") or {}
				it = sc.get("inputTranscription") or sc.get("input_transcription")
				if it and isinstance(it, dict) and "text" in it:
					final_txt = it.get("text", "")
					if final_txt:
						with self._lock:
							self._accumulated_text.append(final_txt)
						if self.on_text:
							self.on_text(final_txt, is_final=True)
				else:
					interim_obj = sc.get("interimInputTranscription") or sc.get("interim_input_transcription")
					if interim_obj and isinstance(interim_obj, dict):
						interim = interim_obj.get("text", "")
						if interim:
							with self._lock:
								self._last_interim_text = interim
							if self.on_text:
								self.on_text(interim, is_final=False)

				if sc.get("turnComplete") or sc.get("turn_complete"):
					if getattr(self, "_finish_requested", False):
						self._finished_event.set()
		finally:
			self._ws_ready = False
			self._finished_event.set()
