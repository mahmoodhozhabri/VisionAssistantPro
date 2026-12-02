# -*- coding: UTF-8 -*-
from site_scons.site_tools.NVDATool.typings import AddonInfo, BrailleTables, SymbolDictionaries, SpeechDictionaries
from site_scons.site_tools.NVDATool.utils import _

addon_info = AddonInfo(
    addon_name="VisionAssistant",
    # Add-on summary/title, usually the user visible name of the add-on
    # Translators: Summary/title for this add-on
    # to be shown on installation and add-on information found in add-on store
    addon_summary=_("Vision Assistant Pro"),
# Add-on description
    # Translators: Long description to be shown for this add-on on add-on information from add-on store
    addon_description=_("""An advanced AI assistant for NVDA using Gemini models.
Command Layer: Press NVDA+Shift+V, then:
- Smart Translator (T) / Clipboard (Shift+T)
- Text Refiner (R)
- Describe Object (V) / Full Screen (O)
- Video Analysis (Shift+V)
- Local Video Recording (Control+V)
- Document Reader (D)
- File OCR (F)
- CAPTCHA Solver (C)
- Direct Chat (Shift+C)
- Media Transcription & Dubbing (M)
- Smart Dictation (S)
        - Voice Translation (Control+T)
- Announce Status (I)
- Label Object (L)
- Manage/Scan Labels (Shift+L)
- UI Explorer (E)
- AI Operator (Shift+A)
- Live Assistant (Control+L) / Live Operator (Control+A)
- Gemini API Key Manager (G)
- Check Update (U)
- Recall Last Result (Space)
- Commands Help (H)
- Open Settings (Alt+S)
- Report Quota Exhausted Keys (Alt+Q)
- Report Advanced Routing (Alt+M)
- Quick Settings (Up/Down/Left/Right)"""),
    addon_version="2026.12.03",
    # Brief changelog for this version
    # Translators: what's new content for the add-on version to be shown in the add-on store
    addon_changelog=_("""## Changes for 2026.12.03

*   **Dialogue Subtitles Generation (SRT)**: In addition to audio descriptions, you can now generate clean dialogue subtitles in SRT format from any video. The AI transcribes spoken conversations with accurate timestamps without visual scene descriptions, supports optional translation into your chosen language, and saves with the same name as your video so players like VLC load them automatically.
*   **Live Audio Book Player in Document Reader**: The Document Reader now features real-time streaming audio playback powered by Gemini Live TTS! Press **Alt+P** (`Play with Gemini Live`) to start listening to your book or document page-by-page with near-zero latency. Press **Alt+P** again to Pause or Resume, and **Alt+X** to Stop. Pages advance automatically and silently in sync with the audio, and your exact reading position is saved to history so you can resume anytime. If you switch your audio output device (via Quick Settings `NVDA+Shift+V` or Settings) while playing or paused, playback smoothly redirects to the new device on the fly.
*   **Live Dictation with Gemini Streaming STT**: Added real-time speech dictation powered by Gemini's native live transcribe model. Supports continuous voice dictation with both **Toggle** and **Push to Talk** modes and configurable shortcut gestures.
*   **Dedicated Dictation Language in Translation Settings**: You can now configure your dictation language independently in the **Translation Languages** settings tab (or via Quick Settings) without affecting your general translation source language.
*   **Redesigned Audio Generation with Custom Page Range**: The **Generate Audio** feature (`Alt+G`) in the Document Reader has been completely redesigned! In multi-page documents, you can now choose between generating audio for the **Current Page**, **All Pages**, or specify a custom **Page Range** with smart defaults (automatically pre-filling the current page in "From" and the final page in "To"). For single-page documents, the selection menu is automatically bypassed, taking you straight to the save dialog.
*   **Rename Entries in History & Recent Documents**: You can now rename any entry in the **History** dialog (`Control+H`) and **Recent Documents** list (`D`)! Press **F2** (or click the new **Rename** button) on any item in the list to give it a custom, meaningful title. Custom titles are stored permanently and preserved even when reopening, re-scanning, or continuing your reading.
*   **Welcome & Quick Start Onboarding Dialog**: For new users installing the add-on without configured API keys, Vision Assistant Pro now greets you with an accessible **Welcome & Quick Start** dialog on your first launch after restarting NVDA! It introduces the Command Layer Master Key (`NVDA + Shift + V`), summarizes essential capabilities (such as multi-page OCR, video audio description, live voice assistant, and AI operator), and provides direct one-click buttons to automatically generate a free Gemini API key, open Settings, or view Shortcuts Help. It automatically saves its completion status in the configuration so it never interrupts subsequent restarts, completely replacing the old disruptive installation prompt.
*   **Fixed AI Operator Clicking Accuracy on Scaled Displays**: Resolved an issue where computer control actions could miss their target or click in the wrong position when Windows display scaling was set higher than 100%. Full-screen captures now maintain exact screen proportions across all display scaling settings.
*   **Screen Capture with Active Screen Curtain via WGC**: Integrated Windows Graphics Capture (WGC) for NVDA 2026.3 and later on Windows 10 and 11. Full screen, active window, and object vision captures now capture screen content cleanly even when NVDA's Screen Curtain is active, without requiring users to disable the curtain.
*   **Phone Camera (Wi-Fi) Video Source**: Use your smartphone as a wireless camera for Live Assistant and Ambient Observer over local Wi-Fi without installing extra apps. Simply open the displayed link in your phone's browser to stream video live to NVDA, switch between front and rear cameras, and toggle the flashlight directly on your phone.
*   **Audio Ducking in Ambient Observer**: Added optional background audio ducking for Translator and Screen Watcher modes. Automatically ducks volume across active Windows applications while the model is speaking, smoothly restoring original volume when explanation completes."""),

    addon_author="Mahmood Hozhabri",
    addon_url="https://github.com/mahmoodhozhabri/VisionAssistantPro",
    addon_sourceURL="https://github.com/mahmoodhozhabri/VisionAssistantPro",
    addon_docFileName="readme.html",
    addon_minimumNVDAVersion="2025.1",
    addon_lastTestedNVDAVersion="2026.3",
    addon_updateChannel="beta",
    addon_license="GPL-2.0",
    addon_licenseURL="https://www.gnu.org/licenses/gpl-2.0.html",
)

pythonSources: list[str] = [
    "addon/globalPlugins/visionAssistant/*.py",
    "addon/globalPlugins/visionAssistant/ai/*.py",
    "addon/globalPlugins/visionAssistant/ai/providers/*.py",
    "addon/globalPlugins/visionAssistant/dialogs/*.py",
    "addon/globalPlugins/visionAssistant/features/*.py",
    "addon/globalPlugins/visionAssistant/utils/*.py",
]
i18nSources = pythonSources + ["buildVars.py"]
excludedFiles: list[str] = []

baseLanguage: str = "en"

markdownExtensions: list[str] = [
    "markdown.extensions.tables",
    "markdown.extensions.toc",
    "markdown.extensions.nl2br",
    "markdown.extensions.extra",
]

brailleTables: BrailleTables = {}
symbolDictionaries: SymbolDictionaries = {}
speechDictionaries: SpeechDictionaries = {}
