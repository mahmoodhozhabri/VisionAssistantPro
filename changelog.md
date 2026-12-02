## Changes for 2026.12.03

_Released on December 3 — marking the anniversary of Vision Assistant Pro and the International Day of Persons with Disabilities._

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
*   **Audio Ducking in Ambient Observer**: Added optional background audio ducking for Translator and Screen Watcher modes. Automatically ducks volume across active Windows applications while the model is speaking, smoothly restoring original volume when explanation completes.
*   **Video Output for Standard Audio Description (MP4/MKV)**: When generating synced narration for a local video in Standard AD mode, you can now export directly as an **MP4** or **MKV** video file (in addition to MP3) with the mixed audio description track muxed onto the original video stream without re-encoding.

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
