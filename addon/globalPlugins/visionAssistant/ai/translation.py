# -*- coding: utf-8 -*-
import json
import logging
from urllib import request
from urllib.parse import quote
from ..utils.media_capture import get_proxy_opener

log = logging.getLogger(__name__)


# Keep each request URL well below the length servers accept. Non-Latin text
# grows up to nine times when percent-encoded, so measure the encoded size.
_MAX_ENCODED_CHUNK = 5000


def _split_for_url(text, limit=_MAX_ENCODED_CHUNK):
	chunks = []
	current = ""
	for line in text.splitlines(keepends=True):
		while len(quote(line)) > limit:
			# A single very long line: cut it at the last space that fits.
			cut = len(line)
			while cut > 1 and len(quote(line[:cut])) > limit:
				cut = cut * 3 // 4
			space = line.rfind(" ", 0, cut)
			if space > 0:
				cut = space + 1
			if current:
				chunks.append(current)
				current = ""
			chunks.append(line[:cut])
			line = line[cut:]
		if current and len(quote(current + line)) > limit:
			chunks.append(current)
			current = ""
		current += line
	if current:
		chunks.append(current)
	return chunks


class GoogleTranslator:
	@staticmethod
	def _translate_chunk(text, target_lang):
		url = f"https://translate.googleapis.com/translate_a/single?client=gtx&sl=auto&tl={target_lang}&dt=t&q={quote(text)}"
		opener = get_proxy_opener()
		req = request.Request(url)
		with opener.open(req, timeout=15) as r:
			res = json.loads(r.read().decode("utf-8"))
		if res and isinstance(res, list) and res[0]:
			return "".join(sentence[0] for sentence in res[0] if sentence[0])
		return text

	@staticmethod
	def translate(text, target_lang):
		if not text or not text.strip():
			return text
		parts = []
		for chunk in _split_for_url(text):
			if not chunk.strip():
				parts.append(chunk)
				continue
			try:
				translated = GoogleTranslator._translate_chunk(chunk, target_lang)
			except Exception as e:
				log.error(f"GoogleTranslator failed, keeping this part untranslated: {e}")
				translated = chunk
			# The service drops the line break that ends a chunk; restore it.
			if chunk.endswith("\n") and not translated.endswith("\n"):
				translated += "\n"
			parts.append(translated)
		return "".join(parts).strip()
