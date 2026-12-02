# -*- coding: utf-8 -*-
import core
import ui


plugin_instance = None
_last_cancel_id = 0


def speak_status(msg, cancel=False):
	global _last_cancel_id
	if cancel:
		_last_cancel_id += 1
		my_id = _last_cancel_id

		def _speak():
			if my_id != _last_cancel_id:
				return
			try:
				import speech

				speech.cancelSpeech()
			except Exception:
				pass
			ui.message(msg)

		core.callLater(0, _speak)
	else:

		def _speak():
			ui.message(msg)

		core.callLater(0, _speak)
