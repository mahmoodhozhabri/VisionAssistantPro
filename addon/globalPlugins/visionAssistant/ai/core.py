# -*- coding: utf-8 -*-
import json
import logging
import ssl
import re
import time
from urllib import request, error

import config as _real_config


class _ConfigProxy:
	def __getattr__(self, name):
		import sys

		cfg = sys.modules.get("config")
		if cfg is not None and hasattr(cfg, name):
			return getattr(cfg, name)
		return getattr(_real_config, name)


nvda_config = _ConfigProxy()
import addonHandler

from .. import vision_config
from ..prompt_utils import get_prompt_text
from ..utils.error_contract import (
	is_ai_error,
	ai_error_message,
	is_server_busy_error,
)
from ..utils.system import is_gemini_provider

log = logging.getLogger(__name__)

addonHandler.initTranslation()

PROVIDERS = (
	"gemini",
	"openai",
	"claude",
	"openrouter",
	"deepseek",
	"mistral",
	"groq",
	"ollama",
	"qwen",
	"zhipu",
	"kimi",
	"siliconflow",
	"baichuan",
	"hunyuan",
	"minimax",
	"custom",
)

__all__ = [
	"AIHandler",
	"PROVIDERS",
	"provider_key_name",
	"provider_model_name",
	"is_ai_error",
	"ai_error_message",
	"is_server_busy_error",
]


def provider_key_name(provider):
	if provider == "gemini":
		return "api_key"
	if provider == "custom":
		return "custom_api_key"
	return f"{provider}_api_key"


def provider_model_name(provider):
	if provider == "gemini":
		return "model_name"
	return f"{provider}_model_name"


def _apply_gemma_thinking_patch(payload, url_or_model):
	model_name = ""
	if url_or_model:
		if "/models/" in url_or_model:
			try:
				model_name = url_or_model.split("/models/")[-1].split(":")[0].split("?")[0]
			except Exception:
				pass
		else:
			model_name = url_or_model

	if model_name and ("gemma-4" in model_name.lower() or "gemma4" in model_name.lower()):
		if "generationConfig" not in payload:
			payload["generationConfig"] = {}
		payload["generationConfig"]["thinkingConfig"] = {"thinkingLevel": "MINIMAL"}
	return payload


def _extract_text_from_parts(parts):
	if not parts:
		return ""
	text_parts = []
	for part in parts:
		if not isinstance(part, dict) or part.get("thought"):
			continue
		txt = part.get("text", "")
		if not txt and "audioTranscription" in part:
			at = part["audioTranscription"]
			txt = at.get("text", "") if isinstance(at, dict) else str(at)
		elif not txt and "audio_transcription" in part:
			at = part["audio_transcription"]
			txt = at.get("text", "") if isinstance(at, dict) else str(at)
		if txt:
			text_parts.append(txt)
	if text_parts:
		return "".join(text_parts)
	first = parts[0]
	if isinstance(first, dict):
		txt = first.get("text", "")
		if not txt and "audioTranscription" in first:
			at = first["audioTranscription"]
			txt = at.get("text", "") if isinstance(at, dict) else str(at)
		elif not txt and "audio_transcription" in first:
			at = first["audio_transcription"]
			txt = at.get("text", "") if isinstance(at, dict) else str(at)
		return txt
	return ""


class AIHandler:
	@staticmethod
	def is_tts_supported(provider=None):
		p = provider if provider else nvda_config.conf["VisionAssistant"]["active_provider"]
		return p in ["gemini", "openai", "openrouter", "minimax", "custom"]

	@staticmethod
	def _openrouter_tts_voices(tts_model=None):
		if tts_model is None:
			if nvda_config.conf["VisionAssistant"].get("advanced_model_routing", False):
				tts_model = nvda_config.conf["VisionAssistant"].get("openrouter_tts_model", "").strip()
			if not tts_model:
				tts_model = "google/gemini-3.8-flash-tts"
		raw = nvda_config.conf["VisionAssistant"].get("openrouter_tts_voices", "")
		if raw:
			try:
				v_map = json.loads(raw)
				if isinstance(v_map, dict):
					voices = v_map.get(tts_model)
					if isinstance(voices, list) and voices:
						return [(str(v), str(v)) for v in voices]
			except Exception:
				pass
		return None

	@staticmethod
	def get_voices(provider, model=None):
		if provider == "minimax":
			return MinimaxHandler.get_voices()
		if provider == "openrouter":
			or_voices = AIHandler._openrouter_tts_voices(model)
			if or_voices:
				return or_voices
			return vision_config.GEMINI_VOICES
		if provider == "gemini":
			from .providers.gemini import GeminiHandler

			return GeminiHandler.get_voices()
		if provider in ["openai", "custom"]:
			return vision_config.OPENAI_VOICES
		return []

	@staticmethod
	def _openrouter_modalities():
		raw = nvda_config.conf["VisionAssistant"].get("openrouter_model_modalities", "")
		if not raw:
			return {}
		try:
			parsed = json.loads(raw)
			return parsed if isinstance(parsed, dict) else {}
		except Exception:
			return {}

	@staticmethod
	def filter_models(provider, models_info, task="main"):
		t = (task or "main").lower()
		if t == "all":
			return list(models_info)
		if provider == "openrouter":
			if t == "tts":
				raw_tts = nvda_config.conf["VisionAssistant"].get("openrouter_tts_models_list", "")
				if raw_tts:
					tts_items = []
					for item in raw_tts.split(","):
						if "|" in item:
							m_id, m_name = item.split("|", 1)
							tts_items.append((m_id, m_name))
					if tts_items:
						return tts_items
			if t in ("ocr", "vision", "operator", "stt"):
				mod_map = AIHandler._openrouter_modalities()
				if mod_map:
					req_mod = "audio" if t == "stt" else "image"
					filtered = [
						(mid, mname)
						for mid, mname in models_info
						if (
							req_mod in (mod_map.get(mid) or [])
							or (req_mod == "image" and mid == "openrouter/free")
						)
						and (t != "stt" or not any(x in mid.lower() for x in ("lyria", "muse")))
					]
					if filtered:
						return filtered
		if provider != "gemini":
			if t != "main":
				return models_info
			filtered = []
			for mid_orig, mname_orig in models_info:
				mid = mid_orig.lower()
				mname = mname_orig.lower()
				if provider == "groq":
					excluded = ["whisper", "audio", "vision-preview", "embedding"]
					if any(x in mid or x in mname for x in excluded):
						continue
				elif provider == "openai":
					excluded = [
						"whisper",
						"tts",
						"dall-e",
						"embedding",
						"moderation",
						"audio",
						"realtime",
						"babbage",
					]
					if any(x in mid or x in mname for x in excluded):
						continue
				elif provider == "mistral":
					excluded = ["embed", "moderation"]
					if any(x in mid or x in mname for x in excluded):
						continue
				elif provider in (
					"openrouter",
					"claude",
					"deepseek",
					"ollama",
					"qwen",
					"zhipu",
					"kimi",
					"siliconflow",
					"baichuan",
					"hunyuan",
				):
					excluded = ["embedding", "moderation"]
					if any(x in mid or x in mname for x in excluded):
						continue
				filtered.append((mid_orig, mname_orig))
			return filtered

		if t in ("live", "live_translate"):
			filtered = []
			for mid_orig, mname_orig in models_info:
				mid = mid_orig.lower()
				mname = mname_orig.lower()
				if (
					("live" in mid or "native-audio" in mid or "native_audio" in mid)
					and "transcribe" not in mid
					and not any(x in mid or x in mname for x in ["robotic", "lyria", "genie"])
				):
					if t == "live" and ("translate" in mid or "translate" in mname):
						continue
					if t == "live_translate" and "translate" not in mid and "translate" not in mname:
						continue
					filtered.append((mid_orig, mname_orig))
			return filtered

		if t == "tts":
			filtered = []
			for mid_orig, mname_orig in models_info:
				mid = mid_orig.lower()
				mname = mname_orig.lower()
				if "tts" in mid and "live" not in mid:
					filtered.append((mid_orig, mname_orig))
			return filtered

		if t in ("live_dictation", "live_stt"):
			filtered = []
			for mid_orig, mname_orig in models_info:
				mid = mid_orig.lower()
				mname = mname_orig.lower()
				if ("transcribe" in mid or "transcribe" in mname) and ("live" in mid or "live" in mname):
					filtered.append((mid_orig, mname_orig))
			return filtered

		base_excluded = [
			"nano",
			"banana",
			"robotic",
			"vo3",
			"v03",
			"veo",
			"tts",
			"native",
			"audio",
			"image",
			"aqa",
			"lyria",
			"embedding",
			"bison",
			"gecko",
			"deep",
			"antigravity",
			"live",
			"omni",
			"video",
			"customtools",
			"transcribe",
			"decision",
			"genie",
		]

		if t == "stt":
			transcribe_models = []
			main_models = []
			for mid_orig, mname_orig in models_info:
				mid = mid_orig.lower()
				mname = mname_orig.lower()
				if "transcribe" in mid and "live" not in mid:
					transcribe_models.append((mid_orig, mname_orig))
				elif not any(x in mid or x in mname for x in (base_excluded + ["computer"])):
					main_models.append((mid_orig, mname_orig))
			return transcribe_models + main_models

		if t == "operator":
			filtered = []
			for mid_orig, mname_orig in models_info:
				mid = mid_orig.lower()
				mname = mname_orig.lower()
				if "computer" in mid and "preview" in mid:
					filtered.append((mid_orig, mname_orig))
				elif not any(x in mid or x in mname for x in (base_excluded + ["computer"])):
					filtered.append((mid_orig, mname_orig))
			return filtered

		if t == "video":
			filtered = []
			for mid_orig, mname_orig in models_info:
				mid = mid_orig.lower()
				mname = mname_orig.lower()
				if any(x in mid or x in mname for x in (base_excluded + ["computer", "gemma"])):
					continue
				filtered.append((mid_orig, mname_orig))
			return filtered

		filtered = []
		for mid_orig, mname_orig in models_info:
			mid = mid_orig.lower()
			mname = mname_orig.lower()
			if any(x in mid or x in mname for x in (base_excluded + ["computer"])):
				continue
			filtered.append((mid_orig, mname_orig))
		return filtered

	@staticmethod
	def is_gemini():
		return is_gemini_provider()

	@staticmethod
	def get_base_url(provider):
		if provider == "custom":
			return nvda_config.conf["VisionAssistant"].get("custom_api_url", "").strip().rstrip("/")

		proxy_url = ""
		try:
			from ..utils.media_capture import parse_proxy_settings

			p = parse_proxy_settings()
			if p and p.get("is_reverse"):
				proxy_url = f"{p['scheme']}://{p['host']}" + (f":{p['port']}" if p.get("port") else "")
		except Exception as e:
			log.warning(f"Proxy url parsing failed: {e}")

		if provider == "minimax":
			return (
				proxy_url.rstrip("/")
				if proxy_url
				else nvda_config.conf["VisionAssistant"]
				.get("minimax_api_host", "https://api.minimax.io/v1")
				.strip()
				or "https://api.minimax.io/v1"
			)
		default_url = vision_config.DEFAULT_API_URLS.get(provider, "")
		if default_url:
			return proxy_url.rstrip("/") if proxy_url else default_url
		return ""

	@staticmethod
	def get_endpoint(task_type, model_override=None):
		p = nvda_config.conf["VisionAssistant"].get("active_provider", "gemini")
		if not isinstance(p, str) or not p.strip():
			p = "gemini"
		adv = nvda_config.conf["VisionAssistant"].get("use_advanced_endpoints", False)
		base = AIHandler.get_base_url(p)

		model = model_override or ""
		if not model:
			if p == "custom":
				target_model_map = {
					"vision": "custom_ocr_model",
					"ocr": "custom_ocr_model",
					"stt": "custom_stt_model",
					"tts": "custom_tts_model",
					"operator": "custom_operator_model",
					"video": "custom_video_model",
				}
				if task_type in target_model_map:
					model = nvda_config.conf["VisionAssistant"].get(target_model_map[task_type], "").strip()

				if not model:
					model = nvda_config.conf["VisionAssistant"]["custom_model_name"].strip()

			if not model and nvda_config.conf["VisionAssistant"].get("advanced_model_routing", False):
				model = nvda_config.conf["VisionAssistant"].get(f"{p}_{task_type}_model", "").strip()
				if not model and task_type == "vision":
					model = nvda_config.conf["VisionAssistant"].get(f"{p}_ocr_model", "").strip()

			if not model:
				if task_type == "live" and AIHandler.is_gemini():
					from ..utils.media_capture import resolve_live_model

					model = resolve_live_model()
				else:
					m_key = provider_model_name(p)
					model = nvda_config.conf["VisionAssistant"].get(m_key, "")

		if task_type == "live" and AIHandler.is_gemini():
			from ..utils.media_capture import resolve_live_model

			if (
				not model
				or model.lower() in ("", "auto", "default")
				or ("live" not in model.lower() and "native" not in model.lower())
			):
				model = resolve_live_model()

		if task_type == "tts" and AIHandler.is_gemini():
			if "pro" in (model or "").lower():
				model = "gemini-2.5-pro-preview-tts"
			elif "tts" in (model or "").lower():
				pass
			else:
				model = "gemini-3.8-flash-tts"
		elif AIHandler.is_gemini() and (not model or model.lower() in ("", "auto", "default")):
			model = "gemini-flash-latest"

		if not base:
			base_map = vision_config.DEFAULT_API_URLS
			base = base_map.get(p, "")

		if p == "custom" and adv:
			target_map = {
				"models": "custom_models_url",
				"vision": "custom_ocr_url",
				"ocr": "custom_ocr_url",
				"stt": "custom_stt_url",
				"tts": "custom_tts_url",
				"operator": "custom_operator_url",
			}
			target_key = target_map.get(task_type)
			if target_key:
				target = nvda_config.conf["VisionAssistant"].get(target_key, "").strip()
				if target.lower().startswith("http"):
					return target

		base = base.rstrip("/")
		if AIHandler.is_gemini():
			if ":generateContent" in base or "/interactions" in base:
				return base
			clean_base = re.sub(r"/(v1|v1beta|v1alpha|v1beta2)$", "", base, flags=re.IGNORECASE)
			v_tag = "/v1beta"
			if task_type == "models":
				return f"{clean_base}{v_tag}/models"
			if task_type == "upload":
				return f"{clean_base}/upload{v_tag}/files"
			if task_type in ("tts", "video", "ocr"):
				return f"{clean_base}{v_tag}/models/{model}:generateContent"
			return f"{clean_base}{v_tag}/interactions"

		v1_base = base if re.search(r"/v\d+(?:/|$)", base.lower()) else f"{base}/v1"
		if task_type == "models":
			return f"{v1_base}/models"
		if task_type in ["chat", "vision", "ocr", "operator"]:
			return f"{v1_base}/chat/completions"
		if task_type == "upload":
			return f"{v1_base}/files"
		if task_type == "stt":
			return f"{v1_base}/audio/transcriptions"
		if task_type == "tts":
			return f"{v1_base}/audio/speech"
		if task_type == "tts_models":
			return f"{v1_base}/audio/speech/models"
		return v1_base

	@staticmethod
	def get_keys(provider):
		key_name = provider_key_name(provider)
		raw = nvda_config.conf["VisionAssistant"].get(key_name, "")
		return [k.strip() for k in str(raw).replace("\r\n", ",").replace("\n", ",").split(",") if k.strip()]

	@staticmethod
	def get_models(task="main"):
		p = nvda_config.conf["VisionAssistant"].get("active_provider", "gemini")
		if not isinstance(p, str) or not p.strip():
			p = "gemini"
		keys = AIHandler.get_keys(p)
		key = keys[0] if keys else ""

		custom_type = nvda_config.conf["VisionAssistant"].get("custom_api_type", "openai")
		is_gemini_logic = p == "gemini" or (p == "custom" and custom_type == "gemini")

		url = AIHandler.get_endpoint("models")

		if not url:
			return []

		api_key_headers = {}
		if is_gemini_logic:
			url += ("&" if "?" in url else "?") + "pageSize=1000"
		if key and "key=" not in url:
			if p == "gemini":
				api_key_headers["x-goog-api-key"] = key
			elif is_gemini_logic:
				url += ("&" if "?" in url else "?") + f"key={key}"

		try:
			ssl_context = ssl.create_default_context()
			from ..utils.media_capture import get_proxy_opener

			proxy_opener = get_proxy_opener(url)
			proxy_opener.add_handler(request.HTTPSHandler(context=ssl_context))

			req = request.Request(url, method="GET")
			req.add_header("User-Agent", "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36")
			req.add_header("Accept", "application/json")
			for header_name, header_value in api_key_headers.items():
				req.add_header(header_name, header_value)

			if not is_gemini_logic and key:
				req.add_header("Authorization", f"Bearer {key}")
			if p == "openrouter":
				req.add_header("HTTP-Referer", "https://github.com/mahmoodhozhabri/VisionAssistantPro")
				req.add_header("X-Title", "Vision Assistant Pro")

			with proxy_opener.open(req, timeout=15) as r:
				res_body = r.read().decode("utf-8")
				data = json.loads(res_body)
				models_info = []

				if "data" in data and isinstance(data["data"], list):
					modalities_map = {}
					for m in data["data"]:
						m_id = m.get("id")
						if m_id:
							models_info.append((m_id, m_id))
							if p == "openrouter":
								mods = (m.get("architecture") or {}).get("input_modalities")
								if isinstance(mods, list):
									modalities_map[m_id] = [str(x).lower() for x in mods]
					if p == "openrouter" and modalities_map:
						nvda_config.conf["VisionAssistant"]["openrouter_model_modalities"] = json.dumps(modalities_map)
					if p == "openrouter":
						try:
							tts_url = AIHandler.get_endpoint("tts_models")
							tts_req = request.Request(tts_url, method="GET")
							tts_req.add_header("User-Agent", "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36")
							tts_req.add_header("Accept", "application/json")
							tts_req.add_header("HTTP-Referer", "https://github.com/mahmoodhozhabri/VisionAssistantPro")
							tts_req.add_header("X-Title", "Vision Assistant Pro")
							if key:
								tts_req.add_header("Authorization", f"Bearer {key}")
							with proxy_opener.open(tts_req, timeout=15) as tr:
								tts_data = json.loads(tr.read().decode("utf-8"))
							tts_parts = []
							tts_voices_map = {}
							for tm in tts_data.get("data", []) or []:
								tm_id = tm.get("id")
								if tm_id:
									tm_name = str(tm.get("name") or tm_id).replace(",", " ").replace("|", "-")
									tts_parts.append(f"{str(tm_id).replace(',', ' ').replace('|', '-')}|{tm_name}")
									v_list = []
									for ep in tm.get("endpoints") or []:
										if not isinstance(ep, dict):
											continue
										for om in ep.get("output_modalities") or []:
											if not isinstance(om, dict):
												continue
											v_param = (om.get("supported_parameters") or {}).get("voice") or {}
											if v_param.get("type") == "enum" and isinstance(v_param.get("values"), list):
												for v in v_param["values"]:
													vs = str(v).strip()
													if vs and vs not in v_list:
														v_list.append(vs)
									if v_list:
										tts_voices_map[tm_id] = v_list
							if tts_parts:
								nvda_config.conf["VisionAssistant"]["openrouter_tts_models_list"] = ",".join(tts_parts)
							if tts_voices_map:
								nvda_config.conf["VisionAssistant"]["openrouter_tts_voices"] = json.dumps(tts_voices_map)
						except Exception as te:
							log.debug(f"Fetch OpenRouter TTS models failed: {te}")
				elif "models" in data and isinstance(data["models"], list):
					for m in data["models"]:
						full_name = m.get("name", "")
						m_id = full_name.split("/")[-1] if "/" in full_name else full_name
						if m_id:
							models_info.append((m_id, m.get("displayName", m_id)))
				elif isinstance(data, list):
					for m in data:
						m_id = m.get("id") or m.get("name")
						if m_id:
							models_info.append((m_id, m_id))

				return AIHandler.filter_models(p, models_info, task=task)
		except error.HTTPError as e:
			try:
				raw_err = e.read().decode("utf-8")
				err_json = json.loads(raw_err)
				err_val = err_json.get("error")
				if isinstance(err_val, dict):
					server_msg = err_val.get("message")
				else:
					server_msg = err_val or err_json.get("message")
				if server_msg:
					log.error(f"Fetch models failed for {p}: {server_msg}")
					return []
			except Exception as ex:
				log.warning(f"Fetch models JSON error parsing: {ex}")
			log.error(f"Fetch models failed for {p}: {e}")
			return []
		except Exception as e:
			log.error(f"Fetch models failed for {p}: {e}")
			return []

	@staticmethod
	def _sanitize_prompt_for_log(obj):
		if isinstance(obj, dict):
			clean = {}
			for k, v in obj.items():
				if k in ("inline_data", "inlineData") and isinstance(v, dict):
					mime = v.get("mime_type") or v.get("mimeType", "image")
					d_len = len(v.get("data", ""))
					clean[k] = {"mime_type": mime, "data": f"<base64 data, {d_len} chars>"}
				elif k == "data" and isinstance(v, str) and len(v) > 200:
					clean[k] = f"<base64 data, {len(v)} chars>"
				elif k in ("image_url", "imageUrl") and isinstance(v, dict):
					url = v.get("url", "")
					if isinstance(url, str) and url.startswith("data:") and ";base64," in url:
						clean[k] = {"url": f"<data_url, {len(url)} chars>"}
					else:
						clean[k] = v
				else:
					clean[k] = AIHandler._sanitize_prompt_for_log(v)
			return clean
		if isinstance(obj, list):
			return [AIHandler._sanitize_prompt_for_log(item) for item in obj]
		if isinstance(obj, tuple):
			return tuple(AIHandler._sanitize_prompt_for_log(item) for item in obj)
		if isinstance(obj, str):
			if len(obj) > 1000 and "base64," in obj:
				return re.sub(r'data:image/[^;]+;base64,[A-Za-z0-9+/=]{100,}', '<base64 image truncated>', obj)
			return obj
		return obj

	@staticmethod
	def call(prompt, attachments=None, json_mode=False, task="chat"):
		p_name = nvda_config.conf["VisionAssistant"].get("active_provider", "gemini")
		if not isinstance(p_name, str) or not p_name.strip():
			p_name = "gemini"
		endpoint = AIHandler.get_endpoint(task)
		att_count = len(attachments) if attachments else 0
		start_time = time.time()
		log.info(
			f"AI call started: provider={p_name}, task={task}, endpoint={endpoint}, prompt_len={len(prompt or '')}, attachments={att_count}",
		)
		log.debug(f"AI call PROMPT:\n{AIHandler._sanitize_prompt_for_log(prompt)}")

		if AIHandler.is_gemini():
			forced_key = None
			if attachments:
				for att in attachments:
					if isinstance(att, dict) and "file_uri" in att:
						forced_key = GeminiHandler._get_registered_key(att["file_uri"])
						if forced_key:
							break
			if forced_key:
				res = GeminiHandler._call_with_key(
					GeminiHandler._logic,
					forced_key,
					prompt,
					attachments,
					json_mode,
					task,
				)
			else:
				res = GeminiHandler._call_with_rotation(
					GeminiHandler._logic,
					prompt,
					attachments,
					json_mode,
					task,
					task=task,
				)
		else:
			res = OpenAIHandler.call(prompt, attachments, json_mode, task)

		elapsed_ms = int((time.time() - start_time) * 1000)
		if is_ai_error(res):
			log.warning(f"AI call error ({elapsed_ms} ms): {res}")
		else:
			log.info(f"AI call finished: {len(res) if res else 0} chars, {elapsed_ms} ms")
			log.debug(f"AI call RESPONSE:\n{res}")
		return res

	@staticmethod
	def ocr(img_or_pdf_base64, mime_type="image/jpeg"):
		p = nvda_config.conf["VisionAssistant"]["active_provider"]
		if p == "mistral":
			return MistralHandler.ocr(img_or_pdf_base64, mime_type)
		return AIHandler.call(
			get_prompt_text("ocr_image_extract"),
			attachments=[{"mime_type": mime_type, "data": img_or_pdf_base64}],
			task="ocr",
		)

	@staticmethod
	def _transcribe_helper(key, audio_att, url, model_name):
		return OpenAIHandler._transcribe_helper(key, audio_att, url, model_name)

	@staticmethod
	def generate_speech(text, voice_name, model_override=None):
		if not AIHandler.is_tts_supported():
			# Translators: Error message when TTS is not supported by the provider
			return "ERROR:" + _("TTS is not supported by this provider."), False

		p = nvda_config.conf["VisionAssistant"]["active_provider"]
		if AIHandler.is_gemini():
			return GeminiHandler.generate_speech(text, voice_name), True
		if p == "minimax":
			return MinimaxHandler.generate_speech(text, voice_name, model_override)
		return OpenAIHandler.generate_speech(text, voice_name, model_override)

	@staticmethod
	def upload_to_mistral_for_chat(file_path):
		return MistralHandler.upload_to_mistral_for_chat(file_path)

	@staticmethod
	def delete_mistral_file(file_id):
		return MistralHandler.delete_mistral_file(file_id)


from .providers.gemini import GeminiHandler
from .providers.openai import OpenAIHandler
from .providers.mistral import MistralHandler
from .providers.minimax import MinimaxHandler
