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
    addon_version="2027.01.01",
    # Brief changelog for this version
    # Translators: what's new content for the add-on version to be shown in the add-on store
    addon_changelog=_("""## Changes for 2027.01.01

*   **Extended Gemini Voice Library**: Added support for fetching and caching Gemini's prebuilt voice library (over 2,150 voices across 53 languages) with language and keyword filtering in Document settings, and integrated it across Live Assistant, Live Document Reader, Document Reader, Media Narration, and Quick Settings.
*   **Send Screenshot to Chat (`Shift+O`)**: Added `Shift+O` in the Command Layer (`NVDA+Shift+V`) to capture the current screen and attach it to the active or recalled chat (including Custom Prompts)—automatically sending the editable **Chat Screenshot Follow-up** prompt and respecting **Direct Output (No Chat Window)**—or start a new chat with the screenshot attached if none exists. (Moved **Ambient Observer** from `Shift+O` to `Control+O`.)
*   **Clipboard Image Paste in Chat (`Ctrl+V`)**: Pressing `Ctrl+V` in the chat input box now attaches clipboard bitmaps or copied image files directly to your message.
*   **Image Downscaling for Local Custom AI**: Added a setting under Custom provider options (enabled by default for `localhost` / `127.0.0.1` endpoints) to downscale images to a selectable maximum resolution (`1024px` to `432px`) across vision, custom prompts, CAPTCHA, and chat requests.
*   **Updated Live & Dictation Default Models (`gemini-live-1`, `gemini-live-duplex-1`, `gemini-transcribe-live-1`)**: Updated the default Live model to `gemini-live-1` and default Live Dictation model to `gemini-transcribe-live-1`, and added Live Interactions API support (with key rotation) for `gemini-live-duplex-1` full-duplex audio and video sessions.
*   **Live Translation Model Routing**: Added a **Live Translation Model** selector to **Advanced Model Routing** and **Quick Settings** for configuring the model used in live voice translation and Ambient Observer audio translation.
*   **Searchable PDF Export in Document Reader**: Added **PDF File (`*.pdf`)** as an export format in the Document Reader and Live Document Reader save dialogs, generating clean, searchable text-based PDFs from the recognized Markdown content.
*   **Expanded AI Providers (OpenRouter, Claude, DeepSeek, Ollama Cloud, Qwen, Zhipu AI, Kimi, SiliconFlow, Baichuan, Hunyuan)**: Added 10 new OpenAI-compatible AI providers—including OpenRouter with native PDF (`type: "file"`) and audio (`input_audio`) support—along with smart Quick Settings filtering for non-Gemini providers and non-blocking model list loading."""),

    addon_author="Mahmood Hozhabri",
    addon_url="https://github.com/mahmoodhozhabri/VisionAssistantPro",
    addon_sourceURL="https://github.com/mahmoodhozhabri/VisionAssistantPro",
    addon_docFileName="readme.html",
    addon_minimumNVDAVersion="2025.1",
    addon_lastTestedNVDAVersion="2026.3",
    addon_updateChannel=None,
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
