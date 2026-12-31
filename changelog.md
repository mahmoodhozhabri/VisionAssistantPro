## Changes for 2027.01.01

*   **Extended Gemini Voice Library**: Added support for fetching and caching Gemini's prebuilt voice library (over 2,150 voices across 53 languages) with language and keyword filtering in Document settings, and integrated it across Live Assistant, Live Document Reader, Document Reader, Media Narration, and Quick Settings.
*   **Send Screenshot to Chat (`Shift+O`)**: Added `Shift+O` in the Command Layer (`NVDA+Shift+V`) to capture the current screen and attach it to the active or recalled chat (including Custom Prompts)—automatically sending the editable **Chat Screenshot Follow-up** prompt and respecting **Direct Output (No Chat Window)**—or start a new chat with the screenshot attached if none exists. (Moved **Ambient Observer** from `Shift+O` to `Control+O`.)
*   **Clipboard Image Paste in Chat (`Ctrl+V`)**: Pressing `Ctrl+V` in the chat input box now attaches clipboard bitmaps or copied image files directly to your message.
*   **Image Downscaling for Local Custom AI**: Added a setting under Custom provider options (enabled by default for `localhost` / `127.0.0.1` endpoints) to downscale images to a selectable maximum resolution (`1024px` to `432px`) across vision, custom prompts, CAPTCHA, and chat requests.
*   **Updated Live & Dictation Default Models (`gemini-live-1`, `gemini-live-duplex-1`, `gemini-transcribe-live-1`)**: Updated the default Live model to `gemini-live-1` and default Live Dictation model to `gemini-transcribe-live-1`, and added Live Interactions API support (with key rotation) for `gemini-live-duplex-1` full-duplex audio and video sessions.
*   **Live Translation Model Routing**: Added a **Live Translation Model** selector to **Advanced Model Routing** and **Quick Settings** for configuring the model used in live voice translation and Ambient Observer audio translation.
*   **Searchable PDF Export in Document Reader**: Added **PDF File (`*.pdf`)** as an export format in the Document Reader and Live Document Reader save dialogs, generating clean, searchable text-based PDFs from the recognized Markdown content.
*   **Expanded AI Providers (OpenRouter, Claude, DeepSeek, Ollama Cloud, Qwen, Zhipu AI, Kimi, SiliconFlow, Baichuan, Hunyuan)**: Added 10 new OpenAI-compatible AI providers—including OpenRouter with native PDF (`type: "file"`) and audio (`input_audio`) support—along with smart Quick Settings filtering for non-Gemini providers and non-blocking model list loading.

---
### Support the Future of Vision Assistant Pro

Vision Assistant Pro is a project born from a personal vision to bridge the gap between AI and true accessibility. The initial concept and many of the features you enjoy were created to solve real challenges and provide a new level of digital independence.

Ensuring this tool remains fast, stable, and constantly evolving is a continuous creative journey. Due to regional banking restrictions, automated payment buttons cannot be embedded directly. However, donations can be arranged through several convenient ways (in order of preference):

1. **PayPal or Bank Transfer (IBAN / SEPA) [Most Preferred]:**
   If you wish to donate via PayPal or direct bank transfer, please email: `visionassistantpro@proton.me`. Transfer details will gladly be provided.

2. **Cryptocurrency:**
   * **Gram (TON):** `UQDoOOOoDYPP8eqWXVsjVyYzulY72JLZK1grPS_O2DbgVNsc`
   * **TRON (TRX / USDT):** `TBCEdrBaYfUKKW8ZXjHxUuHrijFjWcNBsi`

3. **Vouchers & Gift Cards:**
   * **Rewarble Voucher (Worldwide):** Purchase via [Rewarble](https://rewarble.com) and email the voucher code to `visionassistantpro@proton.me`.

Thank you for being part of this mission!
