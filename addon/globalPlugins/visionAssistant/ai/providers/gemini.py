# -*- coding: utf-8 -*-
import os
import random
import json
import logging
import re
import time
import datetime
import threading
import hashlib
import base64
from urllib import request, error, parse

import addonHandler
import config as nvda_config
import core

from ... import plugin_state
from ... import vision_config
from ...utils import error_contract
from ...utils.system import clean_json_fence, split_page_separators
from ...utils.media_capture import get_proxy_opener, ProgressFileReader
from ...prompt_utils import get_prompt_text, apply_prompt_template
from ..core import _apply_gemma_thinking_patch, _extract_text_from_parts

log = logging.getLogger(__name__)

addonHandler.initTranslation()

_SECRET_URL_PARAMS = re.compile(
	r"([?&](?:key|api_key|access_token|token|password)=)[^&\s\"']+",
	re.IGNORECASE,
)


def _redact_key(value):
	return _SECRET_URL_PARAMS.sub(r"\1***", str(value))


def _apply_api_key(url, key, headers=None):
	headers = dict(headers or {})
	if nvda_config.conf["VisionAssistant"]["active_provider"] == "gemini":
		headers["x-goog-api-key"] = key
		return url, headers
	connector = "&" if "?" in url else "?"
	return f"{url}{connector}key={key}", headers


def _parse_retry_delay_seconds(msg):
	if not msg:
		return None
	if isinstance(msg, dict):
		if "retryDelay" in msg:
			rd = msg["retryDelay"]
			if isinstance(rd, (int, float)):
				return float(rd)
			if isinstance(rd, str) and rd.endswith("s"):
				try:
					return float(rd[:-1])
				except ValueError:
					pass
		msg = str(msg)
	s_msg = str(msg)
	m_rd = re.search(r'"retryDelay":\s*"([\d\.]+)s?"', s_msg, re.IGNORECASE)
	if m_rd:
		try:
			return float(m_rd.group(1))
		except ValueError:
			pass
	m = re.search(r"retry in\s+(?:(\d+(?:\.\d+)?)\s*h)?\s*(?:(\d+(?:\.\d+)?)\s*m)?\s*(?:(\d+(?:\.\d+)?)\s*s)?", s_msg, re.IGNORECASE)
	if m and any(m.groups()):
		h = float(m.group(1) or 0)
		m_val = float(m.group(2) or 0)
		s = float(m.group(3) or 0)
		total = h * 3600 + m_val * 60 + s
		if total > 0:
			return total
	m_simple = re.search(r"retry in\s+([\d\.]+)\s*s", s_msg, re.IGNORECASE)
	if m_simple:
		return float(m_simple.group(1))
	return None


def _has_url(data):
	if not data:
		return False
	if isinstance(data, str):
		lower = data.lower()
		if "googleapis.com" in lower:
			return False
		return "http://" in lower or "https://" in lower
	if isinstance(data, list):
		for item in data:
			if _has_url(item):
				return True
	if isinstance(data, dict):
		if "text" in data and isinstance(data["text"], str):
			return _has_url(data["text"])
		for k, v in data.items():
			if k in ("uri", "file_uri", "fileUri", "mime_type", "mimeType"):
				continue
			if _has_url(v):
				return True
	return False


def _mime_to_type(mime):
	if not mime:
		return "text"
	m = mime.lower()
	if m.startswith("image/"):
		return "image"
	if m.startswith("video/"):
		return "video"
	if m.startswith("audio/"):
		return "audio"
	return "document"


class GeminiHandler:
	_working_key_idx = 0
	_file_uri_keys = {}
	_file_durations = {}
	_max_retries = 10
	_video_file_cache = {}
	_video_file_cache_loaded = False
	_last_upload_error = None
	_last_upload_fatal = False

	@staticmethod
	def _load_video_file_cache():
		if GeminiHandler._video_file_cache_loaded:
			return
		GeminiHandler._video_file_cache_loaded = True
		try:
			if os.path.isfile(vision_config.VIDEO_FILE_CACHE_FILE):
				with open(vision_config.VIDEO_FILE_CACHE_FILE, "r", encoding="utf-8") as f:
					GeminiHandler._video_file_cache = json.load(f)
				now = time.time()
				expired = [
					k for k, v in GeminiHandler._video_file_cache.items() if v.get("expires_at", 0) < now
				]
				if expired:
					for k in expired:
						del GeminiHandler._video_file_cache[k]
					GeminiHandler._save_video_file_cache()
		except Exception as e:
			log.error(f"Failed to load video file cache: {e}")
			GeminiHandler._video_file_cache = {}

	@staticmethod
	def _save_video_file_cache():
		try:
			d = os.path.dirname(vision_config.VIDEO_FILE_CACHE_FILE)
			if not os.path.isdir(d):
				os.makedirs(d, exist_ok=True)
			with open(vision_config.VIDEO_FILE_CACHE_FILE, "w", encoding="utf-8") as f:
				json.dump(GeminiHandler._video_file_cache, f)
			return True
		except Exception as e:
			log.error(f"Failed to save video file cache: {e}")
			return False

	@staticmethod
	def _get_cached_video_uri(file_path, key):
		GeminiHandler._load_video_file_cache()
		try:
			k_hash = GeminiHandler._hash_key(key) if key else ""
			cache_key_with_key = f"{os.path.normcase(file_path)}::{k_hash}" if k_hash else None
			legacy_cache_key = os.path.normcase(file_path)

			entry = None
			if cache_key_with_key and cache_key_with_key in GeminiHandler._video_file_cache:
				entry = GeminiHandler._video_file_cache.get(cache_key_with_key)
			elif legacy_cache_key in GeminiHandler._video_file_cache:
				cand = GeminiHandler._video_file_cache.get(legacy_cache_key)
				if cand and (not k_hash or cand.get("key_hash") == k_hash):
					entry = cand

			if not entry:
				log.debug(f"Video cache miss (no entry for: {os.path.basename(file_path)})")
				return None, None
			if entry.get("expires_at", 0) < time.time():
				if cache_key_with_key:
					GeminiHandler._video_file_cache.pop(cache_key_with_key, None)
				GeminiHandler._video_file_cache.pop(legacy_cache_key, None)
				GeminiHandler._save_video_file_cache()
				log.debug(f"Video cache expired for: {os.path.basename(file_path)}")
				return None, None
			if k_hash and entry.get("key_hash") != k_hash:
				log.debug(f"Video cache key mismatch for: {os.path.basename(file_path)}")
				return None, None
			file_size = os.path.getsize(file_path)
			if entry.get("file_size") != file_size:
				log.debug(f"Video cache size changed for: {os.path.basename(file_path)}")
				return None, None
			log.info(f"Video file cache HIT: {os.path.basename(file_path)} — skipping upload")
			return entry.get("file_uri"), entry.get("duration_sec")
		except Exception as e:
			log.error(f"Failed to read video file cache: {e}")
			return None, None

	@staticmethod
	def find_cached_video(file_path, preferred_key=None, keys=None):
		if not file_path or not os.path.isfile(file_path):
			return None, None, None
		GeminiHandler._load_video_file_cache()
		if keys is None:
			keys = GeminiHandler._get_api_keys(task="video")
		if not keys:
			return None, None, None

		if preferred_key and preferred_key in keys:
			uri, dur = GeminiHandler._get_cached_video_uri(file_path, preferred_key)
			if uri:
				return uri, dur, preferred_key

		w_idx = GeminiHandler._working_key_idx % len(keys)
		w_key = keys[w_idx]
		if w_key != preferred_key:
			uri, dur = GeminiHandler._get_cached_video_uri(file_path, w_key)
			if uri:
				return uri, dur, w_key

		for k in keys:
			if k == preferred_key or k == w_key:
				continue
			uri, dur = GeminiHandler._get_cached_video_uri(file_path, k)
			if uri:
				GeminiHandler._working_key_idx = keys.index(k)
				return uri, dur, k

		return None, None, None

	@staticmethod
	def _set_cached_video_uri(file_path, file_uri, duration_sec, key):
		GeminiHandler._load_video_file_cache()
		try:
			k_hash = GeminiHandler._hash_key(key) if key else ""
			cache_key_with_key = f"{os.path.normcase(file_path)}::{k_hash}" if k_hash else os.path.normcase(file_path)
			GeminiHandler._video_file_cache[cache_key_with_key] = {
				"file_uri": file_uri,
				"duration_sec": duration_sec,
				"expires_at": time.time() + 47 * 3600,
				"key_hash": k_hash,
				"file_size": os.path.getsize(file_path),
			}
			if GeminiHandler._save_video_file_cache():
				log.info(f"Video file cached: {os.path.basename(file_path)} (expires in 47h)")
		except Exception as e:
			log.error(f"Failed to cache video file: {e}")

	@staticmethod
	def _clear_cached_video_uri(file_path, key=None):
		GeminiHandler._load_video_file_cache()
		try:
			norm_p = os.path.normcase(file_path)
			keys_to_del = []
			if key:
				k_hash = GeminiHandler._hash_key(key)
				keys_to_del.append(f"{norm_p}::{k_hash}")
			else:
				for k in list(GeminiHandler._video_file_cache.keys()):
					if k == norm_p or k.startswith(f"{norm_p}::"):
						keys_to_del.append(k)
			for k in keys_to_del:
				GeminiHandler._video_file_cache.pop(k, None)
			GeminiHandler._save_video_file_cache()
			log.info(f"Video cache cleared for: {os.path.basename(file_path)}")
		except Exception as e:
			log.error(f"Failed to clear video cache: {e}")

	@staticmethod
	def _hash_key(key):
		return hashlib.sha256(key.encode("utf-8")).hexdigest()[:16]

	@staticmethod
	def _get_current_model_for_ban(task=None):
		p = nvda_config.conf["VisionAssistant"]["active_provider"]
		if p == "custom":
			return nvda_config.conf["VisionAssistant"].get("custom_model_name", "default").strip()

		model = nvda_config.conf["VisionAssistant"].get("model_name", "gemini-flash-latest").strip()
		if not model:
			model = "gemini-flash-latest"

		adv_routing = nvda_config.conf["VisionAssistant"].get("advanced_model_routing", False)
		if adv_routing and task:
			adv = ""
			if task == "video":
				adv = nvda_config.conf["VisionAssistant"].get("gemini_video_model", "").strip()
			elif task in ("ocr", "vision"):
				adv = (
					(nvda_config.conf["VisionAssistant"].get("gemini_vision_model", "").strip() if task == "vision" else "")
					or nvda_config.conf["VisionAssistant"].get("gemini_ocr_model", "").strip()
				)
			elif task == "stt":
				adv = nvda_config.conf["VisionAssistant"].get("gemini_stt_model", "").strip()
			elif task == "tts":
				adv = nvda_config.conf["VisionAssistant"].get("gemini_tts_model", "").strip()
			elif task == "operator":
				adv = nvda_config.conf["VisionAssistant"].get("gemini_operator_model", "").strip()
			elif task == "live":
				adv = nvda_config.conf["VisionAssistant"].get("gemini_live_model", "").strip()

			if adv and "Default" not in adv and "Auto" not in adv:
				model = adv
			elif task == "live":
				from ...utils.media_capture import resolve_live_model

				model = resolve_live_model()
		elif task == "live":
			from ...utils.media_capture import resolve_live_model

			model = resolve_live_model()

		return model

	_banned_lock = threading.Lock()
	_banned_pending = None
	_banned_flush_scheduled = False

	@staticmethod
	def _update_banned(change):
		cls = GeminiHandler
		with cls._banned_lock:
			if cls._banned_pending is not None:
				banned = dict(cls._banned_pending)
			else:
				try:
					banned = json.loads(nvda_config.conf["VisionAssistant"].get("banned_gemini_keys", "{}"))
				except Exception:
					banned = {}
				if not isinstance(banned, dict):
					banned = {}
			result, changed = change(banned)
			if changed:
				cls._banned_pending = banned
				if not cls._banned_flush_scheduled:
					cls._banned_flush_scheduled = True
					core.callLater(0, cls._flush_banned)
			return result

	@staticmethod
	def _flush_banned():
		cls = GeminiHandler
		with cls._banned_lock:
			banned = cls._banned_pending
			cls._banned_pending = None
			cls._banned_flush_scheduled = False
		if banned is not None:
			nvda_config.conf["VisionAssistant"]["banned_gemini_keys"] = json.dumps(banned)

	@staticmethod
	def _is_key_banned(key, model=None, task=None):
		if model is None:
			model = GeminiHandler._get_current_model_for_ban(task=task)
		key_model = f"{key}::{model}"

		def check(banned):
			ban_time = banned.get(key_model)
			if not ban_time:
				return False, False
			if time.time() < ban_time:
				return True, False
			del banned[key_model]
			return False, True

		return GeminiHandler._update_banned(check)

	@staticmethod
	def _ban_key(key, minutes=None, model=None, task=None):
		if isinstance(minutes, bool):
			if minutes:
				minutes = None
			else:
				return

		now = time.time()
		if minutes is not None:
			reset_ts = now + (minutes * 60)
		else:
			try:
				from zoneinfo import ZoneInfo

				pt_tz = ZoneInfo("America/Los_Angeles")
			except Exception:
				pt_tz = datetime.timezone(datetime.timedelta(hours=-8))
			dt_pt = datetime.datetime.fromtimestamp(now, tz=pt_tz)
			next_midnight_pt = (dt_pt + datetime.timedelta(days=1)).replace(
				hour=0, minute=0, second=0, microsecond=0
			)
			reset_ts = next_midnight_pt.timestamp()

		if model is None:
			model = GeminiHandler._get_current_model_for_ban(task=task)
		key_model = f"{key}::{model}"

		def ban(banned):
			banned[key_model] = reset_ts
			return None, True

		GeminiHandler._update_banned(ban)

	@staticmethod
	def _get_api_keys(task=None):
		p = nvda_config.conf["VisionAssistant"]["active_provider"]
		raw = nvda_config.conf["VisionAssistant"]["api_key"]
		if p == "custom" and nvda_config.conf["VisionAssistant"]["custom_api_type"] == "gemini":
			raw = nvda_config.conf["VisionAssistant"]["custom_api_key"]
		clean_raw = raw.replace("\r\n", ",").replace("\n", ",")
		keys = [k.strip() for k in clean_raw.split(",") if k.strip()]
		if not keys and p == "custom":
			keys = [""]

		available_keys = [k for k in keys if not GeminiHandler._is_key_banned(k, task=task)]
		return available_keys

	@staticmethod
	def is_key_exhausted_error(err_msg):
		return error_contract.is_key_exhausted_error(err_msg)

	@staticmethod
	def _get_opener(url=None):
		return get_proxy_opener(url)

	@staticmethod
	def _upload_file_common(file_path, mime_type, key, report_callback=None, abort_checker=None, task=None):
		from ..core import AIHandler

		base_upload_url = AIHandler.get_endpoint("upload")
		file_size = os.path.getsize(file_path)

		def default_progress_callback(percent):
			# Translators: Status message showing the file upload progress percentage.
			msg = _("Uploading: {percent}%").format(percent=percent)
			if report_callback:
				try:
					report_callback(msg, cancel=True)
				except TypeError:
					report_callback(msg)
			else:
				if plugin_state.plugin_instance:
					plugin_state.plugin_instance.report_status(msg, cancel=True)
				else:
					plugin_state.speak_status(msg, cancel=True)

		try:
			headers_init = {
				"X-Goog-Upload-Protocol": "resumable",
				"X-Goog-Upload-Command": "start",
				"X-Goog-Upload-Header-Content-Length": str(file_size),
				"X-Goog-Upload-Header-Content-Type": mime_type,
				"Content-Type": "application/json",
				"x-goog-api-key": key,
				"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/128.0.0.0 Safari/537.36",
			}
			req_init = request.Request(
				base_upload_url,
				data=json.dumps({"file": {"display_name": os.path.basename(file_path)}}).encode(),
				headers=headers_init,
				method="POST",
			)
			opener = get_proxy_opener()

			with opener.open(req_init, timeout=120) as r:
				upload_url = r.headers.get("x-goog-upload-url")

			if not upload_url or (abort_checker and abort_checker()):
				return None, None

			headers_up = {
				"Content-Length": str(file_size),
				"X-Goog-Upload-Offset": "0",
				"X-Goog-Upload-Command": "upload, finalize",
				"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/128.0.0.0 Safari/537.36",
			}

			reader = ProgressFileReader(
				file_path,
				callback=default_progress_callback,
				abort_checker=abort_checker,
			)
			req_up = request.Request(upload_url, data=reader, headers=headers_up, method="POST")

			with opener.open(req_up, timeout=3600) as r:
				res = json.loads(r.read().decode())
				uri, name = res["file"]["uri"], res["file"]["name"]

			if abort_checker and abort_checker():
				return None, None

			p_active = nvda_config.conf["VisionAssistant"]["active_provider"]
			base_api_url = AIHandler.get_base_url(p_active).rstrip("/")
			clean_base = re.sub(r"/(v1|v1beta|v1alpha)$", "", base_api_url, flags=re.IGNORECASE)

			for attempt in range(150):
				if abort_checker and abort_checker():
					return None, None
				check_url, check_headers = _apply_api_key(
					f"{clean_base}/v1beta/{name}",
					key,
					{
						"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/128.0.0.0 Safari/537.36",
					},
				)
				req_check = request.Request(check_url, headers=check_headers)
				try:
					with opener.open(req_check, timeout=30) as r:
						data = json.loads(r.read().decode())
						if data.get("state") == "ACTIVE":
							GeminiHandler._register_file_uri(uri, key)
							duration_sec = None
							v_meta = data.get("videoMetadata") or data.get("video_metadata") or {}
							dur_str = (
								v_meta.get("videoDuration")
								or v_meta.get("video_duration")
								or v_meta.get("duration")
								or ""
							)
							if dur_str:
								try:
									duration_sec = float(dur_str.rstrip("s"))
								except Exception as e:
									log.debug(f"Duration parse failed: {e}")
							if duration_sec:
								if not hasattr(GeminiHandler, "_file_durations"):
									GeminiHandler._file_durations = {}
								GeminiHandler._file_durations[uri] = duration_sec
							return uri, duration_sec
						if data.get("state") == "FAILED":
							break
				except Exception as e:
					log.debug(f"File state poll failed: {e}")
				for step in range(4):
					if abort_checker and abort_checker():
						return None, None
					time.sleep(0.5)

			return None, None
		except error.HTTPError as e:
			err_msg = GeminiHandler._handle_error(e)
			if hasattr(e, "code") and e.code == 429:
				is_daily = getattr(e, "is_daily", False)
				is_fatal_error = error_contract.is_daily_quota_error(err_msg)
				model_for_ban = GeminiHandler._get_current_model_for_ban(task=task)
				if is_daily or is_fatal_error:
					GeminiHandler._ban_key(key, model=model_for_ban, task=task)
			raise e

	@staticmethod
	def _handle_error(e):
		server_msg = getattr(e, "parsed_msg", None)
		retry_delay = getattr(e, "retry_delay", None)
		is_daily_quota = getattr(e, "is_daily", False)

		if server_msg is not None:
			return server_msg

		if hasattr(e, "read"):
			try:
				if not hasattr(e, "_cached_raw_err"):
					e._cached_raw_err = e.read().decode("utf-8")
				raw_err = e._cached_raw_err

				log.debug(f"RAW API ERROR RESPONSE: {raw_err}")
				if raw_err:
					err_json = json.loads(raw_err)
					err_val = err_json.get("error")
					if isinstance(err_val, dict):
						server_msg = err_val.get("message")

						details = err_val.get("details", [])
						for item in details:
							if not isinstance(item, dict):
								continue

							if "RetryInfo" in str(item.get("@type", "")):
								delay_str = item.get("retryDelay", "")
								if delay_str and delay_str.endswith("s"):
									try:
										retry_delay = float(delay_str[:-1])
									except Exception:
										pass

							elif "QuotaFailure" in str(item.get("@type", "")):
								violations = item.get("violations", [])
								for viol in violations:
									if isinstance(viol, dict):
										q_id = str(viol.get("quotaId", "")).lower()
										if any(x in q_id for x in ["perday", "requestsperday", "daily"]):
											is_daily_quota = True
					else:
						server_msg = err_val or err_json.get("message")
			except Exception as ex:
				log.debug(f"Failed to parse raw error: {ex}")

		if server_msg:
			if is_daily_quota and "requestsperday" not in server_msg.lower():
				# Translators: Note appended to the API error message when the daily RequestsPerDay quota limit is reached.
				server_msg += _(" (RequestsPerDay quota exceeded)")
			e.parsed_msg = server_msg
			e.is_daily = is_daily_quota
			if retry_delay is not None:
				e.retry_delay = retry_delay
			return server_msg

		if hasattr(e, "code"):
			if e.code == 400:
				# Translators: Error message for Bad Request (400)
				return _("Error 400: Bad Request (Check API Key)")
			if e.code == 403:
				# Translators: Error message for Forbidden (403)
				return _("Error 403: Forbidden (Check Region)")
			if e.code == 429:
				return "QUOTA_EXCEEDED"
			if e.code >= 500:
				return "SERVER_ERROR"

		return str(e)

	@staticmethod
	def _call_with_retry(func_logic, key, *args, max_retries=None):
		if max_retries is None:
			max_retries = GeminiHandler._max_retries
		last_exc = None
		for attempt in range(max_retries):
			try:
				return func_logic(key, *args)
			except error.HTTPError as e:
				err_msg = GeminiHandler._handle_error(e)
				err_msg_lower = err_msg.lower()
				e.parsed_msg = err_msg

				is_retryable = False
				if hasattr(e, "code") and e.code >= 500:
					is_retryable = True

				used_model = getattr(e, "used_model", None)
				task = getattr(e, "task", None)
				if not used_model and hasattr(e, "url") and e.url and "/models/" in e.url:
					used_model = e.url.split("/models/")[-1].split(":")[0].split("?")[0]
				if not used_model:
					if len(args) >= 4 and isinstance(args[3], str) and args[3] in ("chat", "video", "ocr", "vision", "operator", "tts", "stt"):
						task = args[3]
					used_model = GeminiHandler._get_current_model_for_ban(task=task)

				delay_sec = getattr(e, "retry_delay", None)
				if delay_sec is None:
					delay_sec = _parse_retry_delay_seconds(err_msg)

				if hasattr(e, "code") and e.code == 429:
					if delay_sec and delay_sec > 60:
						GeminiHandler._ban_key(key, minutes=delay_sec / 60.0, model=used_model, task=task)
						is_retryable = False
					elif error_contract.is_daily_quota_error(err_msg_lower):
						GeminiHandler._ban_key(key, model=used_model, task=task)
						is_retryable = False
					else:
						n_keys = len(GeminiHandler._get_api_keys(task=task))
						is_retryable = n_keys <= 1
				elif (
					"high demand" in err_msg_lower or "exhausted" in err_msg_lower or "quota" in err_msg_lower
				):
					if delay_sec and delay_sec > 60:
						GeminiHandler._ban_key(key, minutes=delay_sec / 60.0, model=used_model, task=task)
						is_retryable = False
					elif error_contract.is_daily_quota_error(err_msg_lower):
						GeminiHandler._ban_key(key, model=used_model, task=task)
						is_retryable = False
					else:
						n_keys = len(GeminiHandler._get_api_keys(task=task))
						is_retryable = not (n_keys > 1 and error_contract.is_key_exhausted_error(err_msg_lower))

				if delay_sec is not None and delay_sec > 0 and is_retryable:
					n_keys = len(GeminiHandler._get_api_keys())
					if n_keys > 1:
						is_retryable = False
					else:
						if attempt == 0:
							time.sleep(delay_sec + 0.5)
							last_exc = e
							continue
						else:
							is_retryable = False

				if not is_retryable:
					raise e

				last_exc = e
			except error.URLError as e:
				last_exc = e

			if attempt < max_retries - 1:
				is_busy = False
				if last_exc:
					if hasattr(last_exc, "code") and last_exc.code >= 500:
						is_busy = True
					elif getattr(last_exc, "parsed_msg", None) and error_contract.is_server_busy_error(last_exc.parsed_msg):
						is_busy = True

				if is_busy:
					backoff_base = min(25.0, 3.5 * (1.8 ** attempt))
					sleep_sec = backoff_base + random.uniform(0.5, 1.5)
				else:
					sleep_sec = (1.5 * (attempt + 1)) + random.uniform(0.2, 0.8)

				log.debug(f"Gemini retry attempt {attempt + 2}/{max_retries} in {sleep_sec:.2f}s (busy={is_busy})")
				time.sleep(sleep_sec)
		raise last_exc

	@staticmethod
	def _register_file_uri(uri, key):
		if uri and key:
			GeminiHandler._file_uri_keys[uri] = key
			while len(GeminiHandler._file_uri_keys) > 200:
				GeminiHandler._file_uri_keys.pop(next(iter(GeminiHandler._file_uri_keys)))

	@staticmethod
	def _get_registered_key(uri):
		if not uri:
			return None
		return GeminiHandler._file_uri_keys.get(uri)

	@staticmethod
	def _call_with_key(func_logic, key, *args, max_retries=None):
		try:
			return GeminiHandler._call_with_retry(func_logic, key, *args, max_retries=max_retries)
		except error.HTTPError as e:
			err_msg = getattr(e, "parsed_msg", GeminiHandler._handle_error(e))
			if err_msg == "QUOTA_EXCEEDED":
				# Translators: Message of a dialog which may pop up while performing an AI call
				err_msg = _("Error 429: Quota Exceeded (Try later)")
			elif err_msg == "SERVER_ERROR":
				# Translators: Server error message with HTTP status code and reason description.
				err_msg = _("Server Error {code}: {reason}").format(code=e.code, reason=e.reason)
			return "ERROR:" + err_msg
		except Exception as e:
			log.error(f"Gemini call with key failed: {_redact_key(e)}", exc_info=True)
			return "ERROR:" + str(e)

	@staticmethod
	def _logic(key, prompt, attachments, json_mode, task="chat"):
		from ..core import AIHandler

		p_active = nvda_config.conf["VisionAssistant"]["active_provider"]
		model = ""
		if p_active == "custom":
			model = nvda_config.conf["VisionAssistant"]["custom_model_name"].strip()

		base_endpoint = AIHandler.get_endpoint(task, model_override=model if model else None)
		url, auth_headers = _apply_api_key(base_endpoint, key)

		is_interactions = "/interactions" in base_endpoint

		if is_interactions:
			if not model:
				if nvda_config.conf["VisionAssistant"].get("advanced_model_routing", False):
					model = nvda_config.conf["VisionAssistant"].get(f"gemini_{task}_model", "").strip()
					if not model and task == "vision":
						model = nvda_config.conf["VisionAssistant"].get("gemini_ocr_model", "").strip()
				if not model:
					model = nvda_config.conf["VisionAssistant"].get("model_name", "gemini-flash-latest").strip()
			if not model or model.lower() in ("default", "auto", ""):
				model = "gemini-flash-latest"
			if model in ("gemini-2.5-flash", "gemini-2.5-flash-lite", "gemini-2.0-flash", "gemini-1.5-flash"):
				model = "gemini-flash-latest"

			input_data = []
			if isinstance(prompt, list):
				has_roles = any(isinstance(turn, dict) and "role" in turn for turn in prompt)
				if has_roles:
					for turn in prompt:
						role = turn.get("role", "user")
						step_type = "user_input" if role == "user" else "model_output"
						contents = []
						for p in turn.get("parts", []):
							if "text" in p:
								contents.append({"type": "text", "text": p["text"]})
							elif "fileData" in p or "file_data" in p:
								fd = p.get("fileData") or p.get("file_data")
								mime = fd.get("mimeType") or fd.get("mime_type", "")
								uri = fd.get("fileUri") or fd.get("file_uri")
								contents.append({"type": _mime_to_type(mime), "mime_type": mime, "uri": uri})
							elif "inlineData" in p or "inline_data" in p:
								idat = p.get("inlineData") or p.get("inline_data")
								mime = idat.get("mimeType") or idat.get("mime_type", "")
								contents.append({"type": _mime_to_type(mime), "mime_type": mime, "data": idat.get("data")})
						if contents:
							input_data.append({"type": step_type, "content": contents})
				else:
					for item in prompt:
						if isinstance(item, dict):
							if "parts" in item:
								for p in item["parts"]:
									if "text" in p:
										input_data.append({"type": "text", "text": p["text"]})
									elif "fileData" in p or "file_data" in p:
										fd = p.get("fileData") or p.get("file_data")
										mime = fd.get("mimeType") or fd.get("mime_type", "")
										uri = fd.get("fileUri") or fd.get("file_uri")
										input_data.append({"type": _mime_to_type(mime), "mime_type": mime, "uri": uri})
									elif "inlineData" in p or "inline_data" in p:
										idat = p.get("inlineData") or p.get("inline_data")
										mime = idat.get("mimeType") or idat.get("mime_type", "")
										input_data.append({"type": _mime_to_type(mime), "mime_type": mime, "data": idat.get("data")})
							elif "type" in item:
								input_data.append(item)
			else:
				if attachments:
					for att in attachments:
						mime = att.get("mime_type", "")
						itype = _mime_to_type(mime)
						if "file_uri" in att:
							item = {"type": itype, "mime_type": mime, "uri": att["file_uri"]}
							if att.get("video_metadata"):
								item["start_offset"] = att["video_metadata"].get("start_offset")
								item["end_offset"] = att["video_metadata"].get("end_offset")
							input_data.append(item)
						elif "data" in att:
							input_data.append({"type": itype, "mime_type": mime, "data": att["data"]})
				if prompt and "transcribe" not in base_endpoint.lower():
					input_data.append({"type": "text", "text": prompt})

			payload = {
				"model": model,
				"input": input_data,
			}
			if json_mode:
				payload["response_format"] = [{"type": "text", "mime_type": "application/json"}]
		else:
			if isinstance(prompt, list):
				contents = prompt
			else:
				parts = []
				if attachments:
					for att in attachments:
						if "file_uri" in att:
							fd_part = {"fileData": {"mimeType": att["mime_type"], "fileUri": att["file_uri"]}}
							if att.get("video_metadata"):
								fd_part["videoMetadata"] = {
									"startOffset": att["video_metadata"].get("start_offset"),
									"endOffset": att["video_metadata"].get("end_offset"),
								}
							parts.append(fd_part)
						elif "data" in att:
							parts.append({"inlineData": {"mimeType": att["mime_type"], "data": att["data"]}})
				if prompt and "transcribe" not in base_endpoint.lower():
					parts.append({"text": prompt})
				contents = [{"parts": parts}]

			payload = {
				"contents": contents,
				"safetySettings": [
					{"category": "HARM_CATEGORY_HARASSMENT", "threshold": "BLOCK_NONE"},
					{"category": "HARM_CATEGORY_HATE_SPEECH", "threshold": "BLOCK_NONE"},
					{"category": "HARM_CATEGORY_SEXUALLY_EXPLICIT", "threshold": "BLOCK_NONE"},
					{"category": "HARM_CATEGORY_DANGEROUS_CONTENT", "threshold": "BLOCK_NONE"},
				],
			}
			if json_mode:
				payload["generationConfig"] = {"responseMimeType": "application/json"}
			elif task == "chat" and _has_url(contents):
				payload["tools"] = [{"url_context": {}}]

			if "transcribe" in base_endpoint.lower():
				s_code = nvda_config.conf["VisionAssistant"].get("source_language", "auto")
				if s_code and s_code != "auto":
					bcp_code = s_code.replace("_", "-")
					if "generationConfig" not in payload:
						payload["generationConfig"] = {}
					payload["generationConfig"]["audioTranscriptionConfig"] = {
						"languageCodes": [bcp_code]
					}

			_apply_gemma_thinking_patch(payload, base_endpoint)

		headers = {
			"Content-Type": "application/json",
			"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/128.0.0.0 Safari/537.36",
		}
		headers.update(auth_headers)

		try:
			if task == "video":
				stream_endpoint = base_endpoint
				if not is_interactions:
					if ":generateContent" in stream_endpoint:
						stream_endpoint = stream_endpoint.replace(":generateContent", ":streamGenerateContent")
				else:
					payload["stream"] = True

				s_connector = "&" if "?" in stream_endpoint else "?"
				stream_url, stream_headers = _apply_api_key(
					f"{stream_endpoint}{s_connector}alt=sse", key, headers
				)
				req = request.Request(
					stream_url, data=json.dumps(payload).encode("utf-8"), headers=stream_headers
				)

				collected = []
				block_reason = None
				safety_blocked = False
				with GeminiHandler._get_opener(stream_url).open(req, timeout=600) as r:
					for raw_line in r:
						line = raw_line.decode("utf-8", "ignore").strip()
						if not line or not line.startswith("data:"):
							continue
						chunk = line[5:].strip()
						if not chunk or chunk == "[DONE]":
							continue
						try:
							obj = json.loads(chunk)
						except Exception:
							continue
						if is_interactions:
							delta = obj.get("delta", {})
							if delta.get("type") == "text" and delta.get("text"):
								collected.append(delta["text"])
							elif obj.get("status") == "failed":
								block_reason = obj.get("error", {}).get("message")
						else:
							pf = obj.get("promptFeedback")
							if pf and pf.get("blockReason"):
								block_reason = pf["blockReason"]
							for cand in obj.get("candidates", []):
								if cand.get("finishReason") == "SAFETY":
									safety_blocked = True
								collected.append(_extract_text_from_parts(cand.get("content", {}).get("parts", [])))

				text = "".join(collected)
				if json_mode and text:
					clean_j = clean_json_fence(text)
					try:
						parsed_j = json.loads(clean_j)
						if not isinstance(parsed_j, (dict, list)):
							text = ""
					except Exception:
						text = ""

				if text:
					return text
				if block_reason:
					# Translators: Error prefix shown when the AI response is blocked by safety filters.
					return "ERROR:" + _("Blocked by AI Safety Filters: ") + block_reason
				if safety_blocked:
					# Translators: Error shown when the AI response is blocked during generation.
					return "ERROR:" + _("The response was blocked mid-generation by safety filters.")
				return "ERROR:" + _(
					# Translators: Generic error message when Gemini returns an empty response.
					"AI failed to provide a response. This might be due to safety filters or a temporary server issue.",
				)

			req = request.Request(url, data=json.dumps(payload).encode("utf-8"), headers=headers)

			with GeminiHandler._get_opener(url).open(req, timeout=600) as r:
				res = json.loads(r.read().decode())
				if is_interactions:
					text_parts = []
					safety_blocked = False
					outputs = res.get("outputs", [])
					for out in outputs:
						if isinstance(out, dict) and out.get("type") == "text" and out.get("text"):
							text_parts.append(out["text"])
					if not text_parts:
						steps = res.get("steps", [])
						for step in steps:
							if step.get("type") in ("model_output", None, "") or "content" in step:
								for c in step.get("content", []):
									if isinstance(c, dict) and c.get("type") == "text" and c.get("text"):
										text_parts.append(c["text"])
							if step.get("finish_reason") == "SAFETY":
								safety_blocked = True
					if text_parts:
						return "".join(text_parts)
					if safety_blocked:
						# Translators: Error shown when the AI response is blocked during generation.
						return "ERROR:" + _("The response was blocked mid-generation by safety filters.")
					if res.get("status") == "failed" and "error" in res:
						return "ERROR:" + res["error"].get("message", "Request failed.")
					# Translators: Error shown when the response structure is unexpected or empty.
					return "ERROR:" + _("AI returned an empty response structure.")

				candidates = res.get("candidates")
				if not candidates:
					if "promptFeedback" in res and "blockReason" in res["promptFeedback"]:
						return (
							"ERROR:" + _("Blocked by AI Safety Filters: ") + res["promptFeedback"]["blockReason"]
						)
					return "ERROR:" + _(
						"AI failed to provide a response. This might be due to safety filters or a temporary server issue.",
					)

				first_candidate = candidates[0]
				content = first_candidate.get("content", {})
				parts = content.get("parts", [])
				if not parts:
					if first_candidate.get("finishReason") == "SAFETY":
						return "ERROR:" + _("The response was blocked mid-generation by safety filters.")
					# Translators: Error shown when the response structure is unexpected or empty.
					return "ERROR:" + _("AI returned an empty response structure.")
				return _extract_text_from_parts(parts)
		except error.HTTPError as e:
			e.used_model = model
			e.task = task
			raise e


	@staticmethod
	def _call_with_rotation(func_logic, *args, **kwargs):
		task = kwargs.pop("task", None)
		keys = GeminiHandler._get_api_keys(task=task)
		if not keys:
			# Translators: Error when no API keys are found in settings
			return "ERROR:" + _("No valid API key available or daily quota exhausted for all keys.")

		num_keys = len(keys)
		for i in range(num_keys):
			idx = (GeminiHandler._working_key_idx + i) % num_keys
			key = keys[idx]
			log.debug(f"Gemini rotation: trying key index {idx} (task={task})")
			key_start = time.time()
			try:
				res = GeminiHandler._call_with_retry(func_logic, key, *args)
				GeminiHandler._working_key_idx = idx
				log.debug(
					f"Gemini rotation: key index {idx} succeeded in {int((time.time() - key_start) * 1000)} ms",
				)
				return res
			except error.HTTPError as e:
				err_msg = getattr(e, "parsed_msg", GeminiHandler._handle_error(e))

				if error_contract.is_server_busy_error(err_msg):
					log.warning(f"Gemini server is busy ({err_msg}). Halting key rotation.")
					if (not err_msg or err_msg == "SERVER_ERROR") and hasattr(e, "code"):
						# Translators: Server error message with HTTP status code and reason description.
						err_msg = _("Server Error {code}: {reason}").format(code=e.code, reason=e.reason)
					return "ERROR:" + err_msg

				is_quota_or_server = (
					err_msg in ["QUOTA_EXCEEDED", "SERVER_ERROR"]
					or GeminiHandler.is_key_exhausted_error(err_msg)
					or (hasattr(e, "code") and e.code == 429)
					or (hasattr(e, "code") and e.code >= 500)
				)

				if is_quota_or_server:
					log.warning(f"Gemini Key index {idx} failed with {err_msg}. Trying next...")
					if i < num_keys - 1:
						continue

					log.error(f"All Gemini API Keys failed. Last error: {err_msg}")
					if hasattr(e, "code") and e.code >= 500:
						# Translators: Server error message with HTTP status code and reason description.
						err_msg = _("Server Error {code}: {reason}").format(code=e.code, reason=e.reason)
						return "ERROR:" + err_msg
					else:
						# Translators: Error when all available API keys fail
						return "ERROR:" + _("All API Keys failed (Quota/Server).")

				log.error(f"Gemini API Error with key {idx}: {err_msg}")
				return "ERROR:" + err_msg
			except Exception as e:
				log.error(
					f"Unexpected error in Gemini rotation with key {idx}: {_redact_key(e)}",
					exc_info=True,
				)
				return "ERROR:" + str(e)
		# Translators: Generic error message when an operation fails for an unknown reason.
		return "ERROR:" + _("Unknown error occurred.")

	@staticmethod
	def translate(text, target_lang):
		def _logic(key, txt, lang):
			from ..core import AIHandler

			p_active = nvda_config.conf["VisionAssistant"]["active_provider"]
			if p_active == "custom":
				base_url = AIHandler.get_base_url("custom")
				model = nvda_config.conf["VisionAssistant"]["custom_model_name"].strip()
			else:
				base_url = AIHandler.get_base_url("gemini")
				model = nvda_config.conf["VisionAssistant"]["model_name"]
			clean_base = re.sub(r"/(v1|v1beta|v1alpha)$", "", base_url, flags=re.IGNORECASE)
			v_tag = "/v1beta"
			url = f"{clean_base}{v_tag}/models/{model}:generateContent"

			quick_template = (
				get_prompt_text("translate_quick") or "Translate to {target_lang}. Output ONLY translation."
			)
			quick_prompt = apply_prompt_template(quick_template, [("target_lang", lang)])
			payload = {"contents": [{"parts": [{"text": quick_prompt}, {"text": txt}]}]}

			_apply_gemma_thinking_patch(payload, model)

			req = request.Request(
				url,
				data=json.dumps(payload).encode("utf-8"),
				headers={"Content-Type": "application/json", "x-goog-api-key": key},
			)
			with GeminiHandler._get_opener(url).open(req, timeout=90) as r:
				res = json.loads(r.read().decode())
				parts = res["candidates"][0]["content"].get("parts", [])
				return _extract_text_from_parts(parts)

		return GeminiHandler._call_with_rotation(_logic, text, target_lang)

	@staticmethod
	def upload_and_process_batch(
		file_path,
		mime_type,
		page_count,
		prompt=None,
		page_range_text="",
		abort_checker=None,
	):
		keys = GeminiHandler._get_api_keys(task="ocr")
		if not keys:
			# Translators: Error message for missing API Keys
			return ["ERROR:" + _("No API Keys.")]

		p_active = nvda_config.conf["VisionAssistant"]["active_provider"]
		upload_support = True
		if p_active == "custom":
			upload_support = nvda_config.conf["VisionAssistant"].get("custom_upload_support", False)

		if p_active == "custom":
			model = nvda_config.conf["VisionAssistant"].get("custom_ocr_model", "").strip() or nvda_config.conf["VisionAssistant"]["custom_model_name"].strip()
		elif nvda_config.conf["VisionAssistant"].get("advanced_model_routing", False):
			model = nvda_config.conf["VisionAssistant"].get("gemini_ocr_model", "").strip() or nvda_config.conf["VisionAssistant"].get("model_name", "gemini-flash-latest").strip()
		else:
			model = nvda_config.conf["VisionAssistant"].get("model_name", "gemini-flash-latest").strip()
		if not model or model.lower() in ("default", "auto", ""):
			model = "gemini-flash-latest"

		if not upload_support:
			try:
				import fitz

				parts = []
				doc = fitz.open(file_path)
				for i in range(len(doc)):
					page = doc.load_page(i)
					pix = page.get_pixmap(matrix=fitz.Matrix(2, 2))
					img_data = base64.b64encode(pix.tobytes("jpg")).decode("utf-8")
					parts.append({"inlineData": {"mimeType": "image/jpeg", "data": img_data}})
				doc.close()
				if not prompt:
					prompt = apply_prompt_template(
						get_prompt_text("ocr_document_extract"),
						[("response_lang", nvda_config.conf["VisionAssistant"]["ai_response_language"])],
					)
				parts.append({"text": prompt})
				res_text = GeminiHandler._call_with_rotation(
					GeminiHandler._logic,
					[{"parts": parts}],
					None,
					False,
					"ocr",
					task="ocr",
				)
				if error_contract.is_ai_error(res_text):
					return [res_text]
				return split_page_separators(res_text)
			except Exception as e:
				return ["ERROR:" + str(e)]

		num_keys = len(keys)
		for i in range(num_keys):
			if abort_checker and abort_checker():
				return ["ERROR: Aborted"]

			idx = (GeminiHandler._working_key_idx + i) % num_keys
			key = keys[idx]
			try:

				def local_report(msg, cancel=True):
					if plugin_state.plugin_instance:
						plugin_state.plugin_instance.report_status(msg, cancel=cancel)
					else:
						plugin_state.speak_status(msg, cancel=cancel)

				try:
					uri, _dur = GeminiHandler._upload_file_common(
						file_path,
						mime_type,
						key,
						report_callback=local_report,
						abort_checker=abort_checker,
					)
				except error.HTTPError as up_err:
					up_msg = getattr(up_err, "parsed_msg", GeminiHandler._handle_error(up_err))
					if error_contract.is_server_busy_error(up_msg):
						return ["ERROR:" + up_msg]
					if error_contract.is_daily_quota_error(up_msg):
						GeminiHandler._ban_key(key, model=model)
					raise up_err
				except Exception as up_ex:
					err_str = str(up_ex).lower()
					if error_contract.is_server_busy_error(err_str):
						return ["ERROR:" + str(up_ex)]
					raise up_ex

				if not uri:
					if i < num_keys - 1:
						if plugin_state.plugin_instance:
							# Translators: Message reported when an upload fails and the system automatically switches to the next available API key.
							msg = _("Upload failed. Rotating key...")
							plugin_state.plugin_instance.report_status(msg)
						continue
					# Translators: Error message for upload failure
					return ["ERROR:" + _("Upload failed.")]

				if not prompt:
					prompt = apply_prompt_template(
						get_prompt_text("ocr_document_extract"),
						[("response_lang", nvda_config.conf["VisionAssistant"]["ai_response_language"])],
					)
				attachments = [{"mime_type": mime_type, "file_uri": uri}]

				if plugin_state.plugin_instance and page_range_text:
					rng = page_range_text.split("-", 1)
					if len(rng) == 2:
						process_msg = _("Processing pages {start} to {end}...").format(
							start=rng[0],
							end=rng[1],
						)
						plugin_state.plugin_instance.report_status(process_msg)

				for gen_attempt in range(10):
					res = GeminiHandler._call_with_key(
						GeminiHandler._logic,
						key,
						prompt,
						attachments,
						False,
						"ocr",
						max_retries=1,
					)

					if res and not error_contract.is_ai_error(res):
						GeminiHandler._working_key_idx = idx
						return split_page_separators(res)

					err_msg = (
						error_contract.ai_error_message(res)
						if error_contract.is_ai_error(res)
						else "Unknown Error"
					)
					err_msg_lower = err_msg.lower()

					is_fatal_error = error_contract.is_daily_quota_error(err_msg_lower)

					if is_fatal_error:
						GeminiHandler._ban_key(key, model=model)
						if i < num_keys - 1:
							break
						return [res]

					if error_contract.is_hard_error(err_msg_lower):
						return [res]

					delay_sec = _parse_retry_delay_seconds(err_msg) or 0

					if delay_sec > 0:
						if plugin_state.plugin_instance:
							# Translators: Message shown when an API rate limit is reached. {sec} is the number of seconds to wait.
							retry_msg = _("Rate limit reached. Waiting {sec}s before retry...").format(
								sec=int(delay_sec),
							)
							plugin_state.plugin_instance.report_status(retry_msg)
						for step in range(int(delay_sec * 2) + 2):
							if abort_checker and abort_checker():
								return ["ERROR: Aborted"]
							time.sleep(0.5)
						continue

					if gen_attempt < 9:
						if plugin_state.plugin_instance:
							if page_range_text:
								retry_msg = _(
									# Translators: Status message indicating an API request retry due to a temporary error for specific pages. {error} is error details, {range} is the page range, {current} and {total} are attempts.
									"Temporary error ({error}). Retrying API request for pages {range} (Attempt {current}/{total})...",
								).format(
									error=err_msg,
									range=page_range_text,
									current=gen_attempt + 2,
									total=10,
								)
							else:
								retry_msg = _(
									# Translators: Status message indicating an API request retry due to a temporary error for specific pages. {error} is replaced with details, {range} is the page range, {current} and {total} are attempts.
									"Temporary error ({error}). Retrying on current key (Attempt {current}/{total})...",
								).format(error=err_msg, current=gen_attempt + 2, total=10)
							plugin_state.plugin_instance.report_status(retry_msg)
						time_limit_sleep = 5.0 * (gen_attempt + 1)
						for step in range(int(time_limit_sleep * 2)):
							if abort_checker and abort_checker():
								return ["ERROR: Aborted"]
							time.sleep(0.5)
				else:
					if i == num_keys - 1 or error_contract.is_server_busy_error(err_msg_lower):
						# Translators: Error message returned when all configured API keys have failed during batch processing.
						all_failed_err = _("All keys failed.")
						return [res] if res else ["ERROR:" + all_failed_err]

			except Exception as e:
				if abort_checker and abort_checker():
					return ["ERROR: Aborted"]
				err_str = str(e).lower()
				if error_contract.is_server_busy_error(err_str):
					return ["ERROR:" + str(e)]
				log.warning(
					f"Error in upload_and_process_batch with key index {idx}: {_redact_key(e)}",
					exc_info=True,
				)
				if i == num_keys - 1:
					return ["ERROR:" + str(e)]

			if i < num_keys - 1:
				if plugin_state.plugin_instance:
					# Translators: Message reported when API quota is exhausted and the system rotates key.
					msg = _("Daily quota exhausted or retries failed. Rotating key and re-uploading...")
					plugin_state.plugin_instance.report_status(msg)

		# Translators: Error message returned when all configured API keys have failed during batch processing.
		return ["ERROR:" + _("All keys failed.")]

	@staticmethod
	def chat(history, new_msg, file_uri, mime_type, file_data=None):
		def _logic(key, hist, msg, uri, mime, f_data):
			from ..core import AIHandler

			url = AIHandler.get_endpoint("chat")
			full_url, chat_headers = _apply_api_key(url, key, {"Content-Type": "application/json"})

			if "/interactions" in url:
				input_steps = []
				for turn in hist:
					role = turn.get("role", "user")
					step_type = "user_input" if role == "user" else "model_output"
					contents = []
					for part in turn.get("parts", []):
						if "text" in part:
							contents.append({"type": "text", "text": part["text"]})
						elif "fileData" in part or "file_data" in part:
							fd = part.get("fileData") or part.get("file_data")
							m_type = fd.get("mimeType") or fd.get("mime_type", "")
							uri = fd.get("fileUri") or fd.get("file_uri")
							contents.append({"type": _mime_to_type(m_type), "mime_type": m_type, "uri": uri})
						elif "inlineData" in part or "inline_data" in part:
							idat = part.get("inlineData") or part.get("inline_data")
							m_type = idat.get("mimeType") or idat.get("mime_type", "")
							contents.append({"type": _mime_to_type(m_type), "mime_type": m_type, "data": idat.get("data")})
					if contents:
						input_steps.append({"type": step_type, "content": contents})

				user_contents = []
				if uri:
					user_contents.append({"type": _mime_to_type(mime), "mime_type": mime, "uri": uri})
				elif f_data:
					user_contents.append({"type": _mime_to_type(mime), "mime_type": mime, "data": f_data})
				if msg:
					user_contents.append({"type": "text", "text": msg})
				if user_contents:
					input_steps.append({"type": "user_input", "content": user_contents})

				p_active = nvda_config.conf["VisionAssistant"]["active_provider"]
				model = ""
				if p_active == "custom":
					model = nvda_config.conf["VisionAssistant"]["custom_model_name"].strip()
				if not model:
					model = nvda_config.conf["VisionAssistant"].get("model_name", "gemini-flash-latest").strip()
				if not model or model.lower() in ("default", "auto", ""):
					model = "gemini-flash-latest"
				if model in ("gemini-2.5-flash", "gemini-2.5-flash-lite", "gemini-2.0-flash", "gemini-1.5-flash"):
					model = "gemini-flash-latest"

				payload = {
					"model": model,
					"input": input_steps,
				}

				req = request.Request(full_url, data=json.dumps(payload).encode("utf-8"), headers=chat_headers)
				with GeminiHandler._get_opener().open(req, timeout=120) as r:
					res = json.loads(r.read().decode())
					for step in res.get("steps", []):
						if step.get("type") == "model_output":
							for c in step.get("content", []):
								if c.get("type") == "text":
									return c.get("text", "")
					return ""

			contents = list(hist)
			user_parts = []
			if uri:
				user_parts.append({"fileData": {"mimeType": mime, "fileUri": uri}})
			elif f_data:
				user_parts.append({"inlineData": {"mimeType": mime, "data": f_data}})
			user_parts.append({"text": msg})
			contents.append({"role": "user", "parts": user_parts})

			payload = {"contents": contents}
			if _has_url(contents):
				payload["tools"] = [{"url_context": {}}]
			_apply_gemma_thinking_patch(payload, url)

			req = request.Request(
				full_url,
				data=json.dumps(payload).encode(),
				headers=chat_headers,
			)
			with GeminiHandler._get_opener().open(req, timeout=120) as r:
				res = json.loads(r.read().decode())
				parts = res["candidates"][0]["content"].get("parts", [])
				return _extract_text_from_parts(parts)


		forced_key = GeminiHandler._get_registered_key(file_uri) if file_uri else None
		if forced_key:
			return GeminiHandler._call_with_key(
				_logic,
				forced_key,
				history,
				new_msg,
				file_uri,
				mime_type,
				file_data,
			)
		return GeminiHandler._call_with_rotation(_logic, history, new_msg, file_uri, mime_type, file_data)

	@staticmethod
	def upload_for_chat(file_path, mime_type):
		p_active = nvda_config.conf["VisionAssistant"]["active_provider"]
		if p_active == "custom" and not nvda_config.conf["VisionAssistant"].get(
			"custom_upload_support",
			False,
		):
			return None

		keys = GeminiHandler._get_api_keys(task="chat")
		if not keys:
			return "ERROR:" + _("No valid API key available or daily quota exhausted for all keys.")

		for key in keys:
			try:
				uri, _dur = GeminiHandler._upload_file_common(file_path, mime_type, key)
				if uri:
					return uri
			except Exception:
				continue
		return None

	@staticmethod
	def generate_speech(text, voice_name):
		def _logic(key, txt, voice):
			from ..core import AIHandler

			p_active = nvda_config.conf["VisionAssistant"]["active_provider"]
			if p_active == "custom":
				main_model = nvda_config.conf["VisionAssistant"]["custom_model_name"].strip()
				adv_tts = nvda_config.conf["VisionAssistant"].get("custom_tts_model", "").strip()
			else:
				main_model = nvda_config.conf["VisionAssistant"]["model_name"]
				adv_tts = nvda_config.conf["VisionAssistant"].get("gemini_tts_model", "").strip()
			if nvda_config.conf["VisionAssistant"].get("advanced_model_routing", False) and adv_tts:
				tts_model = adv_tts
			else:
				if p_active == "custom":
					tts_model = main_model
				else:
					if "pro" in main_model.lower():
						tts_model = "gemini-2.5-pro-preview-tts"
					else:
						tts_model = "gemini-3.8-flash-tts"

			if p_active == "custom":
				base_url = AIHandler.get_base_url("custom")
			else:
				base_url = AIHandler.get_base_url("gemini")

			clean_base = re.sub(r"/(v1|v1beta|v1alpha)$", "", base_url, flags=re.IGNORECASE)
			v_tag = "/v1beta"
			url = f"{clean_base}{v_tag}/models/{tts_model}:generateContent"

			payload = {
				"contents": [{"parts": [{"text": txt}]}],
				"generationConfig": {
					"responseModalities": ["AUDIO"],
					"speechConfig": {"voiceConfig": {"prebuiltVoiceConfig": {"voiceName": voice}}},
				},
			}
			req = request.Request(
				url,
				data=json.dumps(payload).encode("utf-8"),
				headers={"Content-Type": "application/json", "x-goog-api-key": key},
			)
			with GeminiHandler._get_opener(url).open(req, timeout=600) as r:
				raw_resp = r.read().decode()
				try:
					res = json.loads(raw_resp)
				except Exception:
					raise Exception(f"Server returned non-JSON response: {raw_resp[:100]}")
				candidates = res.get("candidates", [])
				if not candidates:
					raise Exception("No candidates returned")
				content = candidates[0].get("content", {})
				parts = content.get("parts", [])
				if not parts:
					raise Exception("No parts in response")
				part = parts[0]
				if "inlineData" in part:
					return part["inlineData"]["data"]
				if "text" in part:
					raise Exception(f"Model refused audio: {part['text']}")
				raise Exception("Unknown response format")

		return GeminiHandler._call_with_rotation(_logic, text, voice_name, task="tts")

	@staticmethod
	def _upload_video_with_key(file_path, key, abort_checker=None):
		try:
			uri, _dur = GeminiHandler._upload_file_common(
				file_path,
				"video/mp4",
				key,
				abort_checker=abort_checker,
				task="video",
			)
			return uri
		except Exception as e:
			if abort_checker and abort_checker():
				log.debug("Gemini video upload aborted by user")
				return None
			err_msg = GeminiHandler._handle_error(e) if isinstance(e, error.HTTPError) else str(e)
			log.error(f"Gemini video upload error: {err_msg}")
			GeminiHandler._last_upload_error = err_msg
			GeminiHandler._last_upload_fatal = error_contract.is_region_error(err_msg)
			return None

	@staticmethod
	def upload_and_get_duration(file_path, report_callback=None, abort_checker=None, cache_path=None):
		keys = GeminiHandler._get_api_keys(task="video")
		num_keys = len(keys)
		GeminiHandler._last_upload_error = None
		GeminiHandler._last_upload_fatal = False
		_cache_key = cache_path if cache_path and os.path.isfile(cache_path) else file_path
		if os.path.isfile(file_path) and num_keys > 0:
			cached_uri, cached_dur, cached_key = GeminiHandler.find_cached_video(_cache_key, keys=keys)
			if cached_uri:
				return cached_uri, cached_dur, cached_key
		for i in range(num_keys):
			if abort_checker and abort_checker():
				return None, None, None
			idx = (GeminiHandler._working_key_idx + i) % num_keys
			key = keys[idx]
			if report_callback:
				file_size_mb = os.path.getsize(file_path) / (1024 * 1024)
				# Translators: Status message indicating video upload progress with file size in MB.
				report_callback(_("Uploading to AI ({size:.1f} MB)...").format(size=file_size_mb))

			uri = GeminiHandler._upload_video_with_key(file_path, key, abort_checker)
			if GeminiHandler._last_upload_fatal:
				break
			if uri:
				dur = GeminiHandler._file_durations.get(uri)
				GeminiHandler._working_key_idx = idx
				try:
					GeminiHandler._set_cached_video_uri(_cache_key, uri, dur, key)
				except Exception:
					pass
				return uri, dur, key
		return None, None, None

	@staticmethod
	def process_video_task(
		file_path,
		prompt,
		start_offset_sec=None,
		end_offset_sec=None,
		json_mode=False,
		report_callback=None,
		abort_checker=None,
		current_uri=None,
		current_key=None,
		is_direct=False,
		validator=None,
		cache_path=None,
		ensure_local_cb=None,
	):
		keys = GeminiHandler._get_api_keys(task="video")
		num_keys = len(keys)

		if current_key in keys:
			GeminiHandler._working_key_idx = keys.index(current_key)

		keys_exhausted = 0
		res = None

		while keys_exhausted < num_keys:
			if abort_checker and abort_checker():
				return None, None, None

			idx = GeminiHandler._working_key_idx % num_keys
			key = keys[idx]
			log.debug(f"Video task: Trying key index {idx}/{num_keys}")

			if not is_direct and key != current_key:
				current_uri = None

			try:
				if not current_uri and not is_direct:
					_cache_lookup_path = cache_path if cache_path and os.path.isfile(cache_path) else file_path
					if _cache_lookup_path and os.path.isfile(_cache_lookup_path):
						c_uri, _c_dur, c_key = GeminiHandler.find_cached_video(
							_cache_lookup_path, preferred_key=current_key or key, keys=keys
						)
						if c_uri and c_key:
							current_uri = c_uri
							current_key = c_key
							key = c_key
							idx = keys.index(c_key)
							GeminiHandler._working_key_idx = idx

					if not current_uri:
						if not file_path and ensure_local_cb:
							file_path = ensure_local_cb()
						if abort_checker and abort_checker():
							return None, None, None

						if file_path:
							_cache_key = cache_path if cache_path and os.path.isfile(cache_path) else file_path
							if os.path.isfile(file_path):
								cached_uri, _cached_dur = GeminiHandler._get_cached_video_uri(_cache_key, key)
								if cached_uri:
									current_uri = cached_uri
							if not current_uri:
								if report_callback and os.path.isfile(file_path):
									file_size_mb = os.path.getsize(file_path) / (1024 * 1024)
									upload_status = _(
										# Translators: Status message indicating video upload progress with file size in MB and retry attempt numbers.
										"Uploading to AI ({size:.1f} MB) (Key {current}/{total})..."
									).format(
										size=file_size_mb,
										current=idx + 1,
										total=num_keys,
									)
									report_callback(upload_status)

								current_uri = GeminiHandler._upload_video_with_key(file_path, key, abort_checker)
								if not current_uri:
									if report_callback:
										# Translators: Message reported when a file upload fails and the system is retrying.
										report_callback(_("Upload failed. Retrying..."))
									time.sleep(2.0)
									keys_exhausted += 1
									GeminiHandler._working_key_idx = (GeminiHandler._working_key_idx + 1) % num_keys
									continue
								try:
									dur = GeminiHandler._file_durations.get(current_uri)
									GeminiHandler._set_cached_video_uri(_cache_key, current_uri, dur, key)
								except Exception:
									pass
						current_key = key
				elif is_direct and not current_uri:
					current_uri = file_path
					current_key = key

				if not current_uri:
					keys_exhausted += 1
					GeminiHandler._working_key_idx = (GeminiHandler._working_key_idx + 1) % num_keys
					continue

				attachments = [{"mime_type": "video/mp4", "file_uri": current_uri}]
				if start_offset_sec is not None and end_offset_sec is not None and end_offset_sec != -1:
					attachments[0]["video_metadata"] = {
						"start_offset": f"{int(start_offset_sec)}s",
						"end_offset": f"{int(end_offset_sec)}s",
					}

				res = None
				for attempt in range(10):
					if abort_checker and abort_checker():
						return None, None, None

					res = GeminiHandler._call_with_key(
						GeminiHandler._logic,
						key,
						prompt,
						attachments,
						json_mode,
						"video",
						max_retries=1,
					)

					if res and not error_contract.is_ai_error(res):
						if json_mode:
							clean_j = clean_json_fence(res)
							is_valid_json = False
							try:
								parsed_j = json.loads(clean_j)
								if isinstance(parsed_j, (dict, list)):
									is_valid_json = True
							except Exception as je:
								log.warning(f"Video task JSON validation failed: {je}")
								is_valid_json = False

							if not is_valid_json:
								# Translators: Error shown internally when AI stops early
								res = "ERROR:" + _("Incomplete description. AI stopped early.")

					if res and not error_contract.is_ai_error(res):
						if validator and not validator(res):
							# Translators: Error shown internally when AI stops early
							res = "ERROR:" + _("Incomplete description. AI stopped early.")
						else:
							return res, current_uri, current_key

					err_msg = (
						error_contract.ai_error_message(res)
						if res and error_contract.is_ai_error(res)
						else "Unknown Error"
					)
					err_msg_lower = err_msg.lower()

					if error_contract.is_file_access_error(err_msg_lower):
						try:
							_ck = cache_path if cache_path and os.path.isfile(cache_path) else file_path
							GeminiHandler._clear_cached_video_uri(_ck, key=key)
						except Exception:
							pass
						if report_callback:
							report_callback(
								# Translators: Status message when an uploaded file is no longer accessible and the video is being re-uploaded with another key.
								_("Uploaded file is no longer accessible. Re-uploading with the next key..."),
							)
						break

					if error_contract.is_hard_error(err_msg_lower):
						return res, current_uri, current_key

					v_model = GeminiHandler._get_current_model_for_ban(task="video")
					if error_contract.is_daily_quota_error(err_msg_lower):
						log.warning(
							f"Video task: Key index {idx} exceeded daily quota ({err_msg}). Rotating key..."
						)
						GeminiHandler._ban_key(key, model=v_model, task="video")
						break

					delay_sec = _parse_retry_delay_seconds(err_msg) or 0
					is_key_exhausted = error_contract.is_key_exhausted_error(err_msg_lower)

					if delay_sec > 0:
						if delay_sec <= 90 and attempt < 2:
							log.warning(
								f"Video task: Key index {idx} rate-limited (waiting {delay_sec:.1f}s). Retrying on current key (Attempt {attempt + 1}/10)..."
							)
							if report_callback:
								report_callback(
									_("Rate limit reached. Waiting {sec}s before retry...").format(
										sec=int(delay_sec) + 1,
									)
								)
							for step in range(int((delay_sec + 1) * 2)):
								if abort_checker and abort_checker():
									return None, None, None
								time.sleep(0.5)
							continue

						log.warning(
							f"Video task: Key index {idx} rate limit exceeded with cooldown ({err_msg}). Rotating key..."
						)
						cooldown_min = (delay_sec + 2) / 60.0
						GeminiHandler._ban_key(key, minutes=cooldown_min, model=v_model, task="video")
						break

					if is_key_exhausted and num_keys > 1:
						log.warning(
							f"Video task: Key index {idx} exhausted without retry delay ({err_msg}). Rotating key..."
						)
						break

					if report_callback:
						report_callback(
							_(
								# Translators: Status message indicating an API request retry due to a temporary error. {error} is replaced with details, {current} and {total} are attempts.
								"Temporary error ({error}). Retrying on current key (Attempt {current}/{total})...",
							).format(error=err_msg, current=attempt + 1, total=10),
						)

					time_limit_sleep = (5.0 * (attempt + 1)) + random.uniform(0.5, 2.0)
					for step in range(int(time_limit_sleep * 2)):
						if abort_checker and abort_checker():
							return None, None, None
						time.sleep(0.5)

				if res and not error_contract.is_ai_error(res):
					return res, current_uri, current_key

				if error_contract.is_server_busy_error(err_msg_lower):
					return res, current_uri, current_key

				keys_exhausted += 1
				if keys_exhausted < num_keys:
					GeminiHandler._working_key_idx = (GeminiHandler._working_key_idx + 1) % num_keys
					next_idx = GeminiHandler._working_key_idx
					log.info(
						f"Video task: Rotated to key index {next_idx} ({keys_exhausted}/{num_keys} exhausted)"
					)
					if report_callback:
						report_callback(
							_("Daily quota exhausted or retries failed. Rotating key and re-uploading..."),
						)
				else:
					log.error(f"Video task: All {num_keys} API keys exhausted.")
					if report_callback:
						# Translators: Message reported when all available API keys have reached their usage limits.
						report_callback(_("All API keys exhausted or server unavailable."))
					break

			except Exception as e:
				log.warning(f"Error under key {idx}: {_redact_key(e)}")
				keys_exhausted += 1
				GeminiHandler._working_key_idx = (GeminiHandler._working_key_idx + 1) % num_keys
				continue

		final_err = (
			res
			if (res and error_contract.is_ai_error(res))
			# Translators: Error message shown when all API keys run out of quota or fail.
			else ("ERROR:" + _("All API keys failed or daily quota exhausted."))
		)
		return final_err, None, None

	_cached_voice_records = None
	_cached_voice_mtime = None

	@staticmethod
	def format_voice_label(record):
		if isinstance(record, (list, tuple)):
			return f"{record[0]} - {record[1]}"
		vid = record.get("id", "")
		name = record.get("display_name") or vid
		meta = []
		if record.get("language_code"):
			meta.append(record["language_code"])
		if record.get("gender"):
			meta.append(record["gender"])
		if record.get("pitch"):
			meta.append(record["pitch"])
		label = f"{name} ({', '.join(meta)})" if meta else name
		if record.get("persona"):
			label = f"{label} - {record['persona']}"
		elif record.get("description"):
			label = f"{label} - {record['description']}"
		return label

	@staticmethod
	def get_voice_records():
		cache_file = getattr(vision_config, "GEMINI_VOICES_CACHE_FILE", "")
		if cache_file and os.path.exists(cache_file):
			try:
				mtime = os.path.getmtime(cache_file)
				if (
					GeminiHandler._cached_voice_records is not None
					and GeminiHandler._cached_voice_mtime == mtime
				):
					return GeminiHandler._cached_voice_records
				with open(cache_file, "r", encoding="utf-8") as f:
					data = json.load(f)
				if isinstance(data, list) and data:
					GeminiHandler._cached_voice_records = data
					GeminiHandler._cached_voice_mtime = mtime
					return data
			except Exception as e:
				log.warning(f"Failed to read Gemini voices cache: {e}")

		return [
			{
				"id": v[0],
				"display_name": v[0],
				"language_code": "",
				"accent": "",
				"gender": "",
				"pitch": "",
				"persona": v[1],
				"description": v[1],
			}
			for v in vision_config.GEMINI_VOICES
		]

	@staticmethod
	def get_voices():
		records = GeminiHandler.get_voice_records()
		if len(records) == len(vision_config.GEMINI_VOICES) and not records[0].get("language_code"):
			return vision_config.GEMINI_VOICES
		return [(r["id"], GeminiHandler.format_voice_label(r)) for r in records if r.get("id")]

	@staticmethod
	def fetch_voices(key=None):
		from ..core import AIHandler

		if not key:
			keys = GeminiHandler._get_api_keys(task="tts")
			if not keys:
				return None
			key = keys[0]

		base_url = re.sub(r"/(v1|v1beta|v1alpha)$", "", AIHandler.get_base_url("gemini").rstrip("/"), flags=re.IGNORECASE)
		opener = get_proxy_opener()
		voices = []
		page_token = None

		while True:
			raw_url = f"{base_url}/v1beta/voices?type=prebuilt&pageSize=500"
			if page_token:
				raw_url += f"&pageToken={parse.quote(page_token)}"
			url, headers = _apply_api_key(raw_url, key)
			req = request.Request(url, headers=headers)
			with opener.open(req, timeout=20) as resp:
				data = json.loads(resp.read().decode("utf-8"))
			for v in data.get("voices", []):
				vid = (v.get("id") or "").strip()
				if not vid:
					continue
				voices.append(
					{
						"id": vid,
						"display_name": (v.get("display_name") or v.get("displayName") or vid).strip(),
						"language_code": (v.get("language_code") or v.get("languageCode") or "").strip(),
						"accent": (v.get("accent") or "").strip(),
						"gender": (v.get("gender") or "").strip(),
						"pitch": (v.get("pitch") or "").strip(),
						"persona": (v.get("persona") or "").strip(),
						"description": (v.get("description") or "").strip(),
					}
				)
			page_token = data.get("next_page_token") or data.get("nextPageToken")
			if not page_token:
				break

		if voices:
			cache_file = getattr(vision_config, "GEMINI_VOICES_CACHE_FILE", "")
			if cache_file:
				os.makedirs(os.path.dirname(cache_file), exist_ok=True)
				tmp_path = cache_file + ".tmp"
				with open(tmp_path, "w", encoding="utf-8") as f:
					json.dump(voices, f, ensure_ascii=False)
				os.replace(tmp_path, cache_file)
				GeminiHandler._cached_voice_records = voices
				GeminiHandler._cached_voice_mtime = os.path.getmtime(cache_file)
		return voices
