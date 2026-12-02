# -*- coding: utf-8 -*-
import wx
import addonHandler
from ..vision_config import ADDON_NAME

addonHandler.initTranslation()


class WelcomeDialog(wx.Dialog):
	def __init__(self, parent, on_get_gemini_key=None, on_open_settings=None, on_open_help=None):
		# Translators: Title of the welcome dialog shown on first run.
		title = _("Welcome to {name}").format(name=ADDON_NAME)
		super().__init__(parent, title=title, size=(580, 420), style=wx.DEFAULT_DIALOG_STYLE | wx.RESIZE_BORDER)
		self.Centre()

		self.on_get_gemini_key = on_get_gemini_key
		self.on_open_settings = on_open_settings
		self.on_open_help = on_open_help

		panel = wx.Panel(self)
		main_sizer = wx.BoxSizer(wx.VERTICAL)

		# Translators: Label for the message text box in the welcome dialog.
		self.lbl_message = wx.StaticText(panel, label=_("&Message"))
		main_sizer.Add(self.lbl_message, 0, wx.LEFT | wx.RIGHT | wx.TOP, 15)

		message = _(
			# Translators: Welcome message shown to users on their first launch of the add-on.
			"Welcome to {name}!\n"
			"{name} acts as a bridge between modern artificial intelligence and NVDA, bringing advanced visual recognition, reading, and autonomous assistance to your screen reader.\n"
			"What you can do:\n"
			"• Document & Image OCR: Extract text from multi-page PDFs, images, and scanned books, with real-time audiobook playback.\n"
			"• Screen & Object Vision: Detailed descriptions of photos, active windows, and on-screen elements.\n"
			"• Video Analysis & Audio Description: Scene descriptions and synchronized narration scripts for local and online videos.\n"
			"• AI Operator & UI Explorer: Control your computer and click inaccessible interface elements with natural language.\n"
			"• Live Voice Assistant: Real-time bidirectional voice conversation with screen and webcam awareness.\n"
			"• Translation & Dictation: Multilingual smart translation, text refinement, and speech-to-text typing.\n"
			"• ...and many more capabilities.\n"
			"How to use: Press NVDA + Shift + V (the Master Key), then press a command letter (such as D for Document Reader or H for Help).\n"
			"To begin, an API key is required to power the AI features. Google Gemini provides a generous free tier.\n"
			"With our built-in manager, your Gemini key is created and configured automatically with a single sign-in.\n"
			"Select \"Get a Gemini API Key\" below to activate the add-on, or open Settings to configure another provider."
		).format(name=ADDON_NAME)

		self.txt_message = wx.TextCtrl(
			panel,
			value=message,
			style=wx.TE_MULTILINE | wx.TE_READONLY | wx.TE_RICH2,
		)
		main_sizer.Add(self.txt_message, 1, wx.EXPAND | wx.LEFT | wx.RIGHT | wx.BOTTOM, 15)

		btn_sizer = wx.WrapSizer(wx.HORIZONTAL)

		# Translators: Button in the welcome dialog to launch automatic Gemini API key setup via browser.
		self.btn_gemini = wx.Button(panel, label=_("&Get a Gemini API Key..."))
		self.btn_gemini.Bind(wx.EVT_BUTTON, self._on_gemini)
		btn_sizer.Add(self.btn_gemini, 0, wx.ALL, 5)

		# Translators: Button in the welcome dialog to open add-on settings.
		self.btn_settings = wx.Button(panel, label=_("&Settings..."))
		self.btn_settings.Bind(wx.EVT_BUTTON, self._on_settings)
		btn_sizer.Add(self.btn_settings, 0, wx.ALL, 5)

		# Translators: Button in the welcome dialog to view commands help.
		self.btn_help = wx.Button(panel, label=_("Commands &Help..."))
		self.btn_help.Bind(wx.EVT_BUTTON, self._on_help)
		btn_sizer.Add(self.btn_help, 0, wx.ALL, 5)

		# Translators: Button in the welcome dialog to close the dialog.
		self.btn_close = wx.Button(panel, wx.ID_CANCEL, label=_("&Close"))
		self.btn_close.Bind(wx.EVT_BUTTON, self._on_close)
		btn_sizer.Add(self.btn_close, 0, wx.ALL, 5)

		main_sizer.Add(btn_sizer, 0, wx.ALIGN_RIGHT | wx.LEFT | wx.RIGHT | wx.BOTTOM, 10)
		panel.SetSizer(main_sizer)

		self.btn_gemini.SetDefault()
		self.txt_message.SetFocus()
		wx.CallAfter(self.txt_message.SetFocus)

		self.Bind(wx.EVT_CHAR_HOOK, self._on_key)

	def _on_key(self, event):
		if event.GetKeyCode() == wx.WXK_ESCAPE:
			self.Close()
		else:
			event.Skip()

	def _on_gemini(self, event):
		self.EndModal(wx.ID_OK)
		if self.on_get_gemini_key:
			wx.CallAfter(self.on_get_gemini_key)

	def _on_settings(self, event):
		self.EndModal(wx.ID_OK)
		if self.on_open_settings:
			wx.CallAfter(self.on_open_settings)

	def _on_help(self, event):
		self.EndModal(wx.ID_OK)
		if self.on_open_help:
			wx.CallAfter(self.on_open_help)

	def _on_close(self, event):
		self.EndModal(wx.ID_CANCEL)
