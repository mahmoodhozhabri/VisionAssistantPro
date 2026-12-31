# -*- coding: utf-8 -*-
import json
import logging
import core
import ui
import addonHandler
import config as nvda_config

from .. import vision_config
from ..ai.core import AIHandler, PROVIDERS, provider_key_name, provider_model_name

addonHandler.initTranslation()
log = logging.getLogger(__name__)

_TOGGLE_SETTINGS = {
	"Live Direct Output (No Window)": ("live_direct_output", False),
	"Visual CAPTCHA Solver": ("enable_visual_captcha_solver", True),
	"Image Description in OCR": ("describe_images_ocr", True),
	"Cache Extracted Document Text": ("cache_document_text", True),
	"Document Export Page Numbers": ("document_export_page_numbers", True),
	"Copy AI responses to clipboard": ("copy_to_clipboard", False),
	"Direct Output (No Chat Window)": ("skip_chat_dialog", False),
	"Clean Markdown in Chat": ("clean_markdown_chat", True),
	"Save Chats to History": ("save_chat_history", True),
	"Save Documents to History": ("save_document_history", True),
	"Smart Swap": ("smart_swap", True),
}

_LANGUAGE_SETTINGS = {
	"Source Language": ("source_language", vision_config.SOURCE_LIST),
	"Target Language": ("target_language", vision_config.TARGET_LIST),
	"AI Response Language": ("ai_response_language", vision_config.TARGET_LIST),
	"Dictation Language": ("dictation_language", vision_config.SOURCE_LIST),
}


_GEMINI_ONLY_CATEGORIES = frozenset(
	{
		"Video Model",
		"Live Model",
		"Live Direct Output (No Window)",
		"Live Translation Model",
		"Gemini Live Audio Output Device",
		"Live Dictation Model",
		"Live Dictation Mode",
	}
)

_TTS_CATEGORIES = frozenset({"TTS Voice", "TTS Model"})


def _quick_settings_categories():
	conf = nvda_config.conf["VisionAssistant"]
	p = conf.get("active_provider", "gemini") or "gemini"
	is_gemini_fn = getattr(AIHandler, "is_gemini", None)
	is_gemini = is_gemini_fn() if callable(is_gemini_fn) else (p == "gemini")
	is_tts_fn = getattr(AIHandler, "is_tts_supported", None)
	tts_supported = is_tts_fn(p) if callable(is_tts_fn) else (p in ("gemini", "openai", "openrouter", "minimax", "custom"))

	categories = [
		"AI Provider",
		"AI Model",
		"TTS Voice",
		"TTS Model",
		"STT Model",
		"OCR / Vision Model",
		"OCR Engine",
		"Operator / CAPTCHA Model",
		"Video Model",
		"Live Model",
		"Live Direct Output (No Window)",
		"Live Translation Model",
		"Gemini Live Audio Output Device",
		"Live Dictation Model",
		"Live Dictation Mode",
		"Source Language",
		"Target Language",
		"AI Response Language",
		"Dictation Language",
		"Visual CAPTCHA Solver",
		"Text CAPTCHA Method",
		"Image Description in OCR",
		"Cache Extracted Document Text",
		"Document Export Page Numbers",
		"Copy AI responses to clipboard",
		"Direct Output (No Chat Window)",
		"Clean Markdown in Chat",
		"Save Chats to History",
		"Save Documents to History",
		"Smart Swap",
	]
	return [
		c
		for c in categories
		if (is_gemini or c not in _GEMINI_ONLY_CATEGORIES)
		and (tts_supported or c not in _TTS_CATEGORIES)
	]


_MODEL_CATEGORY_TASKS = {
	"AI Model": "main",
	"OCR / Vision Model": "ocr",
	"STT Model": "stt",
	"TTS Model": "tts",
	"Operator / CAPTCHA Model": "operator",
	"Video Model": "video",
	"Live Model": "live",
	"Live Translation Model": "live_translate",
	"Live Dictation Model": "live_dictation",
}


def _model_conf_key(category, provider):
	if category == "AI Model":
		return provider_model_name(provider)
	if category == "Live Translation Model":
		return f"{provider}_live_translate_model"
	if category == "Live Dictation Model":
		return f"{provider}_live_dictation_model"
	return f"{provider}_{category.split(' ')[0].lower()}_model"


def _parse_models_list(raw):
	if not raw:
		return None
	try:
		return [m["id"] for m in json.loads(raw)]
	except Exception:
		return [part.split("|")[0] for part in raw.split(",") if "|" in part]


class QuickSettingsMixin:
	def _get_models_for_provider(self, p):
		conf = nvda_config.conf["VisionAssistant"]
		if p == "gemini":
			models = _parse_models_list(conf.get("gemini_models_list", ""))
			return models if models is not None else [m[1] for m in vision_config.MODELS]
		elif p == "minimax":
			return ["MiniMax-M3"]
		elif p in PROVIDERS:
			models = _parse_models_list(conf.get(f"{p}_models_list", ""))
			return models if models is not None else []
		return []

	def _get_quick_setting_value(self, c):
		conf = nvda_config.conf["VisionAssistant"]
		if c == "AI Provider":
			return conf["active_provider"].capitalize()
		elif c == "OCR Engine":
			cur = conf["ocr_engine"]
			for name, val in vision_config.OCR_ENGINES:
				if val == cur:
					return name
			return cur
		elif c == "TTS Voice":
			cur = conf["tts_voice"]
			p_name = conf.get("active_provider", "gemini")
			for vid, label in AIHandler.get_voices(p_name) or []:
				if vid == cur:
					return label if vid in label else f"{vid} - {label}"
			return cur
		elif c in _LANGUAGE_SETTINGS:
			return vision_config.get_lang_name(_LANGUAGE_SETTINGS[c][0])
		elif c in _TOGGLE_SETTINGS:
			key, default = _TOGGLE_SETTINGS[c]
			if conf.get(key, default):
				# Translators: Value representing the ON state for a toggle setting (e.g., in quick settings).
				return _("On")
			# Translators: Value representing the OFF state for a toggle setting (e.g., in quick settings).
			return _("Off")
		elif c == "Text CAPTCHA Method":
			return (
				_("Full Screen")
				if conf.get("captcha_mode", "navigator") == "fullscreen"
				else _("Navigator Object")
			)
		elif c == "Gemini Live Audio Output Device":
			cur_id = conf.get("live_output_device", "")
			devs = vision_config.get_audio_output_devices()
			for d_id, d_name in devs:
				if d_id == cur_id:
					return d_name
			return devs[0][1] if devs else _("Default")
		elif c == "Live Dictation Mode":
			cur = conf.get("live_dictation_mode", "")
			if not cur:
				cur = "ptt" if conf.get("live_dictation_push_to_talk", False) else "toggle"
			for val, name in vision_config.LIVE_DICTATION_MODE_CHOICES:
				if val == cur:
					return name
			return _("Toggle")

		p = conf["active_provider"]
		return conf.get(_model_conf_key(c, p), "")

	def _announce_current_quick_setting(self, value_only=False):
		cats = _quick_settings_categories()
		idx = getattr(self, "_quick_settings_idx", 0)
		c = cats[idx]
		# Translators: Value announced in quick settings when the setting has no value selected yet.
		val = self._get_quick_setting_value(c) or _("Default")
		if value_only:
			core.callLater(0, ui.message, val)
		else:
			# Translators: Announced when navigating to AI Model quick settings
			msg = _("{setting}, Current: {val}. Use left and right arrows to change.").format(
				setting=c,
				val=val,
			)
			core.callLater(0, ui.message, msg)

	def _change_quick_setting(self, direction):
		conf = nvda_config.conf["VisionAssistant"]
		cats = _quick_settings_categories()
		idx = getattr(self, "_quick_settings_idx", 0)
		c = cats[idx]

		if c == "AI Provider":
			providers = PROVIDERS
			cur = conf["active_provider"]
			try:
				i = providers.index(cur)
			except Exception:
				i = 0
			for _i in range(len(providers)):
				i = (i + direction) % len(providers)
				p = providers[i]
				if p == "custom":
					break
				k = provider_key_name(p)
				if conf.get(k, "").strip():
					break
			conf["active_provider"] = providers[i]
		elif c in _LANGUAGE_SETTINGS:
			key, lang_list = _LANGUAGE_SETTINGS[c]
			opts = [x[1] for x in lang_list]
			cur = conf.get(key, "auto")
			try:
				i = opts.index(cur)
			except Exception:
				i = 0
			i = (i + direction) % len(opts)
			conf[key] = opts[i]
		elif c == "OCR Engine":
			opts = [val for name, val in vision_config.OCR_ENGINES]
			cur = conf["ocr_engine"]
			try:
				i = opts.index(cur)
			except Exception:
				i = 0
			i = (i + direction) % len(opts)
			conf["ocr_engine"] = opts[i]
		elif c == "TTS Voice":
			p_name = conf.get("active_provider", "gemini")
			voices = AIHandler.get_voices(p_name)
			if not voices:
				voices = vision_config.OPENAI_VOICES if p_name in ("openai", "custom") else vision_config.GEMINI_VOICES
			opts = [v[0] for v in voices]
			unique_opts = list(dict.fromkeys(opts))
			cur = conf["tts_voice"]
			try:
				i = unique_opts.index(cur)
			except Exception:
				i = 0
			i = (i + direction) % len(unique_opts)
			conf["tts_voice"] = unique_opts[i]
		elif c in _TOGGLE_SETTINGS:
			key, default = _TOGGLE_SETTINGS[c]
			conf[key] = not conf.get(key, default)
		elif c == "Text CAPTCHA Method":
			mode = conf.get("captcha_mode", "navigator")
			conf["captcha_mode"] = "fullscreen" if mode == "navigator" else "navigator"
		elif c == "Gemini Live Audio Output Device":
			devs = vision_config.get_audio_output_devices()
			if devs:
				opts = [d[0] for d in devs]
				cur = conf.get("live_output_device", "")
				try:
					i = opts.index(cur)
				except Exception:
					i = 0
				i = (i + direction) % len(opts)
				new_dev = opts[i]
				conf["live_output_device"] = new_dev
				if getattr(self, "live_session", None):
					try:
						self.live_session.set_output_device(new_dev)
					except Exception as e:
						log.debug(f"Live device change via quick settings failed: {e}")
		elif c == "Live Dictation Mode":
			opts = [val for val, name in vision_config.LIVE_DICTATION_MODE_CHOICES]
			cur = conf.get("live_dictation_mode", "")
			if not cur:
				cur = "ptt" if conf.get("live_dictation_push_to_talk", False) else "toggle"
			try:
				i = opts.index(cur)
			except Exception:
				i = 0
			i = (i + direction) % len(opts)
			new_mode = opts[i]
			conf["live_dictation_mode"] = new_mode
			conf["live_dictation_push_to_talk"] = (new_mode == "ptt")
			try:
				self._refresh_live_dictation_gesture()
			except Exception as e:
				log.warning(f"Failed to refresh live dictation gesture: {e}")
		else:
			p = conf["active_provider"]
			raw_models = self._get_models_for_provider(p)
			task = _MODEL_CATEGORY_TASKS.get(c, "main")
			filtered = AIHandler.filter_models(p, [(m, m) for m in raw_models], task=task)
			models = [m[0] for m in filtered]
			if not models and not raw_models:
				core.callLater(
					0,
					ui.message,
					# Translators: Warning when models list is not fetched
					_("No models fetched for {provider}. Please update models list from settings.").format(
						provider=p.capitalize(),
					),
				)
				return
			if c != "AI Model":
				models.insert(0, "")
				conf["advanced_model_routing"] = True
			k = _model_conf_key(c, p)
			cur = conf.get(k, "")
			try:
				i = models.index(cur)
			except Exception:
				i = 0
			i = (i + direction) % len(models)
			conf[k] = models[i]

		self._announce_current_quick_setting(value_only=True)

	def script_layerDown(self, gesture):
		self._quick_settings_idx = (getattr(self, "_quick_settings_idx", 0) + 1) % len(
			_quick_settings_categories(),
		)
		self._announce_current_quick_setting()

	script_layerDown.keep_layer_alive = True

	def script_layerUp(self, gesture):
		self._quick_settings_idx = (getattr(self, "_quick_settings_idx", 0) - 1) % len(
			_quick_settings_categories(),
		)
		self._announce_current_quick_setting()

	script_layerUp.keep_layer_alive = True

	def script_layerRight(self, gesture):
		self._change_quick_setting(1)

	script_layerRight.keep_layer_alive = True

	def script_layerLeft(self, gesture):
		self._change_quick_setting(-1)

	script_layerLeft.keep_layer_alive = True
