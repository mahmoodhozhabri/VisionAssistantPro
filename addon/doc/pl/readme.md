# Pomoc Vision Assistant Pro

<!-- DOWNLOAD_COUNT_START --> Total Downloads: 86,051 <!-- DOWNLOAD_COUNT_END -->

**Vision Assistant Pro** to wielomodalny asystent AI dla NVDA. Korzysta z silników AI, żeby odczytywać ekran, tłumaczyć, zapisywać mowę i analizować dokumenty.

_Dodatek trafił do społeczności z okazji Międzynarodowego Dnia Osób z Niepełnosprawnościami._

## 1. Setup & Configuration

When installing Vision Assistant Pro for the first time without configured API keys, an accessible **Welcome & Quick Start** dialog automatically greets you on your first launch after restarting NVDA. It introduces the Command Layer (`NVDA + Shift + V`) and allows you to create a free Gemini API key with a single click, open Settings, or browse Shortcuts Help.

To configure settings anytime later, go to **NVDA Menu > Preferences > Settings > Vision Assistant Pro**. The settings dialog is organized into 9 accessible tabs: **Connection**, **Live Assistant**, **AI Behavior**, **Translation Languages**, **Document Reader**, **Video**, **CAPTCHA**, **Prompts**, and **Advanced**.

### 1.1 Connection Tab

- **Provider:** Select your preferred AI service. Supported providers include **Google Gemini**, **OpenAI**, **Mistral**, **Groq**, **MiniMax**, and **Custom** (OpenAI-compatible servers like Ollama, LM Studio, Jan.ai, or KoboldCPP).
- **API Key:** Enter single or multiple API keys (separated by commas or newlines) for automatic rotation.
- **Fetch Models:** Press this button after entering your API key to download the latest available model list from the provider.
- **AI Model:** Select the main model used for general chat and analysis.
- **Advanced Model Routing (Task-specific):** Optionally select dedicated models from dropdowns for OCR, STT, TTS, AI Operator, Video, and Live Assistant tasks. For Gemini, models are dynamically categorized by capability without clutter.
- **Custom Provider Settings:** Configure local or custom endpoints. Includes **Setup Local AI** (one-click setup for Ollama, LM Studio, Jan.ai, or KoboldCPP) and **Advanced Endpoint Configuration**.
- **Proxy Configuration:** Full support for tunneling and endpoint redirection across the entire add-on (including the Live Assistant, Ambient Observer, and TTS). Enter your **Proxy URL** and select your **Proxy Mode**:
  - **Auto-detect:** Automatically detects whether the URL is a forward proxy or reverse proxy.
  - **SOCKS5 Proxy:** Forces forward tunneling via SOCKS5 with RFC 1929 username/password authentication and domain name resolution.
  - **HTTP Proxy:** Forces forward tunneling via an HTTP proxy with Basic authentication.
  - **Reverse Proxy:** Direct endpoint replacement for custom AI gateways and self-hosted mirrors (credentials are disabled in this mode).
- **Test Proxy Connection:** A non-blocking button that tests connectivity and measures server latency in milliseconds (spoken via NVDA).
- **Connection & Output Options:** Configure startup update checks, Clean Markdown in Chat, Copy AI responses to clipboard, and Direct Output (No Chat Window).
- **Save Chats to History:** Keep your chat conversations in the History list.

### 1.2 Live Assistant Tab

- **Live Assistant: Direct Output (No Window):** Start the Live Assistant without its conversation window; open it later with the Recall Last Result key (`Space`).
- **Push to Talk:** Toggle push-to-talk mode. When enabled, your microphone only sends audio while you hold the assigned key.
- **Push to Talk Key:** Press the keys to record the shortcut (for example `F12` or `Ctrl+F12`) — you can even assign a lone modifier like `Left Ctrl`. Hold the key to speak and release it to finish; a short beep confirms each press and release.
- **Live Dictation Mode:** Select between **Toggle** (press shortcut to start, press again to stop and type) and **Push to Talk** (hold to record, release to transcribe and type).
- **Live Dictation Key:** Record an optional dedicated shortcut key for Live Dictation.
- **Enable Phone Camera (Wi-Fi):** Użyj swojego smartfona jako bezprzewodowej kamery dla Asystenta głosowego i Obserwatora otoczenia przez lokalną sieć Wi-Fi bez instalowania dodatkowych aplikacji. Wyświetla bezpośredni link do otwarcia w przeglądarce telefonu z opcjami skopiowania linku lub eksportu certyfikatu.
- **Audio Ducking (Ambient Observer):** Automatycznie przycisza dźwięki aplikacji w tle, gdy model mówi w trybach Tłumacza lub Monitora ekranu, płynnie przywracając oryginalną głośność po zakończeniu.

Note: This tab appears only when **Google Gemini** (or a Gemini-compatible Custom provider) is your active provider.

### 1.3 AI Behavior Tab

- **Creativity (Temperature):** Controls AI randomness and creativity (from 0.0 to 2.0). Lower values produce more deterministic and accurate translation/OCR results.

### 1.4 Translation Languages Tab

- **Source Language:** Select your default input language.
- **Target Language:** Select your primary target translation language.
- **AI Response Language:** Select the language for general AI responses.
- **Dictation Language:** Select the language for voice dictation independently of your translation source language.
- **Smart Swap:** Automatically swaps source and target languages based on detected input.

### 1.5 Document Reader Tab

- **OCR Engine:** Choose between **Chrome (Fast)** for quick results or **AI (Advanced)** for superior layout preservation.
- **OCR Batch Size:** Specify pages per request (set to 0 for single-request processing).
- **Describe Images Inline:** Toggle inline image descriptions during document text extraction.
- **Export Page Numbers:** Toggle page numbers and separators in multi-page document outputs.
- **TTS Voice:** Select default voice style for audio generation.
- **Save Documents to History:** Keep opened documents in the History list; cached OCR text and resume data are still saved.

### 1.6 Video Tab

- **Video Chunk Size:** Segment duration in minutes for Audio Description generation (set to 0 to process whole file).
- **Add Character List:** Option to add character dictionary as the first subtitle entry.
- **Add AI Disclaimer:** Option to insert an AI disclaimer at the beginning of video SRT subtitles.
- **Character Dictionary & Series Management:** Add, edit, import, or manage character names, physical descriptions, and roles per series — the AI automatically matches discovered characters to your dictionary and merges new ones as you analyze more episodes. Your manual notes are always preserved with priority over AI updates, while physical descriptions stay up-to-date across episodes.

### 1.7 CAPTCHA Tab

- **Enable Visual CAPTCHA Solver:** Toggle automated visual challenge solving (hCaptcha, reCAPTCHA).
- **Text CAPTCHA Method:** Choose between capturing the **Navigator Object** or **Full Screen**.

### 1.8 Prompts Tab

- **Manage Prompts:** Opens a dedicated dialog to customize default system prompts or create, edit, reorder, and preview custom user-defined prompts with dynamic variables (e.g., `[selection]`, `[screen_fg_obj]`, `[currentURL]`, `[text]`).
- **Custom Prompt Shortcuts:** Assign a dedicated shortcut key to any custom prompt right in the Prompt Manager. Press the keys to record them — single keys run inside the Command Layer (and globally as `NVDA + Shift + key`), while combinations like `Control + Shift + 1` run globally on their own.
- **Per-Prompt Feedback Behavior:** Choose how each prompt outputs its result individually (Global setting, Copy to clipboard, Direct Output / NVDA message, Copy to clipboard + Direct Output, or Chat window).

### 1.9 Advanced Tab & Global Logging

Navigate to the **Advanced** tab to configure global add-on logging:

- **Enable dedicated log file:** Toggles logging of all operational events, API traffic, and errors across all add-on modules into a separate file (`vision_assistant.log`).
- **Log Level:** Select verbosity between **Debug (All Details)**, **Info (General Information)**, **Warning (Warnings Only)**, and **Error (Errors Only)**.
- **Keep Logs For:** Set automatic retention periods to automatically clean up older log entries (ranging from 1 hour to 90 days).
- **Log Management Controls:** Use **Open Log File**, **Open Log Folder**, or **Clear Log File** to inspect or clear log data directly without restarting NVDA or interfering with standard NVDA logs.
- **Unified Data Directory:** All add-on data files (history, series, labels, OCR progress, caches, and logs) are stored in a single `VisionAssistant` folder inside your NVDA configuration directory — keeping everything organized and making manual backups effortless.

### 1.10 Settings Backup & Restore

The **Advanced** tab also includes a **Backup and Restore** section:

- **Backup:** Saves your configuration into a single JSON file. When you click it, you choose what to include: **Everything** (settings, custom labels, OCR progress, and history) or **Settings Only**.
- **Restore:** Loads a previously saved backup to restore your configuration and data at any time, on any machine, or after reinstalling NVDA. You will be asked to confirm first, since restoring replaces all of your current settings and data.

## 2. Warstwa poleceń i skróty

Utworzenie klucza API Gemini na stronie **aistudio.google.com** było najtrudniejszym krokiem w całym dodatku. Z czytnikiem ekranu strony były zagmatwane. Niektórym w ogóle nie udawało się utworzyć klucza. **Menedżer kluczy API Gemini** rozwiązuje ten problem. Naciśnij **G** w warstwie poleceń albo otwórz **menu NVDA > Preferencje > Ustawienia > Vision Assistant > Połączenie** i naciśnij **Uzyskaj klucz API Gemini...**.

- **Logowanie:** po otwarciu menedżera domyślna przeglądarka od razu pokazuje bezpieczną stronę logowania Google. Zaloguj się kontem Google. Nie trzeba żadnych zewnętrznych narzędzi, pakietów SDK ani konfiguracji w wierszu poleceń. Konto, na które się zalogowano, jest zawsze widoczne na przycisku **Wyloguj się**.
- **Tworzenie klucza:** po zalogowaniu można od razu utworzyć klucz przyciskiem **Nowy projekt i klucz**, bez wcześniejszych przygotowań. Jeśli masz już projekty, pojawią się na prostej liście: wybierz jeden i naciśnij **Utwórz klucz dla wybranego projektu**.
- **Co dalej:** nowy klucz od razu trafia do schowka i zostaje zapisany w dodatku na później. Dodatek raz zapyta, czy dodać go do listy kluczy. To wszystko, nie trzeba przekopywać się przez strony.
- **Praca z kluczami:** **Kopiuj wybrany klucz** kopiuje klucz wybranego projektu, **Kopiuj ostatnio utworzony klucz** kopiuje klucz utworzony przed chwilą, a **Eksportuj zapisane klucze...** zapisuje do pliku wszystko, co utworzono.
- **Usuwanie klucza:** **Usuń klucz** pokazuje klucze wybranego projektu, pyta, który usunąć, i prosi o potwierdzenie. Usunięty klucz znika też z listy kluczy dodatku, więc w rotacji nie zostaje martwy klucz. Można usuwać także klucze utworzone poza dodatkiem, jeśli konto ma uprawnienia do tego projektu.
- **Wylogowanie:** **Wyloguj się** usuwa z komputera zapisane dane logowania, więc w każdej chwili można przejść na inne konto.

## 3. Czat i historia

Aby uniknąć konfliktów skrótów klawiszowych, dodatek używa **warstwy poleceń**.

1. Naciśnij **NVDA + Shift + V** (klawisz główny), żeby włączyć warstwę (usłyszysz sygnał).
2. Puść klawisze, a potem naciśnij jeden z poniższych:

| Klawisz                                 | Funkcja                                                                                                                                                                                                                                                                   | Opis                                                                                                                                                                                                                                       |
| --------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ |
| **Shift + A**                           | **Operator AI**                                                                                                                                                                                                                                                           | **Działanie autonomiczne:** zlecasz AI wykonanie zadania na ekranie. Ponowne naciśnięcie natychmiast przerywa trwającą operację.                                                           |
| **E**                                   | **Usprawnienia interfejsu:** Ujednolicono tytuły okien dialogowych plików na „Otwórz” i usunięto zbędne komunikaty głosowe (np. „Otwieranie menu...”). | **Kliknięcie interaktywne:** rozpoznaje i klika elementy interfejsu w dowolnej aplikacji.                                                                                                                  |
| **T**                                   | Tłumacz                                                                                                                                                                                                                                                                   | Tłumaczy tekst z obiektu nawigatora albo zaznaczenie.                                                                                                                                                                      |
| **Shift + T**                           | Tłumacz schowka                                                                                                                                                                                                                                                           | Tłumaczy zawartość schowka.                                                                                                                                                                                                |
| **R**                                   | Poprawianie tekstu                                                                                                                                                                                                                                                        | Streszcza, poprawia gramatykę, wyjaśnia albo uruchamia **polecenia niestandardowe**.                                                                                                                                       |
| **V**                                   | Opis obiektu                                                                                                                                                                                                                                                              | Opisuje bieżący obiekt nawigatora.                                                                                                                                                                                         |
| **O**                                   | Opis całego ekranu                                                                                                                                                                                                                                                        | Analizuje układ i zawartość całego ekranu.                                                                                                                                                                                 |
| **Shift + V**                           | Analiza wideo                                                                                                                                                                                                                                                             | Analizuje lokalne pliki wideo oraz filmy z **YouTube**, **Instagrama**, **TikToka** i **Twittera (X)**.                                                                                                 |
| **Control + V**                         | Nagrywanie ekranu                                                                                                                                                                                                                                                         | Nagrywa bezgłośne wideo z ekranu i analizuje przebieg oraz układ.                                                                                                                                                          |
| **D**                                   | Czytnik dokumentów                                                                                                                                                                                                                                                        | Zaawansowany czytnik PDF i obrazów z wyborem zakresu stron.                                                                                                                                                                |
| **F**                                   | **Akcja na pliku**                                                                                                                                                                                                                                                        | Rozpoznawanie zależne od kontekstu dla zaznaczonego obrazu, pliku PDF albo TIFF.                                                                                                                                           |
| **M**                                   | Transkrypcja i dubbing mediów                                                                                                                                                                                                                                             | Transkrybuje albo dubbinguje pliki dźwiękowe i wideo (MP3, WAV, MP4 i inne) na język docelowy. na język docelowy.                                                                       |
| **C**                                   | Rozwiązywanie CAPTCHA                                                                                                                                                                                                                                                     | Porządki w kodzie.                                                                                                                                                                                                         |
| **Shift + C**                           | Czat                                                                                                                                                                                                                                                                      | Otwiera okno rozmowy tekstowej z AI.                                                                                                                                                                                       |
| **S**                                   | Dyktowanie                                                                                                                                                                                                                                                                | Zamienia mowę na tekst. Naciśnij, żeby zacząć nagrywanie, i ponownie, żeby zakończyć i wpisać.                                                                                                             |
| **Control + T**                         | Tłumaczenie mowy                                                                                                                                                                                                                                                          | Transkrybuje wypowiedź, tłumaczy ją i wpisuje wynik zgodnie z ustawieniami języków.                                                                                                                                        |
| **Control + L**                         | **Eksplorator interfejsu**                                                                                                                                                                                                                                                | **Rozmowa w czasie rzeczywistym (tylko Gemini):** rozpoczyna albo kończy rozmowę głosową i ekranową z asystentem.                                                                       |
| Dyktowanie                              | **Osobny model dla każdego zadania:** można wskazać osobne modele dla OCR, STT, TTS, Operatora AI, wideo i asystenta głosowego.                                                                                                           | **Autonomiczne sterowanie komputerem (tylko Gemini):** rozpoczyna albo kończy sesję głosową, w której operator wykonuje Twoje prośby na komputerze.                                     |
| **Asystent głosowy**                    | **Menedżer kluczy API Gemini**                                                                                                                                                                                                                                            | **Klucz API bez strony WWW (tylko Gemini):** otwiera menedżer, który przygotowuje komputer, otwiera przeglądarkę do logowania i tworzy, kopiuje lub usuwa klucz dla wybranego projektu. |
| **I**                                   | Ogłoś stan                                                                                                                                                                                                                                                                | Ogłasza bieżący postęp (na przykład „Skanowanie...”, „Bezczynny”).                                                                                      |
| **L**                                   | **Etykietuj obiekt**                                                                                                                                                                                                                                                      | **Etykietowanie semantyczne:** trwale nazywa bieżący element albo ikonę.                                                                                                                                   |
| **Shift + L**                           | **Zarządzaj/skanuj etykiety**                                                                                                                                                                                                                                             | Otwiera menedżera etykiet (jeśli etykiety istnieją) albo skanuje aplikację w poszukiwaniu nienazwanych elementów.                                                                                       |
| **U**                                   | Sprawdź aktualizację                                                                                                                                                                                                                                                      | Ręcznie sprawdza na GitHubie najnowszą wersję dodatku.                                                                                                                                                                     |
| **Spacja**                              | Przywołaj ostatni wynik                                                                                                                                                                                                                                                   | Pokazuje ostatnią odpowiedź AI w oknie rozmowy do przejrzenia albo dopytania.                                                                                                                                              |
| **H**                                   | Pomoc poleceń                                                                                                                                                                                                                                                             | Wyświetla listę wszystkich dostępnych skrótów.                                                                                                                                                                             |
| Pobrań łącznie: 61 000+ | **Analiza wideo online:** Dodano nową funkcję analizy filmów z YouTube i Instagrama na podstawie adresu URL.                                                                                                                              | Otwiera okno historii z wcześniejszymi czatami i dokumentami, z filtrami typu oraz usuwaniem pojedynczych pozycji albo całej listy.                                                                                        |
| **Alt + S**                             | Ustawienia                                                                                                                                                                                                                                                                | Otwiera okno ustawień Vision Assistant Pro.                                                                                                                                                                                |
| **Alt + Q**                             | Raport kluczy z wyczerpanym limitem                                                                                                                                                                                                                                       | Podaje liczbę kluczy Gemini, które przekroczyły dzienny limit, wraz z czasem odnowienia.                                                                                                                                   |
| **Alt + M**                             | Audyt przydziału modeli                                                                                                                                                                                                                                                   | Podaje modele AI wybrane obecnie w osobnym przydziale dla zadań.                                                                                                                                                           |
| **Góra / Dół**                          | Nawigacja po szybkich ustawieniach                                                                                                                                                                                                                                        | Przechodzi między kategoriami szybkich ustawień (dostawca, model i inne) w warstwie. w warstwie.                                                                                        |
| **Lewo / Prawo**                        | Zmiana szybkiego ustawienia                                                                                                                                                                                                                                               | Zmienia wartość wybranego szybkiego ustawienia.                                                                                                                                                                            |

## 5. Analiza wideo i audiodeskrypcja

Okna czatu i okno historii działają we wszystkich funkcjach, więc można przejrzeć rozmowę i wrócić dokładnie tam, gdzie się skończyło.

### 3.1 Skróty okna czatu

Gdy okno czatu jest otwarte (czat bezpośredni, czat z dokumentem, dopracowywanie i podobne), możesz przeglądać rozmowę klawiszami:

- **Alt + strzałka w dół:** odczytuje następną wiadomość.
- **Alt + strzałka w górę:** odczytuje poprzednią wiadomość.
- **Alt + C:** kopiuje bieżącą wiadomość.

### 3.2 Historia (Control + H)

Naciśnij **Control + H** w warstwie poleceń, aby otworzyć okno **Historii** z wcześniejszymi czatami i dokumentami, z możliwością filtrowania według typu (Wszystko / Czaty / Dokumenty). Otwórz czat, aby kontynuować rozmowę razem z załączonymi plikami (dołączą się automatycznie), albo otwórz dokument i czytaj dalej. Naciśnij **Delete** na wybranej pozycji, aby ją usunąć, albo **Wyczyść wszystko**, aby opróżnić listę. Przy dokumentach Delete pyta, czy usunąć tylko wpis w historii, czy także zapamiętany tekst OCR tego dokumentu, żeby przy następnym otwarciu dokument zeskanował się od nowa. Pole **Nie pytaj ponownie** zapamiętuje wybór.

Można też zdecydować, co lista zapamiętuje. **Zapisuj czaty w historii** (zakładka Połączenie) i **Zapisuj dokumenty w historii** (zakładka Czytnik dokumentów) są domyślnie włączone i obie można przełączać w szybkich ustawieniach. Opcja dokumentów dotyczy wyłącznie wpisu w historii: zapamiętany tekst OCR i dane do wznowienia są zawsze zachowywane.

## 4. Operator AI: autonomiczne sterowanie komputerem

**Operator AI** zamienia Vision Assistant Pro z czytnika w asystenta, który działa na komputerze w Twoim imieniu. Można poprosić go o opis ekranu, o odpowiedź na pytanie o to, co widzi, albo oddać mu sterowanie: klikanie przycisków, przeciąganie elementów, wpisywanie tekstu i poruszanie się po aplikacjach zwykłym językiem.

Największa zaleta? Działa w oprogramowaniu całkowicie niedostępnym. Jeśli firmowa aplikacja, pulpit zdalny albo strona nie dają się obsłużyć, bo czytnik ekranu przy nich milczy, operatorowi to nie przeszkadza. Ponieważ „widzi” obraz ekranu, potrafi znaleźć, odczytać i obsłużyć elementy pozbawione jakichkolwiek etykiet dostępności.

### 4.1 Jak to działa

1. Naciśnij **NVDA + Shift + V**, potem **Shift + A** (albo użyj skrótu bezpośredniego), żeby otworzyć okno Operatora AI.
2. Napisz zwykłym językiem, co ma zrobić (na przykład „Kliknij przycisk Zapisz”, „Co mówi komunikat błędu?”, „Zmień nazwę pliku na final.pdf”).
3. AI przeanalizuje ekran, rozpozna właściwe elementy i wykona zadanie albo poda odpowiedź. Jeśli zadanie wymaga kilku kroków, operator pracuje aż do końca.
4. Ponowne **Shift + A** w dowolnym momencie natychmiast przerywa trwającą operację.

### Obsługiwane działania

Operator rozumie między innymi takie polecenia:

- **Opis i odpowiedź**: „Opisz układ ekranu” albo „Co mówi komunikat błędu?”
- **Kliknięcie**: „Kliknij przycisk Zapisz”
- **Kliknięcie prawym przyciskiem**: „Kliknij plik prawym przyciskiem”
- **Dwukrotne kliknięcie**: „Kliknij dwukrotnie dokument”
- **Przeciągnij i upuść**: „Przeciągnij dokument do folderu Archiwum”
- **Wpisywanie**: „Wpisz »Witaj świecie« w polu wyszukiwania”
- **Przewijanie**: „Przewiń trzy razy w dół”
- **Naciśnięcie klawisza**: „Naciśnij Enter”, „Naciśnij Tab”, „Naciśnij Escape”
- **Zadania wieloetapowe**: „Otwórz Eksplorator plików, znajdź raport i zmień jego nazwę na final.pdf”

### Ważne uwagi

- **⚠️ Ostrzeżenie o zużyciu API**: operator musi „widzieć” dokładnie to, co dzieje się na ekranie, więc przy każdym kroku wysyła zrzut ekranu w wysokiej rozdzielczości. Częste korzystanie zużywa limit API dużo szybciej niż zwykłe funkcje tekstowe.
- **Aplikacje administracyjne**: jeśli NVDA nie działa z uprawnieniami administratora, operator może nie obsłużyć okien wymagających podwyższonych uprawnień. To ograniczenie bezpieczeństwa Windows, nie błąd dodatku.
- **Dobre praktyki**: najlepiej działają polecenia konkretne. „Kliknij niebieski przycisk Wyślij na dole formularza” zadziała prawie zawsze lepiej niż samo „Kliknij przycisk”.

### 4.4 Operator głosowy (Control+A)

Asystent głosowy zamienia Vision Assistant Pro w interaktywnego pomocnika działającego w czasie rzeczywistym.
_(Uwaga: funkcja dostępna wyłącznie w Google Gemini i w niestandardowych dostawcach zgodnych z Gemini)._

- **Uruchomienie:** naciśnij **Control+A** w warstwie poleceń, żeby rozpocząć sesję operatora głosowego. Ponowne naciśnięcie ją kończy.
- **Jak to działa:** poproś zwykłymi słowami, na przykład „otwórz Chrome i wyszukaj stronę” albo „zmień nazwę tego pliku na końcowy”. Operator patrzy na ekran, wykonuje kroki po kolei i prowadzi prośby złożone z wielu kroków aż do końca zadania.
- **Komunikaty:** każdy krok jest zapowiadany głosem asystenta głosowego. Operator mówi też, kiedy zadanie jest skończone albo dlaczego nie dało się go wykonać.
- **CAPTCHA:** gdy pojawi się CAPTCHA, operator najpierw próbuje wbudowanego **rozwiązywania CAPTCHA**. Jeśli się nie uda, prosi, żeby wykonać dostępną weryfikację samodzielnie.
- **Zatrzymanie:** naciśnij **Zatrzymaj działanie operatora** w oknie asystenta głosowego, żeby anulować bieżące zadanie.
- **Ustawienia:** instrukcję operatora można edytować w menedżerze poleceń (sekcja **Asystent głosowy**, pozycja **Instrukcja operatora głosowego**). Przełącznik **Asystent głosowy: tryb bezpośredni (bez okna)** jest też w szybkich ustawieniach.

## 6. Analiza wideo, audiodeskrypcja i napisy z dialogów

> **Uwaga:** analiza wideo, audiodeskrypcja i napisy z dialogów działają wyłącznie z dostawcą **Google Gemini**. Upewnij się, że w ustawieniach dodatku aktywnym dostawcą jest Google Gemini.

Vision Assistant Pro przetwarza wideo z myślą o osobach niewidomych. Analizuje zarówno filmy online, jak i lokalne nagrania ekranu. Daje szczegółowe opisy wizualne, napisy z dialogów i gotowe skrypty audiodeskrypcji w formacie SRT.

### 5.1 Nagrywanie ekranu (Control + V)

Jeśli trafisz na bezgłośne wideo, animację albo poradnik na ekranie, możesz nagrać go bezpośrednio:

1. Naciśnij **NVDA + Shift + V**, żeby wejść w warstwę poleceń, potem **Control + V**.
2. Dodatek zacznie po cichu nagrywać ekran w tle.
3. Ponowne **Control + V** kończy nagrywanie.
4. AI przeanalizuje nagrany fragment i szczegółowo opisze scenę, postacie i przebieg zdarzeń.

### 5.2 Analiza wideo (Shift + V)

Analizować można zarówno lokalne pliki, jak i filmy online. Wystarczy zaznaczyć plik wideo w Eksploratorze Windows albo skopiować link do schowka. Można też nacisnąć **Shift + V** w dowolnym miejscu (na przykład w odtwarzaczu), żeby otworzyć okno, w którym wskazuje się plik albo wkleja adres ręcznie.

- **Obsługiwane serwisy:** YouTube, Instagram, TikTok i Twitter (X).
- Dodatek sam rozpozna plik lokalny albo adres, przetworzy wideo i poda pełny opis wizualny oraz podsumowanie dźwięku.
- **48-godzinna pamięć podręczna plików wideo:** wideo wysłane do Gemini jest pamiętane przez 48 godzin. Można ponownie wygenerować plik SRT albo MP3 dla tego samego wideo bez ponownego wysyłania, nawet po restarcie NVDA. Pamięć podręczna jest powiązana z kluczem API i unieważnia się sama, gdy klucz się zmieni.

### 5.3 Generowanie audiodeskrypcji (SRT)

Dodatek tworzy skrypty audiodeskrypcji w standardowym formacie SubRip (SRT).

- **Dopasowanie do pauz:** AI słucha ścieżki dźwiękowej i zaczepia opisy o naturalne pauzy i ciszę, żeby jak najmniej nachodziły na dialog.
- **Śledzenie postaci:** silnik najpierw wyodrębnia poszczególne postacie po niezmiennych cechach twarzy. Buduje globalny słownik, dzięki czemu rozpoznaje i nazywa te same osoby w różnych scenach bez pomyłek. Silnik zapamiętuje też **pierwsze pojawienie się** każdej postaci: opisuje jej wygląd tylko raz, w chwili gdy pojawia się po raz pierwszy, a w kolejnych scenach używa już samego imienia. Narracja się przez to nie powtarza.
- **Dosłowny OCR tekstu:** tekst widoczny na ekranie, na przykład szyldy, ekrany telefonów czy napisy końcowe, jest cytowany dosłownie.
- **Jak z tego skorzystać:** żeby odsłuchać wygenerowane napisy, umieść plik `.srt` w tym samym folderze co wideo i nadaj mu dokładnie tę samą nazwę. Potem ustaw w odtwarzaczu (na przykład VLC albo PotPlayer) przekazywanie tekstu napisów wprost do czytnika ekranu albo silnika TTS podczas odtwarzania.
- **Wygodniejszy zapis:** przy zapisie plików SRT lub MP3 okno zapisu otwiera się domyślnie w folderze wideo źródłowego, niezależnie od tego, czy wideo otwarto przez okno wyboru pliku, czy skrótem Shift+V z Eksploratora.

### 6.4 Generowanie napisów z dialogów (SRT)

Jeśli chcesz tylko śledzić, co mówią ludzie, bez opisów scen, możesz wygenerować same napisy z dialogów w standardowym formacie SRT:

- **Przepisywanie mowy:** AI skupia się wyłącznie na tym, co zostaje powiedziane. Zapisuje rozmowy i dialogi z całego filmu z naturalnym podziałem czasu, zdanie po zdaniu.
- Transkrybuje albo dubbinguje pliki dźwiękowe i wideo (MP3, WAV, MP4 i inne) na język docelowy.
- **Ta sama nazwa co film:** okno zapisu samo podpowiada dokładnie tę samą nazwę i folder co oryginalny film, więc odtwarzacze takie jak VLC czy PotPlayer od razu wczytują napisy przy otwarciu filmu.
- **Własna instrukcja:** sposób formatowania i brzmienia napisów można zmienić w menedżerze poleceń (zakładka **Polecenia** w ustawieniach), w sekcji **Wideo**, pozycja **Generowanie napisów z dialogów (SRT)**.

### 6.5 Zsynchronizowana narracja dźwiękowa (eksport MP3)

Dodatek nie tylko tworzy tekstowe pliki SRT. Działa jak pełne narzędzie do produkcji audiodeskrypcji: zamienia opisy na mowę i miksuje je z dźwiękiem wideo. Jako silnik głosu można wybrać **Gemini Live TTS**, który przez Gemini Live API tworzy bardzo naturalną narrację bez ograniczeń długości. Przy generowaniu MP3 dla plików lokalnych dostępnych jest kilka trybów miksowania:

- **Standardowa audiodeskrypcja (miks głosu):** narracja nakłada się bezpośrednio na dźwięk wideo. Pojawi się pytanie, czy zastosować **przyciszanie tła** podczas opisów, żeby narracja była wyraźna.
- **Rozszerzona audiodeskrypcja (pauza dźwięku):** silnik zatrzymuje oryginalny dźwięk na czas opisu, dzięki czemu nie umknie ani słowo dialogu, ani narracji. Do wykrywania ciszy służy teraz sieć neuronowa **Silero VAD** (pobierana automatycznie przy pierwszym użyciu, tak samo jak ffmpeg i eSpeak), która precyzyjnie dobiera przerwy i odróżnia naturalne pauzy w dialogu od muzyki i szumu tła.
- **Filmy z YouTube:** dla źródeł z YouTube (które nie są pobierane lokalnie) eksport MP3 zawiera wyłącznie zsynchronizowaną ścieżkę głosu AI, bez dźwięku tła.

## 7. Zaawansowany czytnik dokumentów i obrazów

Moduł transkrypcji został napisany od nowa i obsługuje zarówno pliki dźwiękowe, jak i wideo (MP3, WAV, MP4, MKV i inne). Naciśnij **M** w warstwie poleceń, żeby wybrać plik i jeden z trzech trybów pracy:

1. **Transkrybuj (język oryginału)**: dokładnie transkrybuje wypowiedź w języku oryginału.
2. **Transkrybuj i przetłumacz (język docelowy)**: transkrybuje wypowiedź i tłumaczy ją na ustawiony język docelowy.
3. **Zdubbinguj i przetłumacz (język docelowy)** _(tylko Gemini)_: transkrybuje wypowiedź, tłumaczy ją na język docelowy i tworzy mówioną ścieżkę dźwiękową silnikiem TTS dodatku.

## 9. Etykietowanie semantyczne i Eksplorator interfejsu

**Czytnik dokumentów** zamienia dokumenty w czysty, czytelny tekst. Tak przeczytasz, przetłumaczysz i odsłuchasz wszystko, od zeskanowanej książki po stos zdjęć. Obsługuje wielostronicowe pliki PDF, złożone obrazy, format HEIC z iPhone'a, a nawet zwykłe pliki tekstowe (`.txt`) oraz HTML (`.html`, `.htm`), które otwierają się natychmiast, bez OCR i bez przetwarzania przez AI. Możesz wybrać kilka plików naraz. Zostaną scalone w jeden ciągły dokument w kolejności stron. Dostępne są trzy silniki OCR: **Chrome (szybki)**, **AI (zaawansowany)** dla lepszego zachowania układu oraz **Wyodrębnij tekst (offline)** dla plików PDF z warstwą tekstową; wybiera się je w Ustawieniach → Czytnik dokumentów.

### Jak to działa

1. Naciśnij **NVDA + Shift + V**, a następnie **D**, aby otworzyć czytnik dokumentów. Możesz też najpierw zaznaczyć plik w Eksploratorze plików i nacisnąć **D** lub **F**, żeby pominąć okno wyboru pliku.
2. Wybierz jeden lub więcej plików PDF albo obrazów. Dodatek przeskanuje je i poda łączną liczbę stron.
3. W oknie **Opcje** wybierz zakres stron (Od/Do). Możesz też zaznaczyć **Tłumacz wynik** i wskazać język docelowy albo włączyć **Opisuj obrazy w trakcie OCR**.
4. Wyodrębnianie tekstu rusza w tle, partiami. Okno możesz zamknąć w dowolnej chwili i wrócić później. Nic nie ginie.
5. Gdy strony są gotowe, czytaj je w podglądzie: przechodź między stronami, skocz do dowolnej strony, zadawaj pytania AI, zapisz tekst albo wygeneruj narrację dźwiękową.

### 7.1 Przetwarzanie wsadowe i wznawianie

Nie trzeba czytać wielkiego dokumentu za jednym razem. Wybierz zakres stron (np. `1-20`) albo zostaw domyślne ustawienia, żeby przetworzyć wszystko. AI wyodrębni wszystkie strony w tle. Jeśli NVDA przestanie działać albo przerwiesz skanowanie, dodatek zapamięta postęp i zaproponuje **wznowienie** dokładnie w miejscu przerwania. Gotowe dokumenty są też zapamiętywane, więc ponowne otwarcie (z ostatnich dokumentów albo przez **D**) od razu wczytuje tekst bez ponownego OCR, chyba że pliki źródłowe się zmieniły.

### 7.2 Akcja na pliku

Nie zawsze trzeba najpierw otwierać dokument. W Eksploratorze plików Windows wystarczy zaznaczyć plik PDF albo obraz i w warstwie poleceń nacisnąć **D** (czytnik dokumentów) albo **F** (akcja na pliku). Dodatek od razu pomija okno wyboru pliku i zaczyna przetwarzać zaznaczony plik. Zaznaczenie kilku plików naraz przetwarza je razem jako jeden dokument.

### 7.3 Skróty czytnika dokumentów

Gdy okno czytnika jest otwarte, działają następujące skróty:

#### Skróty klawiszowe

- **Ctrl + PageDown / Ctrl + PageUp:** przejście do następnej / poprzedniej strony.
- **Strzałka w dół / w górę:** gdy kursor dojdzie do ostatniego wiersza strony, naciśnij **strzałkę w dół**, aby przeskoczyć na następną stronę; naciśnięcie **strzałki w górę** na początku strony wraca do poprzedniej.
- **Alt + P:** **Odtwórz przez Gemini Live** / wstrzymanie / wznowienie odtwarzania strumieniowego na bieżąco. Strony przewijają się automatycznie, bez komunikatów, razem z dźwiękiem.
- **Alt + X:** zatrzymanie odtwarzania przez Gemini Live.
- **Alt + A:** okno rozmowy z pytaniami o dokument.
- **Alt + R:** wymuszenie **ponownego skanowania przez AI** aktywnym dostawcą.
- **Alt + G:** wygenerowanie i zapisanie pliku audio (WAV/MP3). Do wyboru bieżąca strona, wszystkie strony albo własny zakres stron (dokumenty jednostronicowe zapisują się od razu). _(Ukryte, jeśli dostawca nie obsługuje TTS)._
- **Alt + S / Ctrl + S:** zapis wyodrębnionego tekstu jako plik TXT albo HTML.

#### Przyciski i elementy sterujące

- **Przejdź do:** wybór dowolnej strony z listy stron.
- **Pokaż sformatowany:** wyświetla cały dokument scalony jako sformatowany tekst.
- **Ponów nieudane strony:** ponawia wyłącznie te partie, które nie powiodły się z powodu tymczasowego błędu serwera (na przykład przy dużym obciążeniu). Przycisk pojawia się automatycznie wtedy, gdy jest potrzebny.
- **Odtwórz przez Gemini Live / Wstrzymaj / Wznów / Zatrzymaj:** czytanie na głos jak audiobook, strumieniowo, na bieżąco. Jeśli w trakcie odtwarzania lub pauzy zmienisz urządzenie wyjściowe dźwięku w szybkich ustawieniach albo w ustawieniach, odtwarzanie od razu przejdzie na nowe urządzenie.
- **Głos syntezy / Silnik syntezy mowy:** wybór głosu, a przy dostawcy Gemini także wybór między **standardową syntezą mowy** a strumieniowym **Gemini Live**.
- **Poprzednia / Następna:** przechodzenie między stronami (to samo co skróty Ctrl+PageUp i Ctrl+PageDown).

### 7.4 Ostatnie dokumenty (D)

Naciśnięcie **D** w warstwie poleceń pokazuje najpierw ostatnio czytane dokumenty. Wybierz jeden, aby kontynuować od strony, na której przerwano czytanie (nawet jeśli OCR już się zakończył), albo naciśnij **Otwórz plik...** (`Ctrl + O`), aby wybrać plik jak zwykle. Każdemu dokumentowi na liście możesz też nadać własny tytuł: naciśnij **F2** (albo kliknij **Zmień nazwę**).

## 11. Semantic AI Labeling & UI Explorer

Stuck in an application with "unlabeled button" everywhere? The Semantic AI Labeling engine solves this permanently.

### 9.1 Permanent Object Labeling (L)

Focus your screen reader on an unlabeled graphic or button and press **L** in the Command Layer. The AI will look at the button visually, determine its function, and apply a permanent label.
_Unlike older screen reader labeling tools, this add-on uses an advanced hybrid "Object Signature" system (AutomationId/ControlID). Your custom labels will survive window resizing, monitor switching, and application updates!_

### 9.2 Full Application Scan (Shift + L)

Press **Shift + L** to scan the entire active window at once. The AI will find all unlabeled elements and intelligently name them in one go. You can later manage, rename, or batch-delete these labels from the built-in Label Manager.

### 9.3 UI Explorer (E)

Need to interact with an element without navigating to it manually? Press **E** to activate the UI Explorer. The AI will scan the screen and generate an accessible list of every clickable element (ignoring system noise like taskbars). Pick an item from the list, and the add-on will instantly click it for you.

## 9. Asystent głosowy

Asystent głosowy zamienia Vision Assistant Pro w interaktywnego pomocnika działającego w czasie rzeczywistym.
_(Uwaga: funkcja dostępna wyłącznie w Google Gemini i w niestandardowych dostawcach zgodnych z Gemini)._

- **Uruchomienie:** naciśnij **Control + L** w warstwie poleceń, żeby otworzyć okno asystenta głosowego.
- **Rozmowa w czasie rzeczywistym:** mów swobodnie do mikrofonu. AI jednocześnie słucha i patrzy na aktywny ekran. Można pytać na przykład „Na co teraz patrzę?” albo „Przeczytaj mi trzeci akapit”.
- **Naciśnij i mów:** włącz opcję **Naciśnij i mów** w zakładce ustawień asystenta głosowego (albo przełącz ją bezpośrednio w oknie asystenta), a potem przytrzymuj przypisany klawisz, żeby mówić, i zwalniaj go po zakończeniu. Mikrofon pozostaje wyciszony, dopóki nie naciśniesz klawisza. Przydaje się w głośnym otoczeniu.
- **Obraz z kamery:** zaznacz **Użyj kamery** w oknie asystenta głosowego, żeby wysyłać do AI obraz z kamery zamiast ekranu, i pytaj o przedmioty, wydrukowane dokumenty albo otoczenie. Jeśli ffmpeg nie jest jeszcze zainstalowany, zaznaczenie pola pobierze go jednorazowo, za zgodą. Opcja jest niedostępna, gdy nie wykryto kamery albo ustawienia prywatności Windows blokują do niej dostęp.
- **Dostosowanie:** w oknie można zmienić styl głosu AI (na przykład profesjonalny, przyjazny, energiczny) oraz **głębię myślenia**, czyli to, jak dokładnie AI rozważa odpowiedź.

## 14. Wsparcie i społeczność

Obserwator robi z Vision Assistant Pro Twoje oczy w tle, bez prowadzenia rozmowy: słucha i patrzy, kiedy pracujesz, mówi, co się zmienia, i milczy, kiedy nic się nie dzieje.
_(Uwaga: funkcja dostępna wyłącznie w Google Gemini i w niestandardowych dostawcach zgodnych z Gemini)._

- **Uruchomienie:** naciśnij **Shift+O** w warstwie poleceń, żeby otworzyć okno obserwatora. Ponowne naciśnięcie zatrzymuje obserwatora.
- **Tryby:** **Tylko tłumaczenie dźwięku** tłumaczy to, co słyszy. **Tylko obserwacja ekranu** mówi o zmianach na ekranie. **Tylko obserwacja kamery** otwiera okno asystenta głosowego z kamerą i funkcją Naciśnij i mów, żeby można było pytać o to, co widzi kamera.
- **Źródło dźwięku:** w trybie dźwięku wybierz, czy tłumaczyć **mikrofon**, czy **dźwięk systemu (loopback)**. Mała biblioteka do przechwytywania dźwięku systemu pobiera się raz, przy pierwszym użyciu, za zgodą.
- **Kontekst:** w trybie ekranu i kamery można wybrać opcję **Co teraz robię** (na przykład oglądanie filmu, udział w spotkaniu lub rozmowie, czytanie etykiety albo sprawdzanie wyglądu), żeby komunikaty były trafniejsze. Można też wpisać własny kontekst.
- **Komunikaty:** dodatek porównuje każdą nową klatkę z poprzednią i wysyła ją do AI tylko wtedy, gdy obraz naprawdę się zmienił. Nieruchomy ekran nie zużywa więc zapytań. AI mówi tylko o tym, co nowe, i się nie powtarza.
- **Powitanie:** poza trybem tłumaczenia obserwator krótko się odzywa po uruchomieniu, żeby było wiadomo, że słucha.
- **Ustawienia:** w **Ustawienia > Asystent głosowy** ustawia się **tryb obserwatora**, **odstęp między klatkami** (od 1 do 10 sekund) i **styl komunikatów** (zwięzły albo szczegółowy). Instrukcję obserwatora i każdy tekst kontekstu można edytować w menedżerze poleceń (sekcja **Obserwator**).

## 11. Zastosowania w praktyce (której funkcji użyć?)

Poleceniami zarządza się w **Ustawienia > Polecenia > Zarządzaj poleceniami...**.

- **Filtr:** karta **Polecenia domyślne** ma nad listą poleceń listę **Filtr**. Pokazuje **wszystkie** polecenia albo tylko jedną sekcję naraz (na przykład **Obserwator**), więc długą listę łatwo przejrzeć.

### Skróty poleceń niestandardowych

Nadaj dowolnemu poleceniu niestandardowemu własny skrót klawiszowy bezpośrednio w menedżerze poleceń i uruchamiaj je natychmiast z bieżącym zaznaczeniem lub kontekstem:

- **Pojedynczy klawisz** (na przykład `1`, `p` albo `F3`): działa w warstwie poleceń, a także globalnie jako `NVDA + Shift + klawisz`.
- **Kombinacja klawiszy** (na przykład `Control + Shift + 1`, `Alt + P` albo `Insert + 1`): działa globalnie, bez warstwy poleceń.

### Sposób podania wyniku dla każdego polecenia

Każde polecenie niestandardowe może osobno określić, jak podaje wynik:

- **Ustawienie globalne:** jak w ogólnym ustawieniu wyjścia w zakładce Połączenie (tryb bezpośredni albo okno czatu).
- **Tryb bezpośredni:** Dodano opcję pomijania okna czatu i odczytywania odpowiedzi AI bezpośrednio przez syntezator mowy.
- **Tryb bezpośredni (komunikat NVDA):** NVDA od razu odczytuje odpowiedź AI mową albo brajlem.
- **Kopiuj do schowka i tryb bezpośredni:** kopiuje odpowiedź do schowka i od razu ją odczytuje.
- **Okno czatu:** zawsze otwiera wynik w oknie rozmowy.

### Obsługiwane zmienne

- `[selection]`: zaznaczony tekst.
- `[text]`: cała zawartość aktywnego pola edycji (chronione pola haseł są automatycznie pomijane).
- `[currentURL]`: adres strony albo dokumentu w obsługiwanych przeglądarkach (Chrome, Edge, Firefox).
- `[clipboard]`: zawartość schowka.
- `[clipboard_image]`: obraz w schowku.
- `[screen_obj]`: zrzut obiektu nawigatora.
- `[screen_fg_obj]`: zrzut aktywnego okna pierwszoplanowego.
- `[screen_full]`: zrzut całego ekranu.
- `[file_ocr]`: wybór obrazu albo pliku PDF do wyodrębnienia tekstu.
- `[file_read]`: wybór dokumentu do odczytu (TXT, kod, PDF).
- `[file_audio]`: wybór pliku dźwiękowego do analizy (MP3, WAV, OGG).
- `[ambient_screen]`: uruchamia w tle ciągłą obserwację ekranu.
- `[ambient_webcam]`: uruchamia w tle ciągłą obserwację kamery (ustawienie Naciśnij i mów bierze z ustawień).
- `[ambient_audio]`: uruchamia tłumaczenie dźwięku na bieżąco.
- `[loopback]`: źródłem dźwięku jest dźwięk systemu (dla `[ambient_audio]`).
- `[mic]`: źródłem dźwięku jest mikrofon (dla `[ambient_audio]` i `[ambient_webcam]`).
- `[brief]`: zwięzły styl komunikatów obserwatora (jedno zdanie).
- `[detailed]`: szczegółowy styl komunikatów obserwatora (2–3 zdania).
- Transkrybuje albo dubbinguje pliki dźwiękowe i wideo (MP3, WAV, MP4 i inne) na język docelowy.
- `{target_lang}`: bieżący język docelowy.
- `{source_lang}`: bieżący język źródłowy.
- `{response_lang}`: bieżący język odpowiedzi AI.
- `{swap_target}`: język zapasowy przy tłumaczeniu z zamianą.
- `{swap_instruction}`: blok instrukcji tłumaczenia z zamianą.

_Uwaga o poleceniach obserwatora:_ polecenia ze zmiennymi obserwatora działają jak przełącznik: naciśnięcie skrótu w trakcie sesji od razu ją zatrzymuje. Niezgodne połączenia (na przykład zmienne zrzutu ekranu, takie jak `[screen_full]`, razem z trybem obserwatora, kilka trybów obserwatora naraz albo instrukcje dopisane do `[ambient_audio]`) są sprawdzane i blokowane przy zapisie.

## 13. Patroni projektu

Vision Assistant Pro ma dużo narzędzi. Poniżej typowe sytuacje, które pomogą wybrać właściwe:

- **Sytuacja: chcesz zrozumieć układ skomplikowanego okna albo niedostępnej aplikacji.**
  _Rozwiązanie:_ naciśnij **O** (opis całego ekranu). AI przeanalizuje ekran i opisze, gdzie dokładnie znajdują się elementy, teksty i przyciski.

- **Sytuacja: na stronie jest obraz albo w dokumencie nieoznaczona grafika.**
  _Rozwiązanie:_ ustaw obiekt nawigatora na grafice i naciśnij **V** (opis obiektu). AI opisze, co konkretnie ten obraz przedstawia.

- **Sytuacja: chcesz obejrzeć film z audiodeskrypcją.**
  _Rozwiązanie:_ naciśnij **Shift + V** na filmie i wybierz **„Generuj audiodeskrypcję (plik SRT)”**. Po zakończeniu kliknij **„Generuj zsynchronizowaną narrację (MP3)”** i wybierz **„Rozszerzona AD”**. Dodatek utworzy ścieżkę, która zatrzymuje dialog filmu na czas opisu scen.

- **Sytuacja: aplikacja jest pełna „nieoznaczonych przycisków”.**
  _Rozwiązanie:_ naciśnij **L**, żeby trwale nazwać konkretny przycisk przy pomocy AI. Albo **Shift + L**, żeby przeskanować i nazwać całe okno naraz. Jeśli chcesz tylko szybko coś kliknąć, naciśnij **E** (Eksplorator interfejsu) po listę wszystkich klikalnych elementów.

- **Obsługa CAPTCHA obrazkowej**: doszła solidna obsługa rozwiązywania CAPTCHA z obrazu. Dodatek próbuje automatycznie rozwiązywać złożone zagadki obrazkowe w rodzaju hCaptcha i reCAPTCHA, co wyraźnie poprawia dostępność trudnych formularzy internetowych.

- **Sytuacja: chcesz przeczytać długi, pięćdziesięciostronicowy dokument PDF.**
  _Rozwiązanie:_ naciśnij **D** (czytnik dokumentów), ustaw dostawcę na Google Gemini i podaj zakres stron `1-50`. Dodatek dokładnie wyodrębni tekst w tle.

- **Sytuacja: oglądasz bezgłośny poradnik wideo albo animację.**
  _Rozwiązanie:_ naciśnij **Control + V**, żeby zacząć nagrywanie ekranu. Pozwól poradnikowi się odtworzyć i naciśnij **Control + V** ponownie. AI wyjaśni dokładnie, co zostało pokazane.

- **Sytuacja: pojawia się nieoczekiwany błąd, nie działa połączenie z API albo chcesz zdiagnozować własny serwer lokalny.**
  _Rozwiązanie:_ przejdź do **Ustawienia > Zaawansowane**, zaznacz **„Włącz osobny plik dziennika”** i ustaw **poziom szczegółowości** na **„Diagnostyka”**. Powtórz czynność, a potem kliknij **„Otwórz plik dziennika”**, żeby obejrzeć szczegóły techniczne albo dołączyć `vision_assistant.log` do zgłoszenia.

***

**Uwaga:** wszystkie funkcje AI wymagają aktywnego połączenia z internetem. Dokumenty wielostronicowe są przetwarzane automatycznie.

## 15. Patroni projektu

Bądź na bieżąco z nowościami, funkcjami i wydaniami:

- **Kanał na Telegramie:** [t.me/VisionAssistantPro](https://t.me/VisionAssistantPro)
- **GitHub Issues:** zgłoszenia błędów i propozycje funkcji.

### Zgłaszanie błędów i dzienniki

Otwierając zgłoszenie na GitHubie albo prosząc o pomoc, podaj aktywnego dostawcę AI, model i wersję NVDA. Jeśli masz problemy z połączeniem albo nieoczekiwane awarie, włącz osobny plik dziennika w **Ustawienia > Zaawansowane**, powtórz sytuację i dołącz plik `vision_assistant.log`. To przyspieszy rozwiązanie problemu.

## 15. Patroni projektu

Serdecznie dziękujemy osobom ze społeczności, które wspierają ciągły rozwój i utrzymanie tego projektu poprzez swoje szczodre wkłady finansowe:

- **@Alyabani94**
- **Ali Alamri**
- **Ilya**
- **leonardo0216**
- **Sergei Fleytin**
- **Arne Siebert**
- **Schalkefan**
- **Poprawki błędów i stabilności**: naprawiono zawieszanie się generowania MP3 po zamknięciu okna postępu w trakcie pracy, usunięto wyścig przy zapisie słownika postaci, dodano właściwe zgłaszanie błędów kodowania MP3 i poprawiono pętlę oczekiwania czytnika dokumentów, żeby respektowała anulowanie.
- **Martin Kirchner**
- **[avalai.org](https://avalai.org)**

_Jeśli chcesz wesprzeć projekt finansowo i zobaczyć tutaj swoje imię, opcję **Wsparcie** znajdziesz w menu Narzędzia NVDA (podmenu Vision Assistant) albo podczas konfiguracji po instalacji._

---

## Zmiany w wersji 2026.12.03

- **Generowanie napisów z dialogów (SRT)**: oprócz audiodeskrypcji z dowolnego filmu można teraz wygenerować same napisy z dialogów w formacie SRT. AI przepisuje rozmowy z dokładnymi znacznikami czasu, bez opisów scen, opcjonalnie tłumaczy je na wybrany język i zapisuje plik pod tą samą nazwą co film, więc odtwarzacze takie jak VLC wczytują go automatycznie.
- **Czytanie na głos przez Gemini Live w czytniku dokumentów**: czytnik dokumentów odtwarza teraz dźwięk strumieniowo w czasie rzeczywistym przez Gemini Live TTS. Naciśnij **Alt+P** (`Odtwórz przez Gemini Live`), żeby słuchać książki lub dokumentu strona po stronie prawie bez opóźnienia. Ponowne **Alt+P** wstrzymuje lub wznawia, a **Alt+X** zatrzymuje. Strony przewijają się automatycznie, bez komunikatów, razem z dźwiękiem. Dokładne miejsce czytania zapisuje się w historii, więc można wrócić w każdej chwili. Jeśli w trakcie odtwarzania lub pauzy zmienisz urządzenie wyjściowe dźwięku (w szybkich ustawieniach `NVDA+Shift+V` albo w ustawieniach), odtwarzanie od razu przejdzie na nowe urządzenie.
- **Dyktowanie przez Gemini Live**: nowe dyktowanie w czasie rzeczywistym, oparte na modelu Gemini, który przepisuje mowę w trakcie mówienia. Pozwala dyktować bez przerw, w trybie **Przełączanie** albo **Naciśnij i mów**, z własnym skrótem.
- **Osobny język dyktowania w ustawieniach tłumaczenia**: język dyktowania można teraz ustawić niezależnie w zakładce **Języki tłumaczenia** (albo w szybkich ustawieniach), bez zmiany ogólnego języka źródłowego tłumaczenia.
- **Nowe generowanie audio z zakresem stron**: funkcja **Generuj audio** (`Alt+G`) w czytniku dokumentów została przebudowana. W dokumentach wielostronicowych można wybrać: **Bieżąca strona**, **Wszystkie strony** albo **Zakres stron**, z gotowymi wartościami (w polu „Od” bieżąca strona, w polu „Do” ostatnia). W dokumentach jednostronicowych wybór jest pomijany i od razu otwiera się okno zapisu.
- **Zmiana nazwy pozycji w historii i ostatnich dokumentach**: można teraz zmienić nazwę każdej pozycji w oknie **Historii** (`Control+H`) i na liście **Ostatnich dokumentów** (`D`). Naciśnij **F2** (albo nowy przycisk **Zmień nazwę**) na pozycji, żeby nadać jej własny tytuł. Własne tytuły zapisują się na stałe i zostają także po ponownym otwarciu, ponownym skanowaniu i dalszym czytaniu.
- **Okno powitalne i szybki start**: nowym użytkownikom, którzy instalują dodatek bez skonfigurowanych kluczy API, Vision Assistant Pro przy pierwszym uruchomieniu po restarcie NVDA pokazuje dostępne okno powitalne **Witamy w Vision Assistant Pro**. Okno przedstawia klawisz główny warstwy poleceń (`NVDA + Shift + V`), podsumowuje najważniejsze możliwości (m.in. wielostronicowy OCR, audiodeskrypcję wideo, asystenta głosowego i operatora AI) i ma przyciski, którymi jednym kliknięciem można automatycznie wygenerować darmowy klucz API Gemini, otworzyć ustawienia albo pomoc do poleceń. Dodatek zapamiętuje w konfiguracji, że okno już się pokazało, więc nie przeszkadza przy kolejnych uruchomieniach. Zastępuje dawny, uciążliwy komunikat przy instalacji.
- **Poprawka celności klikania operatora AI przy skalowaniu ekranu**: naprawiono błąd, przez który działania sterowania komputerem mogły chybić celu lub kliknąć w złym miejscu, gdy skalowanie ekranu w Windows było większe niż 100%. Zrzuty całego ekranu zachowują teraz dokładne proporcje przy każdym skalowaniu.
- **Zrzuty ekranu przy włączonej kurtynie ekranowej dzięki WGC**: dodano Windows Graphics Capture (WGC) dla NVDA 2026.3 i nowszych w Windows 10 i 11. Zrzuty całego ekranu, aktywnego okna i obiektu działają teraz poprawnie także przy włączonej kurtynie ekranowej NVDA, bez jej wyłączania.
- **Phone Camera (Wi-Fi) Video Source**: Use your smartphone as a wireless camera for Live Assistant and Ambient Observer over local Wi-Fi without installing extra apps. Simply open the displayed link in your phone's browser to stream video live to NVDA, switch between front and rear cameras, and toggle the flashlight directly on your phone.
- **Audio Ducking in Ambient Observer**: Added optional background audio ducking for Translator and Screen Watcher modes. Automatically ducks volume across active Windows applications while the model is speaking, smoothly restoring original volume when explanation completes.

## Zmiany w wersji 2026.10.01

- **Najczęściej zgłaszana poprawka: utworzenie klucza API Gemini wreszcie jest proste**: zdobycie klucza API na stronie **aistudio.google.com** było najtrudniejszym krokiem ze wszystkich. Z czytnikiem ekranu strony były zagmatwane. Niektórym w ogóle nie udawało się utworzyć klucza. Teraz załatwia to sam dodatek. Naciśnij **G** w warstwie poleceń (albo użyj przycisku **Uzyskaj klucz API Gemini...** w ustawieniach) i zaloguj się w swojej domyślnej przeglądarce, bez żadnej dodatkowej konfiguracji. Klucz zostanie utworzony i ustawiony po jednym potwierdzeniu, nawet jeśli nie masz jeszcze żadnego projektu.
- **Obserwator**: asystent działający w tle już jest. Naciśnij **Shift+O** w warstwie poleceń, żeby go uruchomić, i naciśnij ponownie, żeby go zatrzymać. Potrafi tłumaczyć to, co słyszy (z mikrofonu albo z dźwięku systemu), obserwować ekran i mówić, co się zmieniło, albo otworzyć asystenta głosowego z kamerą i funkcją Naciśnij i mów, żeby można było zapytać o wszystko, co widzi kamera. Obraz wysyła tylko wtedy, gdy coś naprawdę się zmieniło, więc nieruchomy ekran nic nie kosztuje. Kiedy nic się nie dzieje, milczy. Obserwatora można też uruchamiać i wyłączać poleceniami niestandardowymi i osobnymi skrótami, przez zmienne `[ambient_screen]`, `[ambient_webcam]` lub `[ambient_audio]` z modyfikatorami (`[loopback]`, `[mic]`, `[brief]`, `[detailed]`, `[lang:code]`). Sprzeczne połączenia zmiennych są sprawdzane automatycznie.
- **Operator głosowy**: asystent głosowy może teraz wykonywać na komputerze to, o co go prosisz w trakcie rozmowy. Naciśnij **Control+A** w warstwie poleceń, żeby rozpocząć sesję operatora głosowego, i po prostu poproś zwykłymi słowami. Radzi sobie z prośbami złożonymi z wielu kroków, każdy krok zapowiada głosem asystenta głosowego, sam naciska potrzebne kombinacje klawiszy i sam decyduje, kiedy zadanie jest skończone. Przełącznik **Asystent głosowy: tryb bezpośredni (bez okna)** jest też w szybkich ustawieniach.
- **Słownik postaci i seriale**: okno analizy wideo ma teraz **słownik postaci**. Można dodawać, edytować, importować i porządkować imiona postaci, ich wygląd i role osobno dla każdego serialu. AI sama dopasowuje rozpoznane postacie do słownika i dopisuje nowe z każdym kolejnym analizowanym odcinkiem. Własne notatki zawsze mają pierwszeństwo przed zmianami wprowadzanymi przez AI, a opisy wyglądu pozostają aktualne między odcinkami. Słownik jest zapisywany dla serialu i używany przy każdym wideo z tego serialu. Na liście postaci **F2** edytuje zaznaczoną postać, a **Delete** ją usuwa.
- **Proxy SOCKS5, HTTP i odwrotne proxy z testem opóźnienia**: pełna obsługa proxy w całym dodatku, także w asystencie głosowym, obserwatorze i generowaniu TTS, pozwala ominąć ograniczenia sieci. W ustawieniach ogólnych do wyboru są 4 tryby: **Wykryj automatycznie**, **Proxy SOCKS5**, **Proxy HTTP** i **Odwrotne proxy**. SOCKS5 obsługuje uwierzytelnianie nazwą użytkownika i hasłem (RFC 1929) oraz tunelowanie domen. Proxy HTTP obsługuje uwierzytelnianie Basic. Nowy przycisk **Testuj połączenie z proxy** działa w tle i podaje opóźnienie połączenia w milisekundach.
- **48-godzinna pamięć podręczna plików wideo**: wideo wysłane do Gemini jest teraz pamiętane przez 48 godzin. Można ponownie wygenerować plik SRT albo MP3 dla tego samego wideo bez ponownego wysyłania, nawet po restarcie NVDA. Pamięć podręczna jest powiązana z kluczem API i unieważnia się sama, gdy klucz się zmieni.
- **Wykrywanie ciszy przez AI (Silero VAD)**: rozszerzona AD korzysta teraz z sieci neuronowej Silero VAD, która dokładnie wykrywa ciszę i odróżnia naturalne pauzy w dialogu od muzyki i szumu tła. Model pobiera się automatycznie przy pierwszym użyciu (za zgodą), tak samo jak ffmpeg i eSpeak.
- **Obraz z kamery w asystencie głosowym**: okno asystenta głosowego ma teraz pole **Użyj kamery**, które wysyła do AI obraz z kamery zamiast ekranu. Przydaje się przy pytaniach o przedmioty, dokumenty albo otoczenie. Jeśli ffmpeg nie jest jeszcze zainstalowany, zaznaczenie pola go pobiera (jednorazowo, za zgodą). Opcja jest niedostępna, gdy nie wykryto kamery albo ustawienia prywatności Windows blokują do niej dostęp. Wtedy obok jest przycisk otwierający ustawienia prywatności kamery. Jeśli kamera jest włączona, ale nie daje obrazu, problem trafia do dziennika NVDA, zamiast po cichu przełączać się z powrotem na ekran.
- **Wybór urządzenia wyjściowego audio**: dla asystenta głosowego i obserwatora można teraz wybrać osobne urządzenie wyjściowe audio. Do wyboru jest wyjście domyślne NVDA, Microsoft Sound Mapper z Windows albo dowolna podłączona karta dźwiękowa (na przykład słuchawki USB lub zewnętrzne głośniki). Wybór jest w karcie ustawień asystenta głosowego, bezpośrednio w jego oknie albo w locie w szybkich ustawieniach (NVDA+Shift+V, potem strzałki góra, dół, lewo, prawo).
- **Menedżer poleceń**: karta Polecenia domyślne ma teraz listę **Filtr**, więc można pokazać wszystkie polecenia albo tylko jedną sekcję (na przykład **Obserwator**). Można tam też edytować teksty kontekstu obserwatora i nową **Instrukcję operatora głosowego**.
- **Filtrowanie modeli w przydziale modeli**: listy rozwijane osobnego modelu dla każdego zadania same dzielą modele Gemini według możliwości i nie zaśmiecają wyboru. Asystent głosowy pokazuje tylko modele prawdziwie dwukierunkowe i z natywnym dźwiękiem. TTS pokazuje tylko modele do syntezy mowy. STT stawia na pierwszym miejscu modele Transcribe i multimodalne. Analiza wideo, OCR i Operator AI odfiltrowują modele do jednego zadania (na przykład do generowania obrazów, generowania wideo czy embeddingów). Nowe modele będą rozpoznawane automatycznie po możliwościach, bez aktualizacji dodatku.
- **Opis postaci tylko przy pierwszym pojawieniu się**: AI opisuje wygląd każdej postaci tylko raz, gdy pojawia się w wideo po raz pierwszy. Później podaje już samo imię, więc opisy nie powtarzają się w kolejnych fragmentach, a narracja zostaje świeża i naturalna.
- **Jeden folder na dane**: wszystkie pliki danych dodatku (historia, seriale, etykiety, postęp OCR, pamięć podręczna i dzienniki) zostały przeniesione do jednego folderu `VisionAssistant` w katalogu konfiguracji NVDA.
- **Wygodniejszy zapis wideo**: przy zapisie plików SRT lub MP3 okno zapisu otwiera się domyślnie w folderze wideo źródłowego, niezależnie od tego, czy wideo otwarto przez okno wyboru pliku, czy skrótem Shift+V z Eksploratora.
- **Usuwanie dokumentów z zapamiętanym tekstem lub bez niego**: okno historii (`Control + H`) daje teraz dwa sposoby usunięcia dokumentu. Po naciśnięciu Delete można wybrać **Usuń tylko z historii** albo **Usuń z historii razem z zapamiętanym tekstem**. Druga opcja kasuje zapamiętany tekst OCR tego dokumentu, więc przy następnym otwarciu zostanie on zeskanowany od nowa. To przydaje się po nieudanym skanie. Pole **Nie pytaj ponownie** zapamiętuje wybór na przyszłość. Dane do wznowienia przerwanych operacji nigdy nie są ruszane.
- **Pamięć podręczna OCR w czytniku dokumentów osobna dla każdego silnika i uzupełniana**: zapamiętany tekst OCR jest teraz przechowywany osobno dla każdego silnika OCR, więc po zmianie silnika dokument zawsze skanuje się nowym silnikiem, zamiast odtwarzać stary wynik. Przy ponownym otwarciu dokumentu znów pojawia się okno zakresu stron (z ostatnim wyborem). Zeskanowane już strony są używane od razu, a skanowane są tylko brakujące. Pamięć podręczna uzupełnia się strona po stronie zamiast się nadpisywać, więc każdy przeczytany zakres zostaje na później.
- **Kompresja PDF w czytniku dokumentów**: w oknie zakresu stron czytnika dokumentów doszła opcja **Kompresuj strony PDF przed przetwarzaniem**. Przy wysyłaniu do Gemini lub Mistral dużych albo zeskanowanych w wysokiej rozdzielczości dokumentów PDF strony są automatycznie zmniejszane i ponownie kompresowane. To mocno zmniejsza wysyłane dane, przyspiesza przetwarzanie i zapobiega przekroczeniu czasu połączenia. Opcja jest domyślnie wyłączona i znika przy silniku Chrome oraz u dostawców przyjmujących obrazy w base64.
- **Osobny sposób podania wyniku dla każdego polecenia**: każde polecenie niestandardowe może teraz osobno decydować, jak podaje wynik. W edytorze polecenia do wyboru są: **Ustawienie globalne**, **Kopiuj do schowka**, **Tryb bezpośredni (komunikat NVDA)**, **Kopiuj do schowka i tryb bezpośredni** albo **Okno czatu**. Dzięki temu jedne polecenia mogą od razu odczytać wynik bez otwierania okna, a inne otworzyć pełny czat.
- **Nowe zmienne poleceń (`[currentURL]` i `[text]`)**: polecenia niestandardowe obsługują teraz `[currentURL]`, czyli adres bieżącego dokumentu w Google Chrome, Mozilla Firefox i Microsoft Edge, oraz `[text]`, czyli całą zawartość aktywnego pola edycji (z pominięciem chronionych pól haseł).
- **Przebudowane pobieranie wideo z Twittera/X**: po awarii zewnętrznego narzędzia pobierającego znów działa pobieranie i analiza wideo z Twittera/X. Wideo jest teraz wyciągane przez FixTweet API, które pobiera strumienie MP4 w najwyższej jakości prosto z serwerów Twittera. Zapasowo działa TwitSave, obsługiwane jest też proxy.
- **Naprawione pobieranie wideo z Instagrama**: po zmianach formularza w zewnętrznej usłudze pobierającej znów działa pobieranie i analiza rolek i filmów z Instagrama.
- **Poprawki i wydajność**: Naciśnij i mów odpowiada w chwili naciśnięcia klawisza. Asystent głosowy nie zaczyna już odpowiedzi w połowie zdania. Obserwator nie opisuje już poprzedniego obrazu. Lista głębi myślenia pokazuje tylko to, co dany model naprawdę obsługuje. Operator AI umie też przewijać w lewo i w prawo. Naprawiono błąd `AttributeError` przy analizie wideo z sieci. Polecenia niestandardowe bez zaznaczonego tekstu nie wstawiają już przypadkiem do zapytań AI tytułów okien z tła.

## Zmiany w wersji 2026.09.01

- **Historia (Control + H)**: warstwa poleceń zawiera teraz okno **Historii** (`Control + H`), które wypisuje wcześniejsze czaty i dokumenty, z filtrami Wszystko, Czaty i Dokumenty. Możesz otworzyć ponownie dowolny czat wraz z całą rozmową — załączone pliki dołączają się automatycznie — albo wrócić do dokumentu i czytać dalej. Naciśnij **Delete** na wybranej pozycji, aby ją usunąć, lub wyczyść wszystko naraz.
- **Ostatnie dokumenty w czytniku**: naciśnięcie **D** w warstwie poleceń pokazuje teraz najpierw ostatnio czytane dokumenty. Wybierz jeden, aby kontynuować od strony, na której skończyłeś — nawet gdy OCR już się zakończył — albo naciśnij **Otwórz plik...** (`Ctrl + O`), aby przeglądać jak dotąd.
- **Naciśnij i mów w asystencie na żywo**: przejmij pełną kontrolę nad rozmowami na żywo. Włącz opcję **Naciśnij i mów** w nowej karcie ustawień asystenta na żywo i przypisz dowolny klawisz — nawet sam modyfikator, taki jak `lewy Ctrl`. Przytrzymaj klawisz, aby mówić, i zwolnij go po zakończeniu; każdemu naciśnięciu i zwolnieniu towarzyszy krótki sygnał. Odpowiedni przełącznik pojawia się też w samym oknie asystenta, więc możesz przechodzić między trybem naciśnij i mów a otwartym mikrofonem bez opuszczania rozmowy.
- **Gemini 2.5 Flash z natywnym dźwiękiem**: asystent na żywo obsługuje teraz model natywnego dźwięku Gemini 2.5 Flash (`gemini-2.5-flash-native-audio-preview-12-2025`), zapewniający naturalne rozmowy głosowe o małym opóźnieniu. Możesz go wybrać w **Ustawieniach → Zaawansowane kierowanie modeli → Model asystenta na żywo (tylko Gemini)** albo zostawić \"Auto\", aby korzystać z modelu zalecanego.
- **Kopia zapasowa i przywracanie ustawień**: w karcie **Zaawansowane** pojawił się rozbudowany system kopii zapasowych. Możesz zapisać wszystkie ustawienia dodatku — w tym klucze API, modele, polecenia niestandardowe i preferencje — do jednego pliku JSON, a potem odtworzyć je w dowolnej chwili, na dowolnym komputerze albo po ponownej instalacji NVDA. Przy tworzeniu kopii wybierasz jej zakres: **Wszystko** (ustawienia, własne etykiety, postęp OCR i historia) albo **Tylko ustawienia**.
- **Bezpośrednie czytanie plików tekstowych i HTML**: czytnik dokumentów otwiera teraz wprost pliki tekstowe (`.txt`) oraz HTML (`.html`, `.htm`). Automatycznie rozpoznaje kodowanie pliku, usuwa skrypty i zbędne formatowanie oraz dzieli treść na czytelne strony — potrafi też ponownie wczytać własne wyeksportowane pliki z zachowaniem podziału na strony — więc przeczytasz je od razu, bez OCR i bez przetwarzania przez AI.
- **Gemini Live jako synteza mowy w czytniku**: przycisk \"Generuj dźwięk\" obsługuje teraz Gemini Live, czyli strumieniową syntezę mowy o wysokiej jakości i naturalnym tempie. Gdy aktywnym dostawcą jest Gemini, możesz wybrać w czytniku między standardową syntezą a Gemini Live, a wybór zostanie zapamiętany.
- **Skróty poleceń niestandardowych:** każdemu poleceniu niestandardowemu można przypisać własny skrót bezpośrednio w menedżerze poleceń. Naciśnij klawisze, aby je zapisać. Nadaj poleceniu własny klawisz lub kombinację, aby uruchamiać je natychmiast, automatycznie przechwytując bieżące zaznaczenie lub kontekst, bez żadnych dodatkowych kroków.
- **Nawigacja po wiadomościach czatu**: przejrzyj każdą rozmowę bez użycia rąk. W dowolnym oknie czatu (czat bezpośredni, czat z dokumentem, dopracowywanie i inne) naciśnij `Alt + strzałka w dół`, aby usłyszeć następną wiadomość, a `Alt + strzałka w górę`, aby usłyszeć poprzednią — z wyraźnymi przedrostkami \"Ty\" i \"AI\" oraz zapowiedzią granic \"Pierwsza wiadomość\" i \"Ostatnia wiadomość\".
- **Kopiowanie wiadomości czatu (Alt + C)**: przeglądając rozmowę klawiszami `Alt + strzałki`, naciśnij `Alt + C`, aby skopiować bieżącą wiadomość do schowka — z uwzględnieniem ustawienia czyszczenia znaczników Markdown — wraz z potwierdzeniem głosowym.
- **Instrukcja czatu bezpośredniego**: czat bezpośredni (`Shift+C`) ma teraz własną, edytowalną instrukcję systemową — \"Instrukcja czatu bezpośredniego\" — która ustala osobowość asystenta i język odpowiedzi dla każdej rozmowy. Możesz ją zmienić w karcie poleceń domyślnych w menedżerze poleceń.
- **Przechodzenie między stronami kursorem w czytniku**: czytanie dokumentów wielostronicowych jest płynniejsze. Gdy w podglądzie dokumentu kursor dojdzie do ostatniego wiersza strony i naciśniesz `strzałkę w dół`, czytnik automatycznie przejdzie do następnej strony. Naciśnięcie `strzałki w górę` na początku strony wraca do poprzedniej — koniec z ręcznym przełączaniem stron podczas czytania.
- **Nowe przełączniki w szybkich ustawieniach**: kopiowanie odpowiedzi AI do schowka, wyjście bezpośrednie (bez okna czatu), czyszczenie znaczników Markdown w czacie oraz inteligentna zamiana dają się teraz włączać i wyłączać natychmiast z szybkich ustawień w warstwie poleceń.
- **Karta ustawień asystenta na żywo**: asystent na żywo ma teraz własną kartę ustawień. Opcja \"Asystent na żywo: wyjście bezpośrednie (bez okna)\" przeniosła się tu z karty połączenia, a sama karta pojawia się tylko wtedy, gdy aktywnym dostawcą jest Google Gemini lub zgodny z Gemini dostawca niestandardowy.

## Zmiany w wersji 2026.08.06

- **Etykietowanie w Eksploratorze interfejsu**: teraz można dodawać etykiety wprost do znalezionych elementów w Eksploratorze interfejsu. Doszedł przycisk „Dodaj etykietę”, a okno zostaje otwarte i utrzymuje fokus, więc kilka obiektów da się opisać jeden po drugim bez przerywania pracy.
- **Rozbudowana warstwa szybkich ustawień**: warstwa Vision Assistant (`Insert+Shift+V`) jest teraz trwała i w pełni interaktywna. Strzałkami góra i dół przechodzi się między szybkimi ustawieniami (dostawca, model, język odpowiedzi AI, model TTS), a strzałkami lewo i prawo od razu zmienia ich wartości, z krótkim komunikatem głosowym. Wybory działają natychmiast (łącznie z automatycznym włączeniem osobnego modelu dla zadania, jeśli jest potrzebny), a warstwa pozostaje aktywna przez cały czas konfiguracji.
- **Czat (`Shift+C`)**: nowe polecenie w warstwie. `Shift+C` od razu otwiera okno czatu. `Shift+C` otwiera okno czatu — czysty interfejs tekstowy do rozmowy z AI, bez potrzeby zaczynania od obrazu czy dokumentu.
- **Poprawne przywoływanie historii rozmowy**: naprawiony poważny błąd, przez który naciśnięcie `Spacji` w celu przywołania ostatniego wyniku gubiło dalszą historię rozmowy. Dodatek śledzi teraz całą rozmowę globalnie. Po zamknięciu okna i naciśnięciu `Spacji` wraca pełna historia wymiany. Działa dla czatu, analizy obrazu, rozmowy o dokumencie i tłumaczenia.
- **Opisy obrazów wplecione w tekst przy OCR**: doszła opcja, która przy OCR dokumentu wplata opis obrazu dokładnie tam, gdzie w dokumencie znajduje się ten obraz. Można ją przełączyć w ustawieniach OCR dodatku, w opcjach czytnika dokumentów przed wyodrębnieniem oraz na bieżąco w warstwie szybkich ustawień.
- **Tłumaczenie mowy (`Control+T`)**: nowa funkcja. Dyktujesz, a AI od razu tłumaczy wypowiedź i wpisuje ją jako tekst, zgodnie z ustawionym językiem źródłowym i docelowym.
- **Poprawki pobierania aktualizacji**: okno pobierania aktualizacji pokazuje teraz poprawnie postęp w procentach, a błąd, przez który po anulowaniu instalacji pojawiał się fantomowy komunikat „Pobieranie aktualizacji”, został naprawiony.
- **Poprawki pobierania eSpeak-NG**: doszedł postęp pobierania eSpeak-NG w procentach.
- **Odporność wsadowego OCR**: naprawiony błąd we wsadowym OCR plików PDF, przez który przetwarzanie zatrzymywało się, gdy aktywny klucz API wyczerpał limit w połowie pracy. Teraz dodatek sam przełącza się na kolejny dostępny klucz i kontynuuje.
- **Obsługa CAPTCHA obrazkowej**: doszła solidna obsługa rozwiązywania CAPTCHA z obrazu. Dodatek próbuje automatycznie rozwiązywać złożone zagadki obrazkowe w rodzaju hCaptcha i reCAPTCHA, co wyraźnie poprawia dostępność trudnych formularzy internetowych.
- **Przebudowana transkrypcja dźwięku**: moduł transkrypcji został napisany od nowa i obsługuje teraz zarówno pliki dźwiękowe, jak i wideo. Ma trzy tryby pracy: „Transkrybuj (język oryginału)”, „Transkrybuj i przetłumacz (język docelowy)” oraz nowy „Zdubbinguj i przetłumacz (język docelowy)” — ten ostatni dostępny wyłącznie w Gemini, tworzy przetłumaczoną ścieżkę głosową oryginalnej wypowiedzi.
- **Numery stron w czytniku dokumentów**: doszło ustawienie, które włącza i wyłącza numery stron oraz separatory w dokumentach wielostronicowych. Opcja jest w ustawieniach głównych i w warstwie szybkich ustawień. Działa zarówno przy eksporcie do pliku tekstowego i HTML, jak i w oknie „Pokaż sformatowane”, dzięki czemu połączone dokumenty czyta się bez przerw.
- **Gemini Live TTS bez limitu dla opisów wideo**: przy tworzeniu zsynchronizowanej narracji dźwiękowej (MP3) do filmów można teraz wybrać silnik głosu „Gemini Live TTS”. Korzysta on z Gemini Live API i tworzy wysokiej jakości audiodeskrypcję bez ograniczeń długości ani liczby znaków.
- **Modularyzacja kodu**: struktura dodatku została przebudowana z jednego pliku na architekturę wielomodułową, co ułatwia utrzymanie.
- **Sylwester**
- **Globalny dziennik w osobnym pliku**: doszedł opcjonalny globalny dziennik pod nową zakładką ustawień „Zaawansowane”. Zapisuje zdarzenia, ruch do API i błędy ze wszystkich modułów dodatku do osobnego pliku (`vision_assistant.log`). Obsługuje poziomy szczegółowości (diagnostyka, informacje, ostrzeżenia, błędy) i automatyczne przechowywanie (od godziny do 90 dni), a plik można otworzyć lub wyczyścić wprost z ustawień. Bez wpływu na wydajność i bez zaśmiecania dziennika NVDA.
- **Postęp wysyłania do Gemini**: doszły komunikaty o postępie w procentach przy wysyłaniu dużych plików (wideo, dźwięk, dokumenty) do Google Gemini API.

## Zmiany w wersji 2026.07.15

- **Filtrowanie modeli API**: system filtrowania modeli przebudowano na czarną listę zamiast białych list. Doszły mocniejsze słowa kluczowe filtrowania (`embedding`, `bison`, `gecko`, `audio`, `realtime`, `babbage`, `moderation`, `deep`, `antigravity`, `computer`). Lista głównego modelu czatu pozostaje dzięki temu czysta i odporna na przyszłe zmiany. Wszystkie wyspecjalizowane modele są nadal dostępne w sekcji osobnego modelu dla każdego zadania.
- **Wyszukiwanie w przydziale modeli:** Wszystkie listy rozwijane osobnego modelu dla każdego zadania (OCR, STT, TTS, Operator, Wideo, Asystent głosowy) oraz wybór wariantu eSpeak są teraz przeszukiwalne. Wystarczy wpisać frazę, aby przefiltrować i znaleźć żądany model lub wariant.
- **Nowe skróty warstwy poleceń**:
  - **Nowe skróty:** ustawienia (**Alt + S**), raport kluczy z wyczerpanym dziennym limitem wraz z modelem i czasem resetu (**Alt + Q**) oraz audyt bieżącej konfiguracji modeli (**Alt + M**).
  - **Raport kluczy z wyczerpanym limitem (`Alt + Q`)**: podaje dokładną liczbę kluczy API Gemini, które przekroczyły dzienny limit, wskazuje, na którym modelu się wyczerpały, i ogłasza dokładny czas ich odnowienia.
  - **Audyt przydziału modeli (`Alt + M`)**: sprawdza i ogłasza bieżącą konfigurację osobnego modelu dla każdego zadania, czyli które modele są wybrane do wyspecjalizowanych zadań (z pominięciem ustawień domyślnych).
- **Całkowita przebudowa analizy wideo:** Analizator wideo, który wcześniej dawał jedynie podstawowy opis filmów online, robi teraz znacznie więcej. Wcześniej dawał jedynie podstawowy opis filmów online. Teraz to pełny zestaw do obróbki wideo, przygotowany z myślą o osobach niewidomych:
  - **Nagrywanie ekranu (`Control+V`)**: można teraz nagrywać bezgłośne wideo prosto z ekranu. AI przeanalizuje nagrany fragment i poda bardzo szczegółowy opis sceny, układu i akcji.
  - Doszło lokalne nagrywanie ekranu (**Control + V**) z szczegółowym opisem sceny, układu i akcji, generowanie audiodeskrypcji w formacie SRT z dopasowaniem opisów do naturalnych pauz i dosłownym OCR tekstu na ekranie, oraz zsynchronizowana narracja dźwiękowa z eksportem do MP3, z automatycznym przyciszaniem tła podczas opisów. Dodano też akcję na lokalnym pliku wideo, śledzenie postaci z globalnym słownikiem postaci oraz osobne modele wideo w przydziale modeli.
  - **Zsynchronizowana narracja dźwiękowa (eksport MP3)**: dodatek nie tylko tworzy tekstowe napisy. Potrafi zamienić audiodeskrypcję na mowę, automatycznie zmiksować ją z oryginalną ścieżką dźwiękową wideo, przyciszyć tło na czas opisów i wyeksportować gotowy, zsynchronizowany wynik do pliku MP3!
  - **Akcja na pliku wideo**: gdy fokus jest na lokalnym pliku wideo i naciśniesz skrót wideo, dodatek sam to wykryje i od razu przetworzy plik.
  - **Zaawansowane śledzenie postaci**: AI najpierw wyodrębnia postacie we wstępnym przebiegu. Buduje globalny słownik postaci i dokładnie śledzi je fragment po fragmencie, bez mylenia osób.
  - **Konfiguracja analizy wideo**: doszły nowe ustawienia rozmiaru fragmentów SRT, podpisywania postaci w napisach i zastrzeżeń.
  - **Rozszerzony przydział modeli**: w ustawieniach osobnego modelu dla każdego zadania można teraz wskazać wyspecjalizowane modele wideo (`gemini_video_model`, `custom_video_model`).
- **Zarządzanie limitami API:** Ulepszono obsługę błędów 429 (dzienny limit) przez śledzenie limitów osobno dla każdego modelu. Klucz, który wyczerpie limit na jednym modelu, jest izolowany tylko dla niego i pozostaje dostępny dla pozostałych modeli.

## Zmiany w wersji 7.0.0

- **Wznawianie niedokończonych skanów:** Dodano wznawianie w czytniku dokumentów i w akcjach na pliku. Jeśli skan zostanie przerwany, można teraz kontynuować od miejsca zatrzymania zamiast zaczynać od nowa.
- **Nowa zmienna `[screen_fg_obj]`:** Dodano zmienną do poleceń niestandardowych, która przechwytuje zrzut ekranu tylko aktywnego okna pierwszoplanowego zamiast całego ekranu.
- **Ponawianie i rotacja kluczy:** Dodatek ponawia teraz po cichu do 5 razy na tym samym kluczu przy chwilowym przeciążeniu serwera (np. „duży ruch” lub błędne odpowiedzi). Jeśli ponawianie się nie powiedzie, automatycznie przełącza na następny klucz API z listy.
- **Wykrywanie kurtyny ekranowej:** Dodano sprawdzanie, które zapobiega robieniu zrzutów ekranu, gdy kurtyna ekranowa jest aktywna (na stałe albo włączona chwilowo skrótem). Ostrzega i zatrzymuje działanie, chroniąc przed wysyłaniem czarnych obrazów i marnowaniem tokenów API.
- **Poprawki czytnika dokumentów:** Okno zakresu stron PDF wybiera teraz automatycznie domyślny język docelowy z ustawień dodatku. Ulepszono też obsługę wątków, aby zadania w tle zatrzymywały się czysto po zamknięciu czytnika.
- **Natywna integracja Mistral OCR:** Zintegrowano natywne API Document OCR firmy Mistral. Dokumenty wielostronicowe są automatycznie łączone, przesyłane i przetwarzane wsadowo przez wyspecjalizowany endpoint `/v1/ocr` Mistrala, a obrazy jednostronicowe są przetwarzane bezpośrednio, bez zbędnej konwersji do PDF.
- **Dynamiczna obsługa niestandardowych adresów URL:** Zmiana niestandardowego adresu API czyści teraz natychmiast zbuforowaną listę modeli i przywraca pole ręcznego wpisania modelu. Zapewnia to pełną zgodność z niestandardowymi endpointami (np. Cloudflare AI Gateway), które nie obsługują standardowego endpointu listy `/v1/models`.
- **Przebudowany silnik wejścia Operatora AI:** Całkowicie przepisano system symulacji myszy i klawiatury dla Operatora AI. Zastąpiono stare API `mouse_event` nowoczesnym API `SendInput` systemu Windows, co daje znacznie większą zgodność z nowoczesnymi aplikacjami, oknami chronionymi przez UAC i ekranami o wysokim DPI.
- **Naprawiono przeciąganie i upuszczanie:** Przeciąganie i upuszczanie w Operatorze AI jest teraz w pełni stabilne i niezawodne. Nowy silnik używa naturalnych krzywych wygładzania, precyzyjnego pozycjonowania kursora, zoptymalizowanego czasu i techniki muśnięcia kursorem, aby Windows i aplikacje poprawnie rozpoznawały i wykonywały gesty przeciągania bez przerywania w połowie.
- **Obsługa wielu monitorów:** Operator AI w pełni obsługuje teraz zestawy z wieloma monitorami. Ruchy i kliknięcia myszy działają poprawnie na wszystkich monitorach dzięki fladze `MOUSEEVENTF_VIRTUALDESK`, zapewniając dokładne pozycjonowanie niezależnie od tego, na którym monitorze znajduje się docelowa aplikacja.
- **Ulepszona symulacja klawiatury:** Poprawiono wprowadzanie klawiszy, aby w pełni obsługiwać klawisze rozszerzone (strzałki, Home, End, Page Up/Down, Insert, Delete i F1-F12). Zapewnia to bezbłędne działanie poleceń nawigacji i skrótów wysyłanych przez Operatora AI we wszystkich aplikacjach.
- **Obsługa obrazów HEIC/HEIF:** Dodano natywną obsługę formatów zdjęć iPhone. Można teraz bezpośrednio wybierać pliki `.heic` i `.heif` do opisu AI, OCR lub czytania dokumentów bez wcześniejszej konwersji.

## Zmiany w wersji 6.1.0

- **Asystent głosowy**: Dodano funkcję asystenta głosowego i ekranowego w czasie rzeczywistym, dostępną wyłącznie dla dostawcy Google Gemini (lub zgodnych z Gemini dostawców niestandardowych). Obejmuje interaktywną zmianę głosu i głębi myślenia bezpośrednio w oknie dialogowym, z automatycznym ponownym połączeniem po zmianie ustawień.
- **Dostawca MiniMax**: zintegrowano MiniMax jako równorzędnego dostawcę z pełną obsługą multimodalną (czat, obraz, OCR), własnym TTS z ponad 300 dynamicznymi głosami oraz automatycznym usuwaniem bloków rozumowania (np. ` thinking... response`) z odpowiedzi.
- **Tłumaczenie w czytniku dokumentów**: Naprawiono ciche niepowodzenie tłumaczenia u osób korzystających z NVDA w językach innych niż angielski, dbając o to, by do Google Translate trafiał standardowy dwuliterowy kod języka zamiast zlokalizowanej nazwy.
- **Ponawianie skanowania wsadowego PDF**: Wprowadzono zoptymalizowaną, osobną i cichą logikę ponawiania przy skanowaniu wsadowym dokumentów PDF, aby zapobiec zbędnym przesłaniom i uniknąć uciążliwych okienek z błędami podczas ponawiania.
- **Status czytnika dokumentów**: Naprawiono błąd, przez który ogólny status dodatku (sprawdzany przez `I`) pozostawał zatrzymany na „Rozpoczęto przetwarzanie wsadowe” podczas długiego skanowania dokumentów.
- **Naprawiona awaria wątkowania**: Naprawiono poważną awarię (`IsMain() failed in wxTimerImpl`) przy otwieraniu dokumentów z wątku działającego w tle, przenosząc kolejkę wywołań GUI na `wx.CallAfter`.

## Zmiany w wersji 6.1.2

- **Wstępne sprawdzanie duplikatów etykiet**: Naprawiono błąd w pojedynczym etykietowaniu, w którym sprawdzanie duplikatów używało starych kluczy współrzędnych, przez co NVDA wysyłał zduplikowane zapytania AI dla już oznaczonych obiektów zamiast odczytać istniejącą etykietę.
- **Czat z dokumentem dla dostawców innych niż Gemini**: Naprawiono zbyt rygorystyczne sprawdzanie klucza API w czacie z dokumentem (`on_ask`), aby na OpenAI, Groq lub lokalnych dostawcach niestandardowych (jak Ollama) dało się rozmawiać z dokumentami bez blokady.
- **Szybkie tłumaczenie OCR w Chrome**: Przywrócono darmowe API tłumaczenia bez klucza dla OCR w Chrome. Tłumaczenie wyodrębnionego tekstu pomija teraz Gemini AI, oszczędzając limity API i przyspieszając proces tłumaczenia.
- **Filtr alfanumeryczny CAPTCHA**: Poprawiono logikę filtrowania w rozwiązywaniu CAPTCHA, aby znaki niealfanumeryczne były prawidłowo usuwane we wszystkich sytuacjach.
- **Aktualizacja pomocy poleceń**: Poprawiono w menu pomocy skrót do raportowania stanu z `L` na `I` oraz dodano do listy oba polecenia etykietowania (`L` i `Shift+L`).

## Zmiany w wersji 6.1.1

- **Poprawka myślenia w modelach Gemma 4**: Naprawiono błąd w modelach Gemma 4, w którym cały wewnętrzny proces myślenia był wyświetlany jako finalna odpowiedź, lub w którym wyłączenie myślenia skutkowało pustymi odpowiedziami. Dodatek poprawnie wyodrębnia teraz tylko czysty, finalny tekst odpowiedzi.
- **Wsadowy OCR z Eksploratora plików**: Teraz można zaznaczyć wiele zdjęć lub plików PDF bezpośrednio w Eksploratorze plików Windows i wsadowo wyodrębnić z nich tekst lub je przeanalizować. Dodatek automatycznie odfiltruje i przetworzy tylko obsługiwane formaty plików.

## Zmiany w wersji 6.5.0

- **Uniwersalna integracja lokalnej AI (Konfiguracja lokalnej AI)**: Dodano nowy przycisk **„Konfiguracja lokalnej AI”** w ustawieniach niestandardowego dostawcy. Teraz można od razu automatycznie skonfigurować lokalne silniki AI, w tym **Ollama**, **LM Studio**, **Jan.ai** i **KoboldCPP**.
- **Ominięcie lokalnego proxy**: Przebudowano logikę połączenia z zaawansowanym mechanizmem omijania proxy. Dodatek całkowicie omija systemowe proxy Windows przy połączeniach lokalnych, dzięki czemu połączenie z lokalną AI jest stabilne nawet przy aktywnym VPN lub trybie TUN.
- **Bardzo stabilne etykietowanie AI (v2)**: Zastąpiono klucze oparte na bezwzględnych współrzędnych ekranu zaawansowanym, hybrydowym systemem **sygnatur obiektów**. Etykiety opierają się teraz na identyfikatorach programowych (UIA **AutomationId** lub Win32 **ControlID**) oraz współrzędnych względem okna, dzięki czemu są one całkowicie odporne na zmianę rozmiaru, przesuwanie, zmianę monitora czy skalowanie okna.
- **Płynna automatyczna migracja etykiet**: Aktualizacja jest całkowicie przezroczysta. Dodatek automatycznie przeniesie starsze etykiety oparte na współrzędnych do nowego, stabilnego formatu sygnatur w tle przy pierwszym ustawieniu fokusu, bez utraty danych.

## Zmiany w wersji 6.0

- **etykietowanie AI**: Teraz można trwale nadawać etykiety nienazwanym przyciskom i ikonom za pomocą AI. Naciśnij **L**, by oznaczyć bieżący obiekt nawigatora (obsługa zarówno fokusu Tab, jak i nawigacji obiektowej), lub **Shift+L**, by przeskanować i oznaczyć całą aplikację naraz.
- **Zarządzanie etykietami**: Nowe, w pełni dostępne okno Menedżer etykiet (przez **Shift+L**, jeśli etykiety istnieją) pozwala przeglądać, zmieniać nazwy i zbiorczo usuwać etykiety.
- **Bezpośrednia analiza pliku (z pominięciem okna dialogowego)**: Dodatek wykrywa, czy fokus znajduje się na pliku PDF lub graficznym w Eksploratorze Windows. Naciśnięcie **F (Akcja na pliku)** lub **D (Czytnik dokumentów)** na zaznaczonym pliku natychmiast go przetworzy, pomijając standardowe okno „Otwórz”.

## Zmiany w wersji 5.6

- **Dodano silnik OCR „Wyodrębnij tekst (offline)”:** Teraz można wyodrębniać tekst bezpośrednio z plików PDF z warstwą tekstową, bez zużywania kredytów AI, co daje znaczne przyspieszenie i większą prywatność dokumentów tekstowych.
- **Lepsza dokładność Eksploratora interfejsu:** Ulepszono prompt eksploratora, by trafniej rozpoznawał typy elementów (np. element listy) i precyzyjnie raportował stany takie jak „(zaznaczony)”, „(wybrany)” albo „(rozwinięty)”, pomijając jednocześnie komponenty systemu Windows jak pasek zadań i zegar.
- **Przypomnienie o konfiguracji po instalacji:** Dodano powiadomienie po instalacji, które prowadzi do menu ustawień, by skonfigurować klucze API i preferencje.

## Zmiany w wersji 5.5.2

- **Naprawa błędu wpisywania w Operatorze AI:** Rozwiązano błąd, w którym litera „v” była wpisywana zamiast wklejania tekstu na niektórych systemach. Poprawka usuwa konflikty czasowe występujące przy dużym obciążeniu systemu.
- **Większa stabilność:** Dodano solidną obsługę błędów dla operacji na schowku, aby zapobiec awariom dodatku, gdy schowek systemowy jest tymczasowo zablokowany przez inne aplikacje.
- **Optymalizacja czasu reakcji:** Dostosowano wewnętrzne opóźnienia zdarzeń klawiatury w celu zapewnienia większej niezawodności na różnych prędkościach systemowych i lepszej zgodności z zewnętrznymi menedżerami schowka.

## Zmiany w wersji 5.5 (Aktualizacja automatyzacji)

- **Operator AI (Sterowanie autonomiczne - Shift+A):** To perła w koronie wersji 5.5. Vision Assistant Pro przeszedł z biernego asystenta w Twojego osobistego **Operatora AI**. Nie tylko opisuje ekran, lecz przejmuje sterowanie.
  - _Jak to działa:_ Możesz teraz wydawać AI instrukcje słowne, aby obsługiwała Twój komputer. Na przykład w całkowicie niedostępnej aplikacji, gdzie czytnik ekranu milczy, możesz nacisnąć **Shift+A** i wpisać: _„Kliknij przycisk Ustawienia”_ lub _„Znajdź pole wyszukiwania, wpisz 'Najnowsze wiadomości' i naciśnij enter.”_ AI wizualnie identyfikuje elementy, przesuwa kursor i wykonuje zadanie za Ciebie.
  - _Uwaga o wydajności:_ Funkcja jest zoptymalizowana dla **Gemini 3.0 Flash (Preview)**, dostarczając niezwykle szybkich i inteligentnych odpowiedzi, które poradzą sobie nawet z najbardziej złożonymi układami interfejsu.
  - **⚠️ Ostrzeżenie o zużyciu API:** Ponieważ Operator AI musi „widzieć” dokładnie to, co się dzieje, aby działać precyzyjnie, wysyła zrzut ekranu w wysokiej rozdzielczości na każdym kroku. Częste używanie znacznie szybciej zużyje Twój limit API niż standardowe zadania tekstowe.
- **Wizualny Eksplorator interfejsu (E):** Zmęczony nawigacją po „nieoznaczonych przyciskach”? Naciśnij **E**, aby uruchomić Eksplorator interfejsu. AI przeskanuje całe okno i wygeneruje listę każdego klikalnego elementu, jaki widzi: ikon, grafik i menu. Wybierz element z listy, a Operator AI kliknie go za Ciebie. To jak „warstwa dostępności” nałożona na dowolną aplikację.
- **Akcja na pliku zależna od kontekstu (F):** Klawisz „F” został gruntownie przebudowany. Nie zakłada już, że chcesz tylko OCR. Gdy wybierzesz pojedynczy obraz, zapyta o Twoją intencję: możesz wybrać **Szczegółowy opis wizualny**, aby zrozumieć scenę, lub **Strukturalne wyodrębnienie tekstu (OCR)** do czytania. Menu dostosowuje się dynamicznie do typu pliku i aktywnego silnika AI.
- **Optymalizacja rdzenia:** Wykonaliśmy głębokie czyszczenie wewnętrznej logiki dodatku, usuwając nieużywane funkcje legacy i zbędny kod. Daje to lżejsze, szybsze i bardziej niezawodne działanie.

## Zmiany w wersji 5.0

- **Wielu dostawców**: Dodano pełną obsługę **OpenAI**, **Groq** i **Mistral** obok Google Gemini. Teraz można wybrać preferowany model AI.
- **Przypisywanie modeli do zadań**: Użytkownicy natywnych dostawców (Gemini, OpenAI itp.) mogą teraz wybierać konkretne modele z listy rozwijanej dla różnych zadań (OCR, STT, TTS).
- **Adresy usług**: Użytkownicy niestandardowych dostawców mogą ręcznie wprowadzać konkretne adresy URL i nazwy modeli np. dla skonfigurowania lokalnego modelu.
- **Ukrywanie nieobsługiwanych funkcji**: Menu ustawień i interfejs czytnika dokumentów automatycznie ukrywają nieobsługiwane funkcje (np. TTS) na podstawie wybranego dostawcy.
- **Pobieranie modeli z API**: Dodatek pobiera listę dostępnych modeli bezpośrednio z API dostawcy, co umożliwia obsługę nowych modeli natychmiast po ich wydaniu.
- **Hybrydowe OCR i tłumaczenie**: Zoptymalizowano logikę, aby używać Tłumacza Google dla szybkości przy OCR Chrome oraz tłumaczenia opartego na AI przy silnikach Gemini/Groq/OpenAI.
- **Ponowne skanowanie AI**: Funkcja ponownego skanowania w czytniku dokumentów nie jest już ograniczona do Gemini. Wykorzystuje teraz aktywnego dostawcę AI do ponownego przetwarzania stron.

## Zmiany w wersji 4.6

- **Przywołanie ostatniego wyniku:** Dodano klawisz **Spacja** do warstwy poleceń, umożliwiający natychmiastowe ponowne otwarcie ostatniej odpowiedzi AI w oknie czatu, nawet gdy aktywny jest tryb bezpośredni.
- **Kanał w Telegramie:** Dodano link do oficjalnego kanału Telegram w menu Narzędzia NVDA, umożliwiając szybki dostęp do najnowszych wiadomości i aktualizacji.
- **Stabilność odpowiedzi:** Zoptymalizowano logikę tłumaczenia, OCR i rozpoznawania, aby zapewnić bardziej niezawodne działanie i płynniejsze odczytywanie wyników.
- **Lepsza dokumentacja:** Zaktualizowano opisy ustawień i dokumentację, aby lepiej wyjaśnić system przywoływania wyników i jego współdziałanie z trybem bezpośrednim.

## Zmiany w wersji 4.5

- **Menedżer poleceń:** Dodano dedykowane okno dialogowe w ustawieniach do zarządzania domyślnymi poleceniami systemowymi i poleceniami użytkownika, z pełną obsługą dodawania, edycji, zmiany kolejności i podglądu.
- **Obsługa proxy:** Rozwiązano problemy z łącznością, zapewniając prawidłowe stosowanie ustawień proxy do wszystkich żądań API, w tym tłumaczenia, OCR i generowania mowy.
- **Migracja danych:** Dodano system migracji, który automatycznie aktualizuje starsze konfiguracje poleceń do formatu JSON v2 przy pierwszym uruchomieniu, bez utraty danych.
- **Kompatybilność z NVDA 2025.1:** Ustawiono minimalną wymaganą wersję NVDA na 2025.1 ze względu na zależności biblioteczne w funkcjach czytnika dokumentów.
- **Uproszczony interfejs ustawień:** Uporządkowano interfejs ustawień, przenosząc zarządzanie poleceniami do osobnego okna dialogowego.
- **Przewodnik po zmiennych:** Dodano wbudowany przewodnik w oknach dialogowych poleceń, ułatwiający korzystanie ze zmiennych dynamicznych, takich jak [selection], [clipboard] i [screen_obj].

## Zmiany w wersji 4.0.3

- **Obsługa niestabilnego połączenia:** Dodano mechanizm automatycznych ponownych prób, aby lepiej radzić sobie z chwilowymi błędami serwera i niestabilnym połączeniem.
- **Okno tłumaczenia:** Dodano dedykowane okno dla wyników tłumaczenia. Długie tłumaczenia można teraz przeglądać wiersz po wierszu, podobnie jak wyniki OCR.
- **Zbiorczy podgląd sformatowany:** Funkcja „Podgląd sformatowany” w czytniku dokumentów wyświetla teraz wszystkie przetworzone strony w jednym uporządkowanym oknie z nagłówkami stron.
- **Szybszy OCR:** Dla dokumentów jednostronicowych pomijany jest wybór zakresu stron, co przyspiesza proces rozpoznawania.
- **Stabilność API:** Zmieniono metodę uwierzytelniania na opartą o nagłówki HTTP, eliminując błędy „Wszystkie klucze API zawiodły” powodowane przez konflikty rotacji kluczy.
- **Poprawki błędów:** Naprawiono kilka potencjalnych awarii, w tym problem przy zamykaniu dodatku oraz błąd fokusu w oknie czatu.

## Zmiany w wersji 4.0.1

- **Czytnik dokumentów:** Nowa przeglądarka PDF i obrazów z wyborem zakresu stron, przetwarzaniem w tle i nawigacją Ctrl+PageUp/Down.
- **Podmenu Narzędzia:** Dodano podmenu „Vision Assistant” w menu Narzędzia NVDA, umożliwiające szybki dostęp do głównych funkcji, ustawień i dokumentacji.
- **Konfiguracja:** Teraz można wybrać preferowany silnik OCR i głos TTS bezpośrednio w panelu ustawień.
- **Wiele kluczy API:** Dodano obsługę wielu kluczy API Gemini. Klucze można podać po jednym w wierszu lub rozdzielone przecinkami.
- **Alternatywny silnik OCR:** Dodano nowy silnik OCR, zapewniający niezawodne rozpoznawanie tekstu nawet po przekroczeniu limitów API Gemini.
- **Rotacja kluczy API:** Automatyczne przełączanie na najszybszy działający klucz API, aby obejść limity.
- **Eksport audio:** Możliwość generowania i zapisywania plików audio w formatach MP3 (128 kbps) i WAV bezpośrednio z czytnika.
- **Instagram Stories:** Dodano możliwość opisu i analizy Instagram Stories za pomocą adresów URL.
- **TikTok:** Dodano obsługę filmów TikTok, umożliwiając opis wizualny i transkrypcję audio.
- **Okno aktualizacji:** Nowy dostępny interfejs z polem tekstowym do przejrzenia zmian przed instalacją.
- **Ujednolicenie interfejsu:** Ustandaryzowano okna dialogowe plików w całym dodatku i rozszerzono polecenie „L” o raportowanie postępu w czasie rzeczywistym.

## Zmiany w wersji 3.6.0

- **System pomocy:** Dodano polecenie pomocy (`H`) w warstwie poleceń, wyświetlające listę wszystkich skrótów i ich funkcji.
- **Analiza wideo online:** Rozszerzono obsługę o filmy z **Twittera (X)**. Poprawiono wykrywanie adresów URL i stabilność.
- **Wsparcie projektu:** Dodano opcjonalne okno darowizn dla osób chcących wesprzeć dalszy rozwój projektu.

## Zmiany w wersji 3.5.0

\*   \*\*Warstwa poleceń:\*\* Wprowadzono warstwę poleceń (domyślnie `NVDA+Shift+V`), która zbiera skróty pod jednym klawiszem głównym. Na przykład zamiast `NVDA+Control+Shift+T` do tłumaczenia naciskasz teraz `NVDA+Shift+V`, a potem `T`.
\*   \*\*Analiza wideo online:\*\* Dodano analizę filmów z YouTube i Instagrama na podstawie adresu URL.

## Zmiany w wersji 3.1.0

- **Dostawca MiniMax**: Zintegrowano MiniMax jako równorzędnego dostawcę z pełną obsługą multimodalną (czat, obraz, OCR), własnym TTS z ponad 300 dynamicznymi głosami oraz automatycznym usuwaniem bloków rozumowania (np. `<think>...</think>`) z odpowiedzi.
- **Kopiowanie do schowka:** Dodano ustawienie automatycznego kopiowania odpowiedzi AI do schowka.

## Zmiany w wersji 3.0

- **Nowe języki:** Dodano tłumaczenia na **perski** i **wietnamski**.
- **Rozszerzenie modeli AI:** Uporządkowano listę modeli z czytelnymi prefiksami (`[Darmowy]`, `[Pro]`, `[Auto]`), ułatwiając rozróżnienie modeli darmowych i płatnych. Dodano obsługę **Gemini 3.0 Pro** i **Gemini 2.0 Flash Lite**.
- **Stabilność dyktowania:** Znacząco poprawiono stabilność dyktowania. Dodano zabezpieczenie ignorujące nagrania krótsze niż 1 sekunda, zapobiegając halucynacjom AI i pustym błędom.
- **Obsługa plików:** Naprawiono problem z przesyłaniem plików o nazwach zawierających znaki spoza alfabetu łacińskiego.
- **Polecenia:** Poprawiono logikę tłumaczenia i ustrukturyzowano wyniki rozpoznawania.

## Zmiany w wersji 2.9

- **Dodano tłumaczenia na francuski i turecki.**
- **Podgląd sformatowany:** Dodano przycisk „Podgląd sformatowany” w oknach czatu, umożliwiający wyświetlenie rozmowy z prawidłowym formatowaniem (nagłówki, pogrubienie, kod) w standardowym oknie przeglądarki.
- **Ustawienie Markdown:** Dodano opcję „Czyść Markdown w czacie” w ustawieniach. Odznaczenie pozwala widzieć surową składnię Markdown (np. `**`, `#`) w oknie czatu.
- **Zarządzanie oknami:** Naprawiono problem z wielokrotnym otwieraniem okien „Poprawianie tekstu” lub czatu.
- **Ulepszenia UX:** ujednolicono tytuły okien wyboru pliku na „Otwórz” i usunięto zbędne komunikaty głosowe (np. „Otwieranie menu...”) dla płynniejszej pracy.

## Zmiany w wersji 2.8

- Dodano tłumaczenie na włoski.
- **Raport stanu:** Dodano polecenie (NVDA+Control+Shift+I) odczytujące bieżący stan dodatku (np. „Przesyłanie...”, „Analizowanie...”).
- **Eksport HTML:** Przycisk „Zapisz treść” w oknach wyników zapisuje teraz dane jako sformatowany plik HTML, zachowując style takie jak nagłówki i pogrubienia.
- **Interfejs ustawień:** Poprawiono układ panelu ustawień z dostępnym grupowaniem.
- **Nowe modele:** Dodano obsługę gemini-flash-latest i gemini-flash-lite-latest.
- **Języki:** Dodano nepalski do obsługiwanych języków.
- **Poprawianie tekstu:** Naprawiono błąd, przez który polecenia „Poprawianie tekstu” nie działały, gdy język interfejsu NVDA nie był angielski.
- **Dyktowanie:** Poprawiono wykrywanie ciszy, aby zapobiec błędnemu rozpoznawaniu tekstu przy braku mowy.
- **Ustawienia aktualizacji:** Opcja „Sprawdzaj aktualizacje przy uruchomieniu” jest teraz domyślnie wyłączona, zgodnie z polityką Add-on Store.
- Porządki w kodzie.

## Zmiany w wersji 2.7

- Przeniesiono strukturę projektu na oficjalny szablon dodatków NV Access, zapewniając zgodność ze standardami.
- Dodano automatyczne ponawianie prób przy błędach HTTP 429 (limit zapytań), poprawiając niezawodność w okresach dużego ruchu.
- Zoptymalizowano polecenia tłumaczenia dla wyższej dokładności i lepszej obsługi logiki „Zamień języki”.
- Zaktualizowano tłumaczenie rosyjskie.

## Zmiany w wersji 2.6

- Dodano tłumaczenie na rosyjski (podziękowania dla nvda-ru).
- Zaktualizowano komunikaty o błędach, aby lepiej informowały o problemach z łącznością.
- Zmieniono domyślny język docelowy na angielski.

## Zmiany w wersji 2.5

- Dodano polecenie OCR pliku (NVDA+Control+Shift+F).
- Dodano przycisk „Zapisz czat” w oknach wyników.
- Wdrożono pełną obsługę lokalizacji (i18n).
- Przeniesiono sygnały dźwiękowe na natywny moduł NVDA.
- Przejście na Gemini File API dla lepszej obsługi plików PDF i audio.
- Naprawiono awarię przy tłumaczeniu tekstu zawierającego nawiasy klamrowe.

## Zmiany w wersji 2.1.1

- Naprawiono problem z nieprawidłowym działaniem zmiennej [file_ocr] w poleceniach niestandardowych.

## Zmiany w wersji 2.1

- Ustandaryzowano wszystkie skróty na NVDA+Control+Shift, eliminując konflikty z układem laptopowym NVDA i skrótami systemowymi.

## Zmiany w wersji 2.0

- Wbudowany system automatycznych aktualizacji.
- Pamięć podręczna tłumaczeń, umożliwiająca natychmiastowe przywoływanie wcześniej przetłumaczonych tekstów.
- Pamięć kontekstu rozmowy w oknach czatu, umożliwiająca doprecyzowywanie wyników.
- Dedykowane polecenie tłumaczenia schowka (NVDA+Control+Shift+Y).
- Zoptymalizowano polecenia AI, aby ściślej wymuszać język docelowy.
- Naprawiono awarię powodowaną przez znaki specjalne w tekście wejściowym.

## Zmiany w wersji 1.5

- Dodano obsługę ponad 20 nowych języków.
- Dodano okno dialogowe do doprecyzowywania wyników za pomocą pytań uzupełniających.
- Dodano natywne dyktowanie.
- Dodano kategorię „Vision Assistant” w oknie Zdarzenia wejścia NVDA.
- Naprawiono awarie COMError w niektórych aplikacjach, takich jak Firefox i Word.
- Dodano mechanizm automatycznego ponawiania prób przy błędach serwera.

## Zmiany w wersji 1.0

- Pierwsze wydanie.
