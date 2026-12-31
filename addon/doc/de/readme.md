# KI Assistent pro Dokumentation

<!-- DOWNLOAD_COUNT_START --> Total Downloads: 86,051 <!-- DOWNLOAD_COUNT_END -->

**KI Assistent pro** ist ein fortschrittlicher, multimodaler KI-Assistent für NVDA. Er nutzt erstklassige KI-Engines, um intelligentes Screenreading, Übersetzungen, Sprachdiktate und Dokumentenanalysen zu ermöglichen.

_Dieses Add-on wurde zu Ehren des Internationalen Tages der Menschen mit Behinderungen für die Community veröffentlicht._

## 1. Einrichtung & Konfiguration

Wenn Sie Vision Assistant Pro zum ersten Mal ohne konfigurierte API-Schlüssel installieren, begrüßt Sie beim ersten Start nach dem Neustart von NVDA automatisch ein barrierefreier **Willkommens- & Schnellstart**-Dialog. Er stellt die Befehlsebene (`NVDA + Shift + V`) vor und ermöglicht es Ihnen, mit einem einzigen Klick einen kostenlosen Gemini-API-Schlüssel zu erstellen, die Einstellungen zu öffnen oder die Tastenkombinationen-Hilfe aufzurufen.

Um die Einstellungen zu einem späteren Zeitpunkt zu konfigurieren, rufen Sie **NVDA-Menü > Einstellungen > Einstellungen > Vision Assistant Pro** auf. Das Einstellungsfenster ist in 8 barrierefreie Reiter unterteilt: **Verbindung**, **KI-Verhalten**, **Übersetzungssprachen**, **Dokumentenleser**, **Video**, **CAPTCHA**, **Prompts** und **Erweitert**.

### 1.1 Verbindung Reiter

- **Anbieter:** Wählen Sie Ihren bevorzugten KI-Dienst. Unterstützte Anbieter sind **Google Gemini**, **OpenAI**, **Mistral**, **Groq**, **MiniMax** und **Benutzerdefiniert** (OpenAI-kompatible Server wie Ollama, LM Studio, Jan.ai oder KoboldCPP).
- **Unterstützung mehrerer API-Schlüssel:** Unterstützung für mehrere Gemini-Schlüssel (einer pro Zeile oder durch Komma getrennt).
- **Modelle abrufen:** Nachdem Sie Ihren API-Schlüssel eingegeben haben, drücken Sie diese Schaltfläche, um die aktuelle Liste der verfügbaren Modelle vom Anbieter herunterzuladen.
- **KI-Modell:** Wählen Sie das Hauptmodell aus, das für den allgemeinen Chat und die Analysen verwendet werden soll.
- **Erweitertes Modell-Routing (aufgabenspezifisch):** Wählen Sie optional über Auswahllisten eigene Modelle für OCR, STT, TTS, KI-Operator, Video und Live-Assistent. Bei Gemini werden die Modelle dynamisch und übersichtlich nach ihren Fähigkeiten sortiert.
- **Einstellungen für benutzerdefinierte Anbieter:** Konfigurieren Sie lokale oder benutzerdefinierte Endpunkte. Enthält **Lokale KI einrichten** (Ein-Klick-Konfiguration für Ollama, LM Studio, Jan.ai oder KoboldCPP) und die **Erweiterte Endpunkt-Konfiguration**.
- **Proxy-Konfiguration:** Volle Unterstützung für Tunneling und Endpunkt-Umleitung im gesamten Add-on (einschließlich Live-Assistent, Ambient Observer und TTS). Geben Sie Ihre **Proxy-URL** ein und wählen Sie Ihren **Proxy-Modus**:
  - **Automatisch erkennen:** Erkennt automatisch, ob es sich bei der URL um einen Forward-Proxy oder einen Reverse-Proxy handelt.
  - **SOCKS5-Proxy:** Erzwingt Forward-Tunneling über SOCKS5 mit Benutzername/Passwort-Authentifizierung nach RFC 1929 und Auflösung von Domainnamen.
  - **HTTP-Proxy:** Erzwingt Forward-Tunneling über einen HTTP-Proxy mit Basic-Authentifizierung.
  - **Reverse-Proxy:** Direkter Ersatz des Endpunkts für benutzerdefinierte KI-Gateways und selbst gehostete Spiegelserver (Anmeldedaten sind in diesem Modus deaktiviert).
- **Proxy-Verbindung testen:** Eine nicht blockierende Schaltfläche, die die Verbindung prüft und die Server-Latenz in Millisekunden misst (von NVDA angesagt).
- **Verbindungs- & Ausgabeoptionen:** Konfigurieren Sie Update-Prüfung beim Start, Bereinigtes Markdown im Chat, KI-Antworten in die Zwischenablage kopieren und Direkte Ausgabe (Kein Chat-Fenster).
- **Chats im Verlauf speichern:** Behalten Sie Ihre Chat-Gespräche in der Verlaufsliste.

### 1.2 Live-Assistent Reiter

- **Visueller Übersetzungsdialog:** Neues Fenster für Übersetzungsergebnisse, das zeilenweises Lesen langer Texte ermöglicht.
- **Push-to-Talk:** Schaltet den Push-to-Talk-Modus um. Wenn aktiviert, überträgt das Mikrofon Audio nur, solange Sie die zugewiesene Taste gedrückt halten.
- **Push-to-Talk-Taste:** Drücken Sie die gewünschte Tastenkombination zur Aufzeichnung des Kürzels (z. B. `F12` oder `Strg+F12`) – selbst einzelne Modifikatortasten wie `Linke Strg-Taste` werden unterstützt. Halten Sie die Taste zum Sprechen gedrückt und lassen Sie sie los, um zu beenden; ein kurzer Signalton bestätigt jedes Drücken und Loslassen.
- **Live-Diktat-Modus:** Wählen Sie zwischen **Umschalten** (Tastenkombination drücken zum Starten, erneut drücken zum Stoppen und Tippen) und **Push-to-Talk** (gedrückt halten zum Aufnehmen, loslassen zum Transkribieren und Tippen).
- **Live-Diktat-Taste:** Zeichnen Sie eine optionale dedizierte Tastenkombination für das Live-Diktat auf.
- **Telefonkamera aktivieren (Wi-Fi):** Verwenden Sie Ihr Smartphone als kabellose Kamera für den Live-Assistenten und den Ambient Observer über lokales Wi-Fi, ohne zusätzliche Apps zu installieren. Zeigt einen direkten Link zum Öffnen im Browser Ihres Smartphones an, mit Optionen zum Kopieren des Links oder Exportieren des Zertifikats.
- **Audio-Ducking (Ambient Observer):** Reduziert automatisch die Lautstärke von Hintergrundanwendungen, während das Modell im Übersetzer- oder Bildschirmüberwachungsmodus spricht, und stellt die ursprüngliche Lautstärke nach Beendigung sanft wieder her.

_Hinweis: Dieser Reiter wird nur angezeigt, wenn **Google Gemini** (oder ein Gemini-kompatibler benutzerdefinierter Anbieter) als aktiver Anbieter eingestellt ist._

### 1.3 AI Behavior Tab

- **Kreativität (Temperatur):** Steuert die Zufälligkeit und Kreativität der KI (von 0.0 bis 2.0). Niedrigere Werte sind besser für genaue Übersetzungen/OCR.

### 1.3 Übersetzungssprachen Reiter

- **Quellsprache:** Wählen Sie Ihre Standard-Eingabesprache.
- **Zielsprache:** Wählen Sie Ihre primäre Übersetzungssprache.
- **KI-Antwortsprache:** Wählen Sie die Sprache für allgemeine KI-Antworten.
- **Diktatsprache:** Wählen Sie die Sprache für die Sprachdiktatfunktion unabhängig von Ihrer Übersetzungssquellsprache.
- **Smart Swap (Intelligenter Tausch):** Tauscht Quell- und Zielsprache automatisch basierend auf der erkannten Eingabe.

### 1.4 Dokumentenleser Reiter

- **OCR-Engine:** Wählen Sie zwischen **Chrome (Schnell)** für schnelle Ergebnisse oder **KI (Erweitert)** für eine überlegene Beibehaltung des Layouts.
- **OCR-Stapelgröße:** Geben Sie die Seiten pro Anfrage an (auf 0 setzen für Einzelanfragen-Verarbeitung).
- **Bilder inline beschreiben:** Schaltet die Beschreibung von Bildern direkt im Textfluss während der Textextraktion ein oder aus.
- **Seitenzahlen exportieren:** Schaltet Seitenzahlen und Trennlinien bei mehrseitigen Dokumenten ein oder aus.
- **TTS-Stimme:** Wählen Sie Ihren bevorzugten Stimmenstil für die Audioerzeugung.
- **Dokumente im Verlauf speichern:** Behalten Sie geöffnete Dokumente in der Verlaufsliste; zwischengespeicherte OCR-Texte und Wiederaufnahmedaten bleiben ohnehin gespeichert.

### 1.5 Video Reiter

- **Video-Segmentgröße:** Dauer der Abschnitte in Minuten für die Erstellung von Audiobeschreibungen (auf 0 setzen, um die gesamte Datei auf einmal zu verarbeiten).
- **Charakterliste hinzufügen:** Option, das Charakter-Wörterbuch als ersten Untertiteleintrag einzufügen.
- **KI-Haftungsausschluss hinzufügen:** Option, einen Hinweis auf KI-Generierung am Anfang von SRT-Untertiteln einzufügen.
- **Charakter-Wörterbuch & Serienverwaltung:** Erstellen, bearbeiten, importieren und verwalten Sie Charakternamen, physische Beschreibungen und Rollen pro Serie – die KI gleicht erkannte Charaktere automatisch mit Ihrem Wörterbuch ab und fügt im Laufe neuer Episoden weitere hinzu. Ihre manuellen Notizen genießen stets Vorrang vor KI-Aktualisierungen, während physische Beschreibungen über alle Episoden hinweg aktuell bleiben.

### 1.6 CAPTCHA Reiter

- **Visuellen CAPTCHA-Löser aktivieren:** Schaltet das automatische Lösen visueller Aufgaben (hCaptcha, reCAPTCHA) ein oder aus.
- **Text-CAPTCHA-Methode:** Wählen Sie zwischen der Erfassung des **Navigator-Objekts** oder des **Vollbilds**.

### 1.7 Prompts Reiter

- **Neugestaltung der Einstellungen:** Das Einstellungsfenster wurde auf ein modernes Layout mit Reitern umgestellt.
- **Eigene Prompt-Tastenkombinationen:** Weisen Sie jedem benutzerdefinierten Prompt direkt im Prompt-Manager ein eigenes Tastaturkürzel zu. Drücken Sie die Tasten zur Aufnahme – Einzeltasten funktionieren innerhalb der Befehlsebene (und global als `NVDA + Shift + Taste`), Tastenkombinationen wie `Control + Shift + 1` funktionieren eigenständig global.
- **Ausgabeverhalten pro Prompt:** Legen Sie für jeden Prompt einzeln fest, wie sein Ergebnis ausgegeben wird (Globale Einstellung, In die Zwischenablage kopieren, Direkte Ausgabe / NVDA-Meldung, In die Zwischenablage kopieren + Direkte Ausgabe oder Chat-Fenster).

### 1.8 Erweitert Reiter & Globales Logging

Navigieren Sie zum Reiter **Erweitert**, um das globale Logging des Add-ons zu konfigurieren:

- **Dedizierte Log-Datei aktivieren:** Schaltet die Protokollierung aller betrieblichen Ereignisse, API-Anfragen und Fehler über alle Module hinweg in eine separate Datei (`vision_assistant.log`) ein.
- **Log-Level:** Wählen Sie die Detailtiefe zwischen **Debug (Alle Details)**, **Info (General Information)**, **Warning (Nur Warnungen)** und **Error (Nur Fehler)**.
- **Logs aufbewahren für:** Legen Sie automatische Aufbewahrungsfristen fest, um ältere Log-Einträge automatisch zu bereinigen (von 1 Stunde bis 90 Tage).
- **Log-Verwaltung:** Nutzen Sie **Log-Datei öffnen**, **Log-Ordner öffnen** oder **Log-Datei löschen**, um Protokolldaten direkt zu überprüfen oder zu bereinigen, ohne NVDA neu zu starten oder reguläre NVDA-Protokolle zu beeinträchtigen.
- **Einheitliches Datenverzeichnis:** Alle Datendateien des Add-ons (Verlauf, Serien, Beschriftungen, OCR-Fortschritte, Caches und Logs) werden in einem einzigen `VisionAssistant`-Ordner innerhalb Ihres NVDA-Konfigurationsverzeichnisses gespeichert – das hält Ordnung und macht manuelle Backups zum Kinderspiel.

### 1.10 Einstellungen sichern & wiederherstellen

Der Reiter **Erweitert** enthält zudem einen Bereich für **Sichern und Wiederherstellen**:

- **Sichern:** Speichert Ihre Konfiguration in einer einzelnen JSON-Datei. Beim Klick wählen Sie den Umfang: **Alles** (Einstellungen, benutzerdefinierte Beschriftungen, OCR-Fortschritte und Verlauf) oder **Nur Einstellungen**.
- **Wiederherstellen:** Lädt ein zuvor gespeichertes Backup, um Ihre Einstellungen und Daten jederzeit, auf jedem System oder nach einer NVDA-Neuinstallation wiederherzustellen. Sie werden vorab um Bestätigung gebeten, da das Wiederherstellen alle aktuellen Einstellungen und Daten ersetzt.

## 2. Befehlsebene & Tastenkombinationen

Das Erstellen eines Gemini-API-Schlüssels auf **aistudio.google.com** war bisher der schwierigste Schritt des Add-ons. Mit einem Screenreader waren die Seiten unübersichtlich, und manche Menschen konnten schlicht gar keinen Schlüssel anlegen. Der **Gemini-API-Schlüsselmanager** löst dieses Problem. Drücken Sie **G** in der Befehlsebene oder öffnen Sie **NVDA-Menü > Optionen > Einstellungen > KI Assistent pro > Verbindung** und drücken Sie **Gemini-API-Schlüssel abrufen...**.

- **Anmelden:** Wenn Sie den Manager öffnen, startet Ihr Standardbrowser direkt mit der sicheren Anmeldeseite von Google. Melden Sie sich mit Ihrem Google-Konto an – externe Werkzeuge, SDKs oder Kommandozeilen-Einrichtungen sind nicht erforderlich. Das angemeldete Konto wird stets auf der Schaltfläche **Abmelden** angezeigt.
- **Schlüssel erstellen:** Nach der Anmeldung können Sie ohne jede Vorbereitung sofort mit **Neues Projekt und Schlüssel** einen Schlüssel erstellen. Haben Sie bereits Projekte, erscheinen diese in einer einfachen Liste, in der Sie eines auswählen und **Schlüssel für ausgewähltes Projekt erstellen** drücken können.
- **Was danach passiert:** Der neue Schlüssel wird sofort in die Zwischenablage kopiert, zur späteren Verwendung im Add-on gespeichert, und Sie werden einmalig gefragt, ob er zur Schlüsselliste des Add-ons hinzugefügt werden soll. Mehr ist nicht nötig – keine Webseiten, auf denen Sie suchen müssen.
- **Mit Ihren Schlüsseln arbeiten:** **Schlüssel des ausgewählten Projekts kopieren** kopiert den Schlüssel des gewählten Projekts, **Zuletzt erstellten Schlüssel kopieren** kopiert den Schlüssel, den Sie gerade erstellt haben, und **Gespeicherte Schlüssel als CSV exportieren...** speichert alle von Ihnen erstellten Schlüssel in einer Datei.
- **Schlüssel löschen:** **Schlüssel löschen...** zeigt die Schlüssel des ausgewählten Projekts an, fragt, welcher entfernt werden soll, und bittet vor dem Löschen um Bestätigung. Ein gelöschter Schlüssel wird auch aus der Schlüsselliste des Add-ons entfernt, sodass nie ein ungültiger Schlüssel in der Rotation zurückbleibt. Auch außerhalb des Add-ons erstellte Schlüssel können gelöscht werden, sofern Ihr Konto Berechtigungen für das jeweilige Projekt hat.
- **Abmelden:** **Abmelden** entfernt die gespeicherten Anmeldeinformationen von Ihrem Computer, sodass Sie jederzeit zu einem anderen Konto wechseln können.

## 3. Chat & Verlauf

Um Tastaturkonflikte zu vermeiden, verwendet dieses Add-on eine **Befehlsebene**.

1. Drücken Sie **NVDA + Umschalt + V** (Haupttaste), um die Ebene zu aktivieren (Sie hören einen Signalton).
2. Lassen Sie die Tasten los und drücken Sie dann eine der folgenden Einzeltasten:

| Key                                                                                                                                                                                                                                             | Funktion                                                                                                                                                                                                                                                                                                                              | Beschreibung                                                                                                                                                                                                                                                                                          |
| ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| **Sprach-Übersetzung (`Strg+T`):** Neues Feature zum Diktieren von Sprache, die mittels KI sofort übersetzt und direkt an der Cursorposition eingefügt wird.                                 | **KI-Operator**                                                                                                                                                                                                                                                                                                                       | **Autonome Steuerung:** Weisen Sie die KI an, eine Aufgabe auf Ihrem Bildschirm auszuführen. Erneutes Drücken bricht die Aktion sofort ab.                                                                                                            |
| **Szenario: Sie haben ein Bild auf einer Webseite oder eine unbeschriftete Grafik in einem Dokument gefunden.**                                                                                                 | **UI-Explorer**                                                                                                                                                                                                                                                                                                                       | \|&#xA;\| **E** \| **UI-Explorer** \| **Interaktiver Klick:** Identifiziert und klickt auf UI-Elemente in jeder Anwendung.                                                                                                                                            |
| **Szenario: Sie stoßen auf unerwartete Fehler, API-Verbindungsabbrüche oder möchten lokale Server analysieren.**                                                                                                | \|&#xA;\| **T** \| Intelligenter Übersetzer \| Übersetzt Text unter dem Navigator-Objekt oder der Markierung.                                                                                                                                                                                                         | Übersetzt Text unter dem Navigator-Objekt oder der Markierung.                                                                                                                                                                                                                        |
| \|&#xA;\| **Strg + T** \| Sprach-Übersetzung \| Transkribiert, übersetzt und tippt das Ergebnis basierend auf Ihren Spracheinstellungen.                                                                                        | Übersetzung                                                                                                                                                                                                                                                                                                                           | Übersetzt den aktuellen Inhalt der Zwischenablage.                                                                                                                                                                                                                                    |
| **Szenario: Sie möchten ein langes, 50-seitiges PDF-Dokument lesen.**                                                                                                                                           | Text-Optimierer                                                                                                                                                                                                                                                                                                                       | \|&#xA;\| **R** \| Text-Optimierer \| Zusammenfassen, Grammatik korrigieren, Erklären oder **Eigene Prompts** ausführen.                                                                                                                                                              |
| Übersetzt von **BFW Würzburg** im Rahmen des Projekts "NVDA Nachhaltig"                                                                                                                                                                         | Objekt-Vision                                                                                                                                                                                                                                                                                                                         | \|&#xA;\| **V** \| Objekt-Vision \| Beschreibt das aktuelle Navigator-Objekt.                                                                                                                                                                                                         |
| \|                                                                                                                                                                                                                                              | KI Assistent pro enthält einen hochoptimierten Dokumentenleser, der für mehrseitige PDFs, komplexe Bilder und sogar iPhone-HEIC-Formate entwickelt wurde.                                                                                                                                                             | \|&#xA;\| **O** \| Vollbild-Vision \| Analysiert das gesamte Bildschirmlayout und den Inhalt.                                                                                                                                                                                         |
| **Shift + O**                                                                                                                                                                                                                                   | Send Screenshot to Chat                                                                                                                                                                                                                                                                                                               | Captures a screenshot and attaches it to the active or last chat, or starts a new chat with it if none exists.                                                                                                                                                                        |
| **Control + O**                                                                                                                                                                                                                                 | **Ambient Observer**                                                                                                                                                                                                                                                                                                                  | Starts or stops the background assistant that watches the screen or listens for audio.                                                                                                                                                                                                |
| **Visuelle CAPTCHA-Unterstützung:** Unterstützung für das automatische Lösen komplexer visueller Aufgaben wie hCaptcha und reCAPTCHA hinzugefügt.                                                               | Videoanalyse                                                                                                                                                                                                                                                                                                                          | \|&#xA;\| **Umschalt + V** \| Videoanalyse \| Analysiert lokale Videodateien oder Online-Videos von **YouTube**, **Instagram**, **TikTok** oder **Twitter (X)**.                                                                                                   |
| \|&#xA;\| **Alt + M** \| Routing-Prüfung \| Meldet die aktuell im erweiterten Modell-Routing ausgewählten KI-Modelle.                                                                                                           | Lokale Videoaufnahme                                                                                                                                                                                                                                                                                                                  | \|&#xA;\| **Strg + V** \| Lokale Videoaufnahme \| Nimmt ein lautloses Video Ihres Bildschirms auf und analysiert die Aktionen und das Layout.                                                                                                                                         |
| **Szenario: Sie sehen sich eine stumme Videoanleitung oder Animation auf Ihrem Bildschirm an.**                                                                                                                 | Dokumentenleser                                                                                                                                                                                                                                                                                                                       | \|&#xA;\| **D** \| Dokumentenleser \| Fortgeschrittener Leser für PDF, Bilder und einfache Text-/HTML-Dateien mit Seitenbereichsauswahl.                                                                                                                                              |
| Wie es funktioniert                                                                                                                                                                                                                             | **Smarte Datei-Aktion**                                                                                                                                                                                                                                                                                                               | \|&#xA;\| **F** \| **Smarte Datei-Aktion** \| Kontextabhängige Erkennung aus ausgewählten Bild-, PDF- oder TIFF-Dateien.                                                                                                                                                              |
| **Optionale Seitenzahlen im Dokumentenleser:** Neue Einstellung zum Ein- oder Ausblenden von Seitenzahlen und Trennlinien in exportierten Texten/HTML-Dateien sowie in der formatierten Ansicht.                | Medien-Transkription & Synchronisation                                                                                                                                                                                                                                                                            | \|&#xA;\| **M** \| Medien-Transkription & Synchronisation \| Transkribiert oder synchronisiert Audio-/Videodateien (MP3, WAV, MP4 usw.) in Ihre Zielsprache.                                                                   |
| **C**                                                                                                                                                                                                                                           | CAPTCHA-Löser                                                                                                                                                                                                                                                                                                                         | \|&#xA;\| **C** \| CAPTCHA-Löser \| Erfasst und löst CAPTCHAs.                                                                                                                                                                                                                        |
| **Sprach-Übersetzung (`Strg+T`):** Neues Feature zum Diktieren von Sprache, die mittels KI sofort übersetzt und direkt an der Cursorposition eingefügt wird.                                 | Direkter Chat                                                                                                                                                                                                                                                                                                                         | Öffnet eine direkte, textbasierte Chat-Oberfläche mit der KI.                                                                                                                                                                                                                         |
| **Szenario: Sie müssen ein unzugängliches CAPTCHA umgehen.**                                                                                                                                                    | Intelligentes Diktat                                                                                                                                                                                                                                                                                                                  | \|&#xA;\| **S** \| Intelligentes Diktat \| Wandelt Sprache in Text um. Drücken zum Starten, erneut drücken zum Stoppen/Einfügen.                                                                                                                                      |
| \|&#xA;\| **Umschalt + T** \| Zwischenablage-Übersetzer \| Übersetzt den aktuellen Inhalt der Zwischenablage.                                                                                                                   | **Überarbeitung der Audio-Transkription:** Das Modul unterstützt nun Audio- und Videodateien und bietet 3 Modi: Transkribieren, Transkribieren & Übersetzen sowie eine neue Sprach-Synchronfassung ("Dub and Translate", exklusiv für Gemini). | Transkribiert, übersetzt und tippt das Ergebnis basierend auf Ihren Spracheinstellungen.                                                                                                                                                                                              |
| **Szenario: Sie stoßen auf eine App voller „unbenannter Schaltflächen“.**                                                                                                                                       | **Online-Videoanalyse:** Unterstützung für **Twitter (X)** Videos hinzugefügt sowie URL-Erkennung verbessert.                                                                                                                                                                      | \|&#xA;\| **Strg + L** \| **Live-Assistent** \| **Echtzeit-Copilot (nur Gemini):** Startet oder beendet ein Live-Sprach- und Bildschirmgespräch mit dem KI-Assistenten.                                                                            |
| **Strg+A**                                                                                                                                                                                                                                      | **Erweitertes Modell-Routing (Aufgabenspezifisch):** Wählen Sie optional spezifische Modelle aus Dropdown-Listen für OCR, STT, TTS, KI-Operator, Video und Live-Assistenten-Aufgaben.                                                                                              | **Autonome Computersteuerung (nur Gemini):** Startet oder beendet eine Live-Operatorsitzung, um Bildschirm und Aktionen an die KI zu delegieren.                                                                                                   |
| **Online-Videoanalyse:** Neue Funktion zur Analyse von YouTube- und Instagram-Videos per URL.                                                                                                                   | **Gemini-API-Schlüsselmanager**                                                                                                                                                                                                                                                                                                       | **Erstellen Sie Ihren API-Schlüssel ohne Web (nur Gemini):** Öffnet den Manager, der die Anforderungen Ihres Computers einrichtet, den Browser zur Anmeldung öffnet und einen Schlüssel für das ausgewählte Projekt erstellt, kopiert oder löscht. |
| **Szenario: Sie möchten einen Film oder Videoclip mit Audiobeschreibungen ansehen.**                                                                                                                            | Statusbericht                                                                                                                                                                                                                                                                                                                         | \|&#xA;\| **I** \| Statusbericht \| Meldet den aktuellen Fortschritt (z. B. "Scannen...", "Bereit").                                                                               |
| **Szenario: Sie möchten das komplette Layout eines komplizierten Fensters oder einer unzugänglichen App verstehen.**                                                                                            | **Objekt beschriften**                                                                                                                                                                                                                                                                                                                | \|&#xA;\| **L** \| **Objekt beschriften** \| **Semantische KI-Beschriftung:** Beschriftet das aktuell fokussierte Element/Symbol dauerhaft.                                                                                                                           |
| **Eigene Prompt-Tastenkombinationen:** Weisen Sie eigenen Prompts direkt im Prompt-Manager Tastenkombinationen zu, um sie sofort mit der aktuellen Markierung oder dem Kontext auszuführen!                                     | **Beschriftungen verwalten/scannen**                                                                                                                                                                                                                                                                                                  | \|&#xA;\| **Umschalt + L** \| **Beschriftungen verwalten/scannen** \| Öffnet den Beschriftungs-Manager (falls Beschriftungen existieren) oder scannt die App nach unbenannten Elementen.                                                                           |
| Taste                                                                                                                                                                                                                                           | Nach Updates suchen                                                                                                                                                                                                                                                                                                                   | \|&#xA;\| **U** \| Update-Prüfung \| Prüft manuell auf GitHub nach der neuesten Version des Add-ons.                                                                                                                                                                                  |
| **Leertaste**                                                                                                                                                                                                                                   | Letztes Ergebnis abrufen                                                                                                                                                                                                                                                                                                              | \|&#xA;\| **Leertaste** \| Letztes Ergebnis abrufen \| Zeigt die letzte KI-Antwort in einem Chat-Dialog zur Überprüfung oder für Folgefragen an.                                                                                                                                      |
| **Fehlgeschlagene Seiten wiederholen:** Wiederholt nur diejenigen Abschnitte, die aufgrund temporärer Serverüberlastung fehlgeschlagen sind (Schaltfläche erscheint bei Bedarf automatisch). | Befehlshilfe                                                                                                                                                                                                                                                                                                                          | \|&#xA;\| **H** \| Befehlshilfe \| Zeigt eine Liste aller verfügbaren Kürzel innerhalb der Befehlsebene an.                                                                                                                                                                           |
| \|&#xA;\| **H** \| Befehlshilfe \| Zeigt eine Liste aller verfügbaren Tastenkombinationen an.                                                                                                                                   | **Verlauf**                                                                                                                                                                                                                                                                                                                           | \|&#xA;\| **Strg + H** \| **Verlauf** \| Öffnet den Verlaufsdialog mit vergangenen Chats und Dokumenten, inklusive Typ-Filtern und Löschoptionen.                                                                                                                                     |
| **Alt + G:** Erzeugt und speichert eine hochwertige Audiodatei (WAV/MP3) _(ausgeblendet, wenn der Anbieter kein TTS unterstützt)_.                                        | Einstellungen                                                                                                                                                                                                                                                                                                                         | Öffnet das Dialogfeld „Einstellungen von Vision Assistant Pro“.                                                                                                                                                                                                                       |
| **Einstellungen (`Alt + S`):** Öffnet sofort den Einstellungsdialog von KI Assistent pro.                                                                                                    | Bericht über Schlüssel mit erschöpftem Kontingent                                                                                                                                                                                                                                                                                     | \|&#xA;\| **Alt + Q** \| Bericht über erschöpfte Kontingente \| Meldet die Anzahl der Gemini-API-Schlüssel, die ihr Tageskontingent überschritten haben, sowie deren Zurücksetzungszeit.                                                                                              |
| \|&#xA;\| **Umschalt + C** \| Direkter Chat \| Öffnet eine direkte textbasierte Chat-Oberfläche mit der KI.                                                                                                                     | Routing-Audit                                                                                                                                                                                                                                                                                                                         | Meldet die KI-Modelle, die derzeit im erweiterten Routing für spezielle Aufgaben ausgewählt sind (überspringt Standardeinstellungen).                                                                                                                              |
| **Markdown-Einstellung:** Option "Bereinigtes Markdown im Chat" hinzugefügt.                                                                                                                                    | Schnelleinstellungs-Navigation                                                                                                                                                                                                                                                                                                        | \|&#xA;\| **Pfeil hoch / runter** \| Schnelleinstellung Navigation \| Wechselt zwischen Schnelleinstellungskategorien (Anbieter, Modell etc.) direkt in der Befehlsebene.                                                                          |
| **Links / Rechts**                                                                                                                                                                                                                              | Schnelleinstellung ändern                                                                                                                                                                                                                                                                                                             | \|&#xA;\| **Pfeil links / rechts** \| Schnelleinstellung ändern \| Ändert den Wert der aktuell ausgewählten Schnelleinstellung.                                                                                                                                                       |

## 5. Videoanalyse & Audiobeschreibung

Chat-Fenster und der Verlaufsdialog greifen nahtlos über alle Funktionen hinweg ineinander, sodass Sie Konversationen nachlesen und jederzeit dort weitermachen können, wo Sie aufgehört haben.

### 3.1 Tastenkombinationen für das Chatfenster

Wenn ein Chat-Fenster geöffnet ist (Direkter Chat, Dokumenten-Chat, Text-Optimierer usw.), können Sie das Gespräch mit folgenden Tasten prüfen:

- **Strg + BildAb:** Zur nächsten Seite wechseln.
- **Strg + BildAuf:** Zur vorherigen Seite wechseln.
- **Alt + C:** Kopiert die aktuell ausgewählte Nachricht in die Zwischenablage.

### 3.2 Verlauf (Strg + H)

Drücken Sie **Strg + H** in der Befehlsebene, um den **Verlauf** Ihrer bisherigen Chats und Dokumente zu öffnen, filterbar nach Typ (Alle / Chats / Dokumente). Öffnen Sie einen Chat, um die Konversation fortzusetzen – einschließlich angehängter Dateien, die automatisch erneut verknüpft werden – oder öffnen Sie ein Dokument zum Weiterlesen. Drücken Sie **Entf** auf einem Eintrag, um ihn zu entfernen, oder **Alle löschen**, um die Liste zu leeren. Bei Dokumenten fragt das System beim Löschen, ob nur der Verlaufseintrag entfernt oder auch der zwischengespeicherte OCR-Text bereinigt werden soll, damit beim nächsten Öffnen komplett frisch gescannt wird – inklusive einer Option **Nicht mehr fragen**, um Ihre Wahl zu speichern.

You can also choose what the list remembers. Sie können auch festlegen, was die Liste speichert: **Chats im Verlauf speichern** (Reiter Verbindung) und **Dokumente im Verlauf speichern** (Reiter Dokumentenleser) sind standardmäßig aktiviert und können beide über die Schnelleinstellungen umgeschaltet werden. Die Dokumentenoption betrifft nur den Verlaufseintrag – zwischengespeicherte OCR-Texte und Wiederaufnahmedaten bleiben stets erhalten.

## 4. KI-Operator - Autonome Computersteuerung

Der **KI-Operator** macht aus dem KI Assistent pro von einem passiven Leser einen aktiven Assistenten, der in Ihrem Namen mit Ihrem Computer interagieren kann. Sie können ihn bitten, den Bildschirm zu beschreiben, Fragen zu dem zu beantworten, was er sieht, oder sogar die Kontrolle zu übernehmen – Knöpfe anklicken, Elemente ziehen, Text tippen und durch Anwendungen navigieren, indem Sie ganz normale Alltagssprache verwenden.

Der größte Vorteil? Es funktioniert perfekt in absolut unzugänglicher Software. Wenn Sie in einer benutzerdefinierten Anwendung, einer Remotedesktop-Verbindung oder auf einer Website feststecken, bei der Ihr Screenreader völlig stumm bleibt, stört das den Operator nicht. Da er den Bildschirm visuell „sieht“, kann er Elemente finden, lesen und mit ihnen interagieren, die keinerlei Barrierefreiheits-Labels besitzen.

### 4.1 So funktioniert es

1. Drücken Sie **NVDA + Umschalt + V** und dann **Umschalt + A** (oder nutzen Sie die direkte Tastenkombination), um den KI-Operator-Dialog zu öffnen.
2. Tippen Sie in verständlicher Sprache ein, was Sie tun möchten (z. B. „Klicke auf die Schaltfläche Speichern“, „Was sagt die Fehlermeldung?“ oder „Benenne die Datei in endgueltig.pdf um“).
3. Die KI analysiert Ihren Bildschirm, identifiziert die relevanten Elemente und führt die Aktion aus oder liefert die Antwort. Wenn eine Aufgabe mehrere Schritte erfordert, arbeitet der Operator so lange weiter, bis sie abgeschlossen ist.
4. Drücken Sie jederzeit erneut **Umschalt + A**, um eine laufende Aktion sofort abzubrechen.

### 4.2 Unterstützte Aktionen

Der Operator versteht eine Vielzahl von Befehlen:

- **Beschreiben & Antworten:** „Beschreibe das Bildschirmlayout“ oder „Was sagt die Fehlermeldung?“
- **Klicken:** „Klicke auf die Schaltfläche Speichern“
- **Rechtsklick:** „Mache einen Rechtsklick auf die Datei“
- **Doppelklick:** „Doppelklicke auf das Dokument“
- **Ziehen & Ablegen (Drag & Drop):** „Ziehe das Dokument in den Archiv-Ordner“
- **Tippen:** „Tippe 'Hallo Welt' in das Suchfeld“
- **Scrollen:** „Scrolle dreimal nach unten“
- **Tastendruck:** „Drücke Enter“, „Drücke Tab“, „Drücke Escape“
- **Mehrschrittige Aufgaben:** „Öffne den Datei-Explorer, suche den Bericht und benenne ihn in endgueltig.pdf um“

### 4.3 Wichtige Hinweise

- **⚠️ Warnung zur API-Nutzung:** Da der Operator genau „sehen“ muss, was auf dem Bildschirm passiert, um präzise zu sein, sendet er bei jedem Schritt einen hochauflösenden Screenshot. Eine häufige Nutzung verbraucht Ihr API-Kontingent viel schneller als standardmäßige textbasierte Aufgaben.
- **Administrator-Anwendungen:** Wenn NVDA nicht mit Administratorrechten ausgeführt wird, kann der Operator möglicherweise nicht mit Fenstern interagieren, die erhöhte Rechte erfordern. Dies ist eine Sicherheitsbeschränkung von Windows, kein Fehler im Add-on.
- **Best Practices:** Um die besten Ergebnisse zu erzielen, geben Sie klare und spezifische Befehle. „Klicke auf die blaue Senden-Schaltfläche unten im Formular“ funktioniert fast immer besser als nur „Klicke auf die Schaltfläche“.

### 4.4 Live-Operator (Strg+A)

Der Ambient Observer macht Vision Assistant Pro zu Ihren Augen im Hintergrund, ganz ohne Unterhaltung: Er hört und sieht kontinuierlich mit, während Sie arbeiten, berichtet, wenn sich etwas ändert, und bleibt stumm, wenn nichts passiert.
_(Hinweis: Diese Funktion ist exklusiv für Google Gemini und Gemini-kompatible benutzerdefinierte Anbieter verfügbar)._

- **Globales & Dediziertes File-Logging:** Neues optionales Protokollierungssystem im Reiter "Erweitert" zur Aufzeichnung aller Aktionen in eine separate Datei (`vision_assistant.log`) mit konfigurierbaren Log-Levels und Aufbewahrungsfristen.
- **So funktioniert es:** Bitten Sie in Alltagssprache, zum Beispiel „Öffne Chrome und suche nach einer Website“ oder „Benenne diese Datei in endgueltig um“. Der Operator schaut auf den Bildschirm, führt die Schritte nacheinander aus und arbeitet mehrschrittige Anfragen ab, bis die Aufgabe erledigt ist.
- **Ansagen:** Jeder Schritt wird mit der eigenen Stimme des Live-Assistenten angesagt, und er teilt Ihnen mit, wenn die Aufgabe abgeschlossen ist – oder warum sie nicht ausgeführt werden konnte.
- **CAPTCHA:** Erscheint ein CAPTCHA, versucht der Operator zuerst Ihren integrierten **CAPTCHA-Löser**; kann dieser es nicht lösen, bittet er Sie, die barrierefreie Aufgabe selbst zu lösen.
- **Erweitertes Modell-Routing (Aufgabenspezifisch):** Wählen Sie optional spezifische Modelle aus Dropdown-Listen für OCR, STT, TTS, KI-Operator, Video und den Live-Assistenten.
- **Einstellungen:** Die eigene Anweisung des Operators kann im Prompt-Manager bearbeitet werden (Abschnitt **Live**, **Anweisung für Live-Operator**). Der Schalter **Live: Direkte Ausgabe (Kein Fenster)** ist auch in den Schnelleinstellungen verfügbar.

## 6. Video Analysis, Audio Description & Dialogue Subtitles

> **Note:** The Video Analysis, Audio Description, and Dialogue Subtitles features are strictly powered by the **Google Gemini** provider. Stellen Sie sicher, dass Ihr aktiver Anbieter in den Add-on-Einstellungen auf Google Gemini eingestellt ist.

Vision Assistant Pro führt leistungsstarke Videoverarbeitungsfunktionen ein, die speziell für blinde Benutzer entwickelt wurden. Es kann sowohl Online-Videos als auch lokale Bildschirmaufnahmen analysieren, um hochdetaillierte visuelle Beschreibungen bereitzustellen, gesprochene Dialog-Untertitel zu generieren und professionelle Audiobeschreibungs-Skripte (SRT) zu erstellen.

### 5.1 Lokale Bildschirmaufnahme (Strg + V)

Wenn Sie auf ein stummes Video, eine Animation oder eine Anleitung auf Ihrem Bildschirm stoßen, können Sie diese direkt aufnehmen:

1. Drücken Sie **NVDA + Umschalt + V**, um die Befehlsebene zu aktivieren, und drücken Sie dann **Strg + V**.
2. Das Add-on nimmt Ihren Bildschirm geräuschlos im Hintergrund auf.
3. Drücken Sie erneut **Strg + V**, um die Aufnahme zu stoppen.
4. Die KI analysiert den aufgenommenen Videoabschnitt und liefert eine hochdetaillierte Beschreibung der Szene, des Layouts und der Aktionen.

### 5.2 Videoanalyse (Umschalt + V)

Sie können sowohl lokale Videodateien als auch Online-Videos analysieren. Wählen Sie einfach eine lokale Videodatei im Windows Explorer aus oder kopieren Sie einen Online-Videolink in Ihre Zwischenablage. Sie können auch überall **Umschalt + V** drücken (z. B. innerhalb eines Mediaplayers), um einen Dialog zu öffnen, in dem Sie nach einer Videodatei suchen oder eine URL manuell einfügen können.

- **Unterstützte Online-Plattformen:** YouTube, Instagram, TikTok und Twitter (X).
- Die KI erkennt die lokale Datei oder die URL automatisch, verarbeitet das Video und liefert eine umfassende visuelle Beschreibung und Audio-Zusammenfassung.
- **48-Stunden-Videodatei-Cachings**: Zu Gemini hochgeladene Videos werden jetzt für 48 Stunden zwischengespeichert! Sie können SRT- oder MP3-Ausgaben für dasselbe Video ohne erneutes Hochladen regenerieren – selbst nach einem Neustart von NVDA. Der Cache ist schlüsselbewusst und wird automatisch ungültig, wenn sich Ihr API-Schlüssel ändert.

### 5.3 Erstellung von Audiobeschreibungen (SRT)

Für ein strukturierteres Erlebnis kann das Add-on professionelle Audiobeschreibungs-Skripte im Standard-SubRip-Format (SRT) generieren.

- **Smarte Pausen-Anpassung (Gap-Timing):** Die KI hört auf die Tonspur und verankert ihre visuellen Beschreibungen gezielt in natürlichen Pausen und stillen Momenten, um Überschneidungen mit Dialogen intelligent zu minimieren.
- **Charakter-Verfolgung:** Die Engine führt vorab eine Analyse durch, um Personen anhand unveränderlicher Gesichtsmerkmale zu erkennen. Sie baut ein globales Wörterbuch auf, um Charaktere über Szenen hinweg fehlerfrei zu identifizieren und zu benennen. Zudem wird der **erste Auftritt** jedes Charakters verfolgt: Seine optische Erscheinung wird nur einmalig beim ersten Auftauchen beschrieben – spätere Szenen nutzen nur noch etablierte Namen, was die Erzählung flüssig und natürlich hält.
- **Wortgetreues Text-OCR:** Jeder Text, der auf dem Bildschirm erscheint (Schilder, Telefone, Abspanne), wird streng wortgetreu zitiert.
- **Nutzung:** Um den generierten Untertitel anzuhören, legen Sie die `.srt`-Datei einfach in denselben Ordner wie Ihre Videodatei mit exakt demselben Dateinamen. Konfigurieren Sie dann Ihren Media-Player (z. B. VLC oder PotPlayer) so, dass der Untertiteltext während der Wiedergabe direkt an Ihren Screenreader oder Ihre TTS-Engine weitergeleitet wird.
- **Verbesserter Speicher-Workflow:** Beim Speichern von SRT- oder MP3-Dateien öffnet sich der Dateidialog nun standardmäßig direkt im Ordner des Quellvideos – unabhängig davon, ob Sie das Video über den Dateidialog oder per Umschalt+V aus dem Explorer geöffnet haben.

### 6.4 Erstellung von Dialog-Untertiteln (SRT)

Wenn Sie einfach nur dem folgen möchten, was gesagt wird, ohne visuelle Szenenbeschreibungen, können Sie saubere Dialog-Untertitel im Standard-SRT-Format generieren:

- **Sprach-Transkription:** Die KI konzentriert sich rein auf das Gesprochene und erfasst Unterhaltungen und Dialoge über das gesamte Video hinweg mit einem natürlichen, satzweisen Timing.
- **Untertitel übersetzen:** Wenn Sie Untertitel generieren möchten, aktivieren Sie **Untertitel übersetzen** und wählen Sie Ihre Sprache aus, um fremdsprachige Dialoge automatisch in Ihre bevorzugte Sprache zu übersetzen.
- **Automatische Namensübereinstimmung:** Der Speicherdialog schlägt automatisch denselben Namen und denselben Ordner wie Ihr Originalvideo vor, sodass Mediaplayer wie VLC oder PotPlayer die Untertitelspur beim Öffnen des Videos sofort erkennen.
- **Anpassbare Anweisungen:** Sie können im Prompt-Manager (unter der Registerkarte **Prompts** in den Einstellungen) im Bereich **Video** unter **Erstellung von Dialog-Untertiteln (SRT)** anpassen, wie Untertitel formatiert oder formuliert werden.

### 6.5 Synchronisierte Audio-Narration (MP3-Export)

Das Add-on geht über die Erstellung textbasierter SRT-Dateien hinaus und fungiert als vollständiges Werkzeug zur Erstellung von Audiobeschreibungen, indem es die Beschreibungen in Sprache synthetisiert und mit dem Video abmischt. Sie können nun **Gemini Live TTS** als Sprach-Engine wählen, welche die Gemini Live API nutzt, um hochrealistische und unbegrenzte Sprachnarrationen zu erzeugen. Beim Generieren einer MP3 für lokale Videodateien stehen Ihnen mehrere Mischmodi zur Verfügung:

- **Standard-AD (Ton mischen):** Die Narration wird direkt über den Originalton des Videos gelegt. Sie werden gefragt, ob Sie **Audio-Ducking** (Absenken der Hintergrundlautstärke während der Beschreibungen) anwenden möchten, um eine klare Verständlichkeit der Narration zu gewährleisten.
- **Erweiterte AD (Audio pausieren):** Die Engine pausiert den originalen Videoton während der Beschreibungen, sodass Sie garantiert kein einziges Wort des Originaldialogs oder der KI-Narration verpassen. Die Stille-Erkennung nutzt nun das neuronale Modell **Silero VAD** (das bei der ersten Nutzung automatisch heruntergeladen wird, genau wie ffmpeg und eSpeak) für ein präzises Pausen-Timing – wodurch natürliche Dialogpausen zuverlässig von Musik und Hintergrundgeräuschen unterschieden werden.
- **YouTube-Videos:** Bei YouTube-Quellen (die nicht lokal heruntergeladen werden) enthält der MP3-Export ausschließlich die synchronisierte KI-Stimmspur ohne den Hintergrundton des Videos.

## 5. Fortgeschrittener Dokumenten- & Bildleser

Das Modul zur Audio-Transkription wurde komplett überarbeitet und unterstützt nun sowohl Audio- als auch Videodateien (MP3, WAV, MP4, MKV etc.). Drücken Sie **M** in der Befehlsebene, um eine Mediendatei auszuwählen und eine von 3 Betriebsarten zu wählen:

1. **Transkribieren (Originalsprache):** Transkribiert die gesprochene Sprache präzise in ihrer Originalsprache.
2. **Transkribieren und Übersetzen (Zielsprache):** Transkribiert die Sprache und übersetzt sie in Ihre konfigurierte Zielsprache.
3. **Synchronisieren und Übersetzen (Zielsprache) _(nur Gemini)_:** Eine leistungsstarke Funktion, die Sprache transkribiert, übersetzt und mit der TTS-Engine des Add-ons eine neu eingesprochene Audio-Synchronfassung erzeugt.

## 8. Semantische KI-Beschriftung & UI-Explorer

Der **Dokumentenleser** verwandelt Dokumente in sauberen, lesbaren Text – damit Sie von eingescannten Büchern bis hin zu Fotostapeln alles lesen, übersetzen und anhören können. Er verarbeitet mehrseitige PDFs, komplexe Bilder, iPhone-HEIC-Formate und sogar reine Text- (`.txt`) sowie HTML-Dateien (`.html`, `.htm`), die ganz ohne OCR- oder KI-Verarbeitung sofort geöffnet werden. Wenn Sie mehrere Dateien auf einmal auswählen, werden diese in Seitenreihenfolge zu einem einzigen Dokument zusammengefügt. Drei OCR-Engines stehen bereit – **Chrome (Schnell)**, **KI (Erweitert)** für hervorragenden Layouterhalt und **Keine (Textschicht extrahieren)** für durchsuchbare PDFs – wählbar unter Einstellungen → Dokumentenleser.

### Wie es funktioniert

1. Drücken Sie **NVDA + Umschalt + V** und dann **D**, um den Dokumentenleser zu öffnen – oder markieren Sie vorher eine Datei im Explorer und drücken Sie **D** / **F**, um den Dateidialog direkt zu überspringen.
2. Wählen Sie eine oder mehrere PDFs bzw. Bilddateien. Das Add-on scannt sie und sagt die Gesamtseitenzahl an.
3. Im Dialog **Optionen** wählen Sie den Seitenbereich (Von/Bis). Sie können auch **Ausgabe übersetzen** aktivieren und die Zielsprache wählen, **Bilder inline während OCR beschreiben** zuschalten oder **PDF-Seiten vor der Verarbeitung komprimieren** aktivieren, um übergroße gescannte Seiten vor dem Hochladen zu verkleinern und erneut zu komprimieren.
4. Die Textextraktion startet im Hintergrund in Stapeln. Sie können das Fenster jederzeit schließen und später fortfahren – es geht nichts verloren.
5. Sobald Seiten bereitstehen, lesen Sie diese im Viewer: blättern Sie zwischen Seiten, springen Sie zu bestimmten Seiten, stellen Sie der KI Fragen, speichern Sie den Text oder erzeugen Sie eine Audio-Sprachausgabe.

### 7.1 Stapelverarbeitung & Fortsetzen

Sie müssen ein riesiges Dokument nicht auf einmal lesen. Geben Sie einen Seitenbereich ein (z. B. `1-20`), und die KI verarbeitet alle Seiten im Hintergrund. Wenn NVDA abstürzt oder Sie den Scan unterbrechen, merkt sich das Add-on Ihren Fortschritt und bietet an, genau dort **fortzufahren**, wo Sie aufgehört haben! Vollständig gescannte Dokumente werden zudem zwischengespeichert, sodass ein erneutes Öffnen (aus den Zuletzt gelesenen Dokumenten oder über **D**) den Text sofort ohne erneutes OCR lädt, sofern sich die Quelldateien nicht geändert haben.

### 7.2 Intelligente Dateiaktion

Sie müssen das Dokument nicht immer zuerst öffnen. Markieren Sie im Explorer einfach eine PDF-, Bild- oder Text-/HTML-Datei und drücken Sie **D** (Dokumentenleser) – oder markieren Sie eine PDF- oder Bilddatei und drücken Sie **F** (Intelligente Dateiaktion) – innerhalb der Befehlsebene. Das Add-on umgeht den Dateidialog sofort und beginnt direkt mit der Verarbeitung der markierten Datei. Die Auswahl mehrerer Dateien verarbeitet diese gebündelt als ein Gesamtdokument.

### 7.3 Steuerelemente & Tastenkombinationen des Dokumentenbetrachters

Wenn das Fenster des Dokumentenlesers geöffnet ist, können Sie folgende Tastenkombinationen verwenden:

#### Tastenkombinationen

- **Strg + BildAuf:** Zur vorherigen Seite wechseln.
- **Pfeil runter / hoch:** Erreicht Ihr Cursor die letzte Zeile einer Seite, springt **Pfeil runter** zur nächsten Seite; **Pfeil hoch** am oberen Seitenrand bringt Sie zur vorherigen Seite zurück.
- **Alt + P:** **Mit Gemini Live abspielen** / Pause / Fortsetzen der Live-Streaming-Audiowiedergabe. Blättert Seiten automatisch und lautlos synchron zum Audio um.
- **Alt + X:** Live-Audiowiedergabe stoppen.
- **Alt + A:** Öffnet einen Chat-Dialog, um Fragen zum Dokument zu stellen.
- **Alt + R:** Erzwingt einen **erneuten Scan mit KI** über Ihren aktiven Anbieter.
- **Alt + G:** Eine Audiodatei generieren und speichern (WAV/MP3). Bietet Optionen für Aktuelle Seite, Alle Seiten oder einen benutzerdefinierten Seitenbereich (einseitige Dokumente werden direkt gespeichert). _(Ausgeblendet, wenn der Anbieter kein TTS unterstützt)._
- **Alt + S / Strg + S:** Speichert den extrahierten Text als TXT- oder HTML-Datei.

#### Schaltflächen & Steuerelemente

- **Gehe zu:** Wählen Sie eine beliebige Seite aus der Seitenauswahl.
- **Optionale Seitenzahlen im Dokumentenleser:** Neue Einstellung zum Ein- oder Ausblenden von Seitenzahlen und Trennlinien in exportierten Texten/HTML-Dateien sowie in der formatierten Ansicht.
- **Fehlgeschlagene Seiten wiederholen:** Wiederholt nur die Stapel, die aufgrund eines vorübergehenden Serverfehlers (z. B. hohe Auslastung) fehlgeschlagen sind. Diese Schaltfläche erscheint bei Bedarf automatisch.
- **Mit Gemini Live abspielen / Pause / Fortsetzen / Stopp:** Real-Time-Hörbuch-Streaming-Wiedergabe. Wenn Sie während der Wiedergabe oder Pause Ihr Audiowiedergabegerät in den Schnell einstellungen oder Einstellungen ändern, wird die Wiedergabe sofort auf das neue Gerät umgeleitet.
- **TTS-Stimme / TTS-Engine:** Wählen Sie die Stimme; bei Gemini können Sie zwischen **Standard-TTS** und **Gemini Live** Streaming wählen.
- **Zurück / Weiter:** Zwischen Seiten blättern (entspricht den Tastenkombinationen Strg+BildAuf/BildAb).

### 7.4 Zuletzt geöffnete Dokumente (D)

Das Drücken von **D** in der Befehlsebene listet Ihre kürzlich gelesenen Dokumente an erster Stelle auf. Wählen Sie eines aus, um an der Seite fortzufahren, auf der Sie waren – selbst wenn das OCR bereits beendet war – oder drücken Sie **Datei öffnen...** (`Strg + O`), um wie gewohnt nach einer Datei zu suchen. Sie können auch **F2** drücken (oder auf **Umbenennen** klicken), um einem beliebigen Dokument in der Liste einen benutzerdefinierten Titel zu geben.

## 9. Live-Sprachassistent

Stecken Sie in einer Anwendung fest, in der überall nur „unbenannte Schaltfläche“ angesagt wird? Die semantische KI-Beschriftungs-Engine löst dieses Problem dauerhaft.

### 8.1 Dauerhafte Objektbeschriftung (L)

Fokussieren Sie Ihren Screenreader auf eine unbenannte Grafik oder Schaltfläche und drücken Sie **L** in der Befehlsebene. Die KI schaut sich die Schaltfläche visuell an, ermittelt ihre Funktion und vergibt eine dauerhafte Beschriftung.
_Im Gegensatz zu älteren Beschriftungswerkzeugen verwendet dieses Add-on ein fortschrittliches, hybrides „Objektsignatur-System“ (AutomationId/ControlID). Ihre benutzerdefinierten Beschriftungen überstehen das Ändern der Fenstergröße, Monitorwechsel und Anwendungs-Updates!_

### 8.2 Vollständiger Anwendungs-Scan (Umschalt + L)

Drücken Sie **Umschalt + L**, um das gesamte aktive Fenster auf einmal zu scannen. Die KI findet alle unbeschrifteten Elemente und benennt sie intelligent in einem Rutsch. Sie können diese Beschriftungen später im integrierten Beschriftungs-Manager anzeigen, umbenennen oder im Stapel löschen.

### 8.3 UI Explorer (E)

Möchten Sie mit einem Element interagieren, ohne manuell dorthin zu navigieren? Drücken Sie **E**, um den UI-Explorer zu aktivieren. Die KI scannt den Bildschirm und generiert eine barrierefreie Liste aller anklickbaren Elemente (und ignoriert dabei System-Rauschen wie die Taskleiste). Wählen Sie ein Element aus der Liste, und das Add-on klickt es sofort für Sie an.

## 12. Support & Community

Der Live-Assistent macht KI Assistent pro zu einem interaktiven Echtzeit-Copiloten.
_(Hinweis: Diese Funktion ist exklusiv für Google Gemini und Gemini-kompatible benutzerdefinierte Anbieter verfügbar)._

- **Aktivierung:** Drücken Sie **Strg + L** in der Befehlsebene, um den Live-Assistenten-Dialog zu öffnen.
- **Echtzeit-Interaktion:** Sprechen Sie ganz natürlich durch Ihr Mikrofon. Die KI hört gleichzeitig auf Ihre Stimme und schaut auf Ihren aktiven Bildschirm. Sie können Fragen stellen wie „Was sehe ich hier?“ oder „Lies mir den dritten Absatz vor.“
- **Push-to-Talk:** Aktivieren Sie **Push-to-Talk** im Reiter Live-Assistent (oder schalten Sie es direkt im Live-Assistenten-Fenster um), halten Sie die zugewiesene Taste zum Sprechen und lassen Sie sie los, um abzuschließen. Das hält das Mikrofon stumm, bis Sie drücken – ideal für laute Umgebungen.
- **Webcam-Eingabe:** Aktivieren Sie das Kontrollkästchen **&Webcam verwenden** im Live-Assistenten-Fenster, um anstelle des Bildschirms Ihren Kamerafeed an die KI zu senden – fragen Sie nach physischen Gegenständen, gedruckten Texten oder Ihrer Umgebung. Ist ffmpeg noch nicht installiert, lädt das Aktivieren der Option die Komponente einmalig mit Ihrer Zustimmung herunter; die Option ist deaktiviert, wenn keine Kamera erkannt wird oder Windows-Datenschutzeinstellungen den Zugriff blockieren.
- **Anpassung:** Direkt im Dialog können Sie den Sprachstil der KI ändern (z. B. Professionell, Freundlich, Aufgeweckt) und die „Denktiefe“ anpassen, um zu steuern, wie gründlich die KI vor einer Antwort nachdenkt.

## 13. Projekt-Unterstützer

Der Ambient Observer macht KI Assistent pro zu Ihren Augen im Hintergrund – ganz ohne Gespräch: Er hört und schaut weiter zu, während Sie arbeiten, meldet, was sich ändert, und bleibt still, wenn nichts passiert.
_(Hinweis: Diese Funktion ist exklusiv für Google Gemini und Gemini-kompatible benutzerdefinierte Anbieter verfügbar)._

- **Aktivierung:** Drücken Sie **Strg+O** in der Befehlsebene, um den Dialog des Umgebungsbeobachters zu öffnen; drücken Sie diese Tastenkombination erneut, um den Beobachter zu stoppen.
- **Modi:** **Nur Audio-Übersetzung** übersetzt, was er hört, **Nur Bildschirm beobachten** meldet Änderungen auf dem Bildschirm, und **Nur Webcam beobachten** öffnet das Live-Assistenten-Fenster mit Ihrer Kamera und Push-to-Talk, sodass Sie Fragen zu dem stellen können, was die Kamera sieht.
- **Audioquelle:** Wählen Sie im Audiomodus, ob Ihr **Mikrofon** oder der **Systemton (Loopback)** übersetzt werden soll. Die kleine Loopback-Bibliothek wird bei der ersten Nutzung einmalig mit Ihrer Zustimmung heruntergeladen.
- **Kontext:** Für den Bildschirm- und den Webcam-Modus können Sie optional eine Angabe unter **Was ich gerade tue** wählen (zum Beispiel einen Film ansehen, einem Meeting oder Anruf folgen, ein Etikett lesen oder Ihr Aussehen überprüfen), um die Meldungen gezielter zu machen; Sie können auch einen eigenen Kontext eintippen.
- **Meldungen:** Das Add-on vergleicht jedes neue Bild mit dem vorherigen und sendet es nur dann an die KI, wenn sich das Bild tatsächlich verändert hat – ein unveränderter Bildschirm kostet Sie also keine Anfragen. Die KI meldet dann nur Neues und wiederholt sich nie.
- **Begrüßung:** Außer im Übersetzungsmodus begrüßt Sie der Observer beim Start kurz, damit Sie wissen, dass er zuhört.
- **Einstellungen:** Legen Sie unter **Einstellungen > Live-Assistent** den **Observer-Modus**, das **Bildintervall** (1 bis 10 Sekunden) und den **Meldestil** (kurz oder ausführlich) fest. Die Observer-Anweisung und jeder Kontexttext können im Prompt-Manager bearbeitet werden (Abschnitt **Ambient**).

## 10. Eigene Prompts & Variablen

Sie können Prompts unter **Einstellungen > Prompts > Prompts verwalten...** verwalten.

- **Filter:** Der Reiter **Standard-Prompts** hat über der Prompt-Liste eine **Filter**-Liste, die **Alle** Prompts oder jeweils nur einen Abschnitt anzeigt (zum Beispiel **Ambient**), damit auch lange Listen übersichtlich bleiben.

### Eigene Prompt-Tastenkombinationen

Weisen Sie benutzerdefinierten Prompts direkt im Prompt-Manager ein eigenes Tastaturkürzel zu, um sie sofort mit der aktuellen Auswahl oder dem Kontext auszuführen:

- **Befehlsebene:** Einführung der Befehlsebene (Standard: `NVDA+Umschalt+V`), um Kürzel unter einer Haupttaste zu gruppieren.
- **Tastenkombination** (z. B. `Strg + Umschalt + 1`, `Alt + P` oder `Einfügen + 1`): Funktioniert eigenständig global.

### Ausgabeverhalten pro Prompt

Jeder benutzerdefinierte Prompt kann individuell festlegen, wie sein Ergebnis ausgegeben wird:

- **Globale Einstellung:** Folgt der allgemeinen Ausgabeeinstellung im Reiter Verbindung (Direkte Ausgabe oder Chat-Fenster).
- **In die Zwischenablage kopieren:** Kopiert die KI-Antwort direkt in die Zwischenablage, ohne ein Fenster zu öffnen.
- **Direct Output (NVDA message):** Speaks/brailles the AI response directly via NVDA speech.
- **In die Zwischenablage kopieren und Direkte Ausgabe:** Kopiert die Antwort in die Zwischenablage und gibt sie direkt aus.
- **Chat-Fenster:** Öffnet das Ergebnis immer in einem interaktiven Konversationsfenster.

### Unterstützte Variablen

- `[selection]`: Aktuell markierter Text.
- `[text]`: Gesamter Textinhalt des aktuell fokussierten Eingabefelds (geschützte Passwortfelder werden automatisch ignoriert).
- `[currentURL]`: URL der Webseite oder des Dokuments aus unterstützten Webbrowsern (Chrome, Edge, Firefox).
- `[clipboard]`: Inhalt der Zwischenablage.
- `[clipboard_image]`: Aktuell in der Zwischenablage befindliches Bild.
- `[screen_obj]`: Screenshot des Navigator-Objekts.
- `[screen_fg_obj]`: Screenshot des aktiven Vordergrundfensters.
- `[screen_full]`: Vollbild-Screenshot.
- `[file_ocr]`: Bild-/PDF-Datei für Textextraktion auswählen.
- `[file_read]`: Dokument zum Lesen auswählen (TXT, Code, PDF).
- `[file_audio]`: Audiodatei zur Analyse auswählen (MP3, WAV, OGG).
- `[ambient_screen]`: Startet eine fortlaufende Bildschirmbeobachtung im Hintergrund.
- `[ambient_webcam]`: Startet eine fortlaufende Webcam-Beobachtung im Hintergrund (berücksichtigt die Push-to-Talk-Einstellung).
- `[ambient_audio]`: Startet eine Live-Übersetzungssitzung des Audio-Observers.
- `[loopback]`: Verwendet die Systemtonwiedergabe als Tonquelle (für `[ambient_audio]`).
- `[mic]`: Verwendet das Mikrofon als Tonquelle (für `[ambient_audio]` und `[ambient_webcam]`).
- `[brief]`: Setzt den Meldestil des Observers auf kurz (ein Satz).
- `[detailed]`: Setzt den Meldestil des Observers auf ausführlich (2–3 Sätze).
- `[lang:code]`: Legt den Sprachcode der Zielsprache für die Audio-Übersetzung fest (z. B. `[lang:fa]`, `[lang:en]`).
- `{target_lang}`: Aktuelle Zielsprache.
- `{source_lang}`: Aktuelle Quellsprache.
- `{response_lang}`: Aktuelle KI-Antwortsprache.
- `{swap_target}`: Ausweichsprache für die intelligente Übersetzung mit automatischem Tausch.
- `{swap_instruction}`: Anweisungsblock für die intelligente Übersetzung mit automatischem Tausch.

_Hinweis zu Ambient-Prompts:_ Prompts mit Ambient-Variablen funktionieren als Umschalter – wird das Kürzel bei laufender Sitzung gedrückt, endet diese sofort. Unverträgliche Kombinationen (etwa statische Screenshot-Variablen wie `[screen_full]` zusammen mit Ambient-Modi, mehrere Ambient-Modi gleichzeitig oder zusätzliche Prompt-Anweisungen bei `[ambient_audio]`) werden beim Speichern streng geprüft und verhindert.

## 11. Praktische Anwendungsfälle (Welche Funktion soll ich nutzen?)

KI Assistent pro ist vollgepackt mit fortschrittlichen Werkzeugen. Hier sind einige häufige Szenarien, die Ihnen bei der Auswahl der richtigen Funktion helfen:

- _Lösung:_ Drücken Sie **O** (Vollbild-Vision). Die KI analysiert den gesamten Bildschirm und beschreibt genau, wo Elemente, Texte und Schaltflächen positioniert sind.

- _Lösung:_ Bewegen Sie Ihr Navigator-Objekt auf die Grafik und drücken Sie **V** (Objekt-Vision). Die KI beschreibt speziell, was dieses Bild enthält.

- _Lösung:_ Drücken Sie **Umschalt + V** auf Ihrem Video und wählen Sie **„Audiobeschreibung generieren (SRT-Datei)“**. Wenn der Vorgang abgeschlossen ist, klicken Sie auf **„Synchronisierte Sprachausgabe generieren (MP3)“** und wählen Sie **„Erweiterte AD“**. Das Add-on erstellt eine Tonspur, die den Filmdialog intelligent pausiert, um die visuellen Szenen zu beschreiben.

- _Lösung:_ Drücken Sie **L**, um die spezifische Schaltfläche mithilfe von KI dauerhaft zu beschriften. Oder drücken Sie **Umschalt + L**, um das gesamte Fenster auf einmal zu scannen und zu beschriften. Wenn Sie nur schnell auf etwas klicken möchten, drücken Sie **E** (UI-Explorer), um eine Liste aller anklickbaren Elemente zu erhalten.

- _Lösung:_ Drücken Sie **C** (CAPTCHA-Löser). Die KI erfasst das CAPTCHA automatisch, löst es und trägt die Antwort in das richtige Feld ein.

- _Lösung:_ Drücken Sie **D** (Dokumentenleser), stellen Sie Ihren Anbieter auf Google Gemini ein und geben Sie den Seitenbereich `1-50` ein. Das Add-on extrahiert den Text im Hintergrund fehlerfrei.

- _Lösung:_ Drücken Sie **Strg + V**, um die Aufnahme des Bildschirms zu starten. Lassen Sie die Anleitung laufen und drücken Sie dann erneut **Strg + V**. Die KI erklärt Ihnen genau, was gezeigt wurde.

- _Lösung:_ Gehen Sie zu **Einstellungen > Erweitert**, aktivieren Sie **"Dedizierte Log-Datei aktivieren"** und stellen Sie das **Log-Level** auf **"Debug"**. Führen Sie die Aktion erneut aus und klicken Sie auf **"Log-Datei öffnen"**, um technische Details einzusehen oder die Datei `vision_assistant.log` an ein Support-Ticket anzuhängen.

***

**Hinweis:** Für alle KI-Funktionen ist eine aktive Internetverbindung erforderlich. Mehrseitige Dokumente werden automatisch verarbeitet.

## 14. Support & Community

Bleiben Sie auf dem Laufenden über Neuigkeiten, Funktionen und Veröffentlichungen:

- **Telegram-Kanal:** [t.me/VisionAssistantPro](https://t.me/VisionAssistantPro)
- **GitHub Issues:** Für Fehlermeldungen und Funktionsanfragen.

### Fehlerbehebung & Protokolle melden

Wenn Sie ein Issue auf GitHub erstellen oder Support anfragen, geben Sie bitte Details zu Ihrem aktiven KI-Anbieter, Modell und der NVDA-Version an. Wenn Sie Verbindungsprobleme oder unerwartete Abstürze haben, aktivieren Sie die dedizierte Log-Datei unter **Einstellungen > Erweitert**, stellen Sie das Problem nach und hängen Sie Ihre `vision_assistant.log`-Datei an.

## 15. Projekt-Unterstützer

Ein herzliches Dankeschön an unsere Community-Mitglieder, die die kontinuierliche Entwicklung und Pflege dieses Projekts durch ihre großzügigen finanziellen Beiträge unterstützen:

- **@Alyabani94**
- **Ali Alamri**
- **Ilya**
- **leonardo0216**
- **Sergei Fleytin**
- **Arne Siebert**
- **Schalkefan**
- **Rainer Brell**
- **Martin Kirchner**
- **Sylwester**
- **[avalai.org](https://avalai.org)**

_Wenn Sie das Projekt finanziell unterstützen und Ihren Namen hier sehen möchten, finden Sie die Option **Spenden** im NVDA-Werkzeuge-Menü (Untermenü Vision Assistant) oder während des Einrichtungsprozesses nach der Installation._

---

## Changes for 2027.01.01

- **Extended Gemini Voice Library**: Added support for fetching and caching Gemini's prebuilt voice library (over 2,150 voices across 53 languages) with language and keyword filtering in Document settings, and integrated it across Live Assistant, Live Document Reader, Document Reader, Media Narration, and Quick Settings.
- **Send Screenshot to Chat (`Shift+O`)**: Added `Shift+O` in the Command Layer (`NVDA+Shift+V`) to capture the current screen and attach it to the active or recalled chat (including Custom Prompts)—automatically sending the editable **Chat Screenshot Follow-up** prompt and respecting **Direct Output (No Chat Window)**—or start a new chat with the screenshot attached if none exists. (Moved **Ambient Observer** from `Shift+O` to `Control+O`.)
- **Clipboard Image Paste in Chat (`Ctrl+V`)**: Pressing `Ctrl+V` in the chat input box now attaches clipboard bitmaps or copied image files directly to your message.
- **Image Downscaling for Local Custom AI**: Added a setting under Custom provider options (enabled by default for `localhost` / `127.0.0.1` endpoints) to downscale images to a selectable maximum resolution (`1024px` to `432px`) across vision, custom prompts, CAPTCHA, and chat requests.
- **Updated Live & Dictation Default Models (`gemini-live-1`, `gemini-live-duplex-1`, `gemini-transcribe-live-1`)**: Updated the default Live model to `gemini-live-1` and default Live Dictation model to `gemini-transcribe-live-1`, and added Live Interactions API support (with key rotation) for `gemini-live-duplex-1` full-duplex audio and video sessions.
- **Live Translation Model Routing**: Added a **Live Translation Model** selector to **Advanced Model Routing** and **Quick Settings** for configuring the model used in live voice translation and Ambient Observer audio translation.
- **Searchable PDF Export in Document Reader**: Added **PDF File (`*.pdf`)** as an export format in the Document Reader and Live Document Reader save dialogs, generating clean, searchable text-based PDFs from the recognized Markdown content.
- **Expanded AI Providers (OpenRouter, Claude, DeepSeek, Ollama Cloud, Qwen, Zhipu AI, Kimi, SiliconFlow, Baichuan, Hunyuan)**: Added 10 new OpenAI-compatible AI providers—including OpenRouter with native PDF (`type: "file"`) and audio (`input_audio`) support—along with smart Quick Settings filtering for non-Gemini providers and non-blocking model list loading.

## Changes for 2026.12.03

- **Dialogue Subtitles Generation (SRT)**: In addition to audio descriptions, you can now generate clean dialogue subtitles in SRT format from any video. The AI transcribes spoken conversations with accurate timestamps without visual scene descriptions, supports optional translation into your chosen language, and saves with the same name as your video so players like VLC load them automatically.
- **Live Audio Book Player in Document Reader**: The Document Reader now features real-time streaming audio playback powered by Gemini Live TTS! Press **Alt+P** (`Play with Gemini Live`) to start listening to your book or document page-by-page with near-zero latency. Press **Alt+P** again to Pause or Resume, and **Alt+X** to Stop. Pages advance automatically and silently in sync with the audio, and your exact reading position is saved to history so you can resume anytime. If you switch your audio output device (via Quick Settings `NVDA+Shift+V` or Settings) while playing or paused, playback smoothly redirects to the new device on the fly.
- **Live Dictation with Gemini Streaming STT**: Added real-time speech dictation powered by Gemini's native live transcribe model. Supports continuous voice dictation with both **Toggle** and **Push to Talk** modes and configurable shortcut gestures.
- **Dedicated Dictation Language in Translation Settings**: You can now configure your dictation language independently in the **Translation Languages** settings tab (or via Quick Settings) without affecting your general translation source language.
- **Redesigned Audio Generation with Custom Page Range**: The **Generate Audio** feature (`Alt+G`) in the Document Reader has been completely redesigned! In multi-page documents, you can now choose between generating audio for the **Current Page**, **All Pages**, or specify a custom **Page Range** with smart defaults (automatically pre-filling the current page in "From" and the final page in "To"). For single-page documents, the selection menu is automatically bypassed, taking you straight to the save dialog.
- **Rename Entries in History & Recent Documents**: You can now rename any entry in the **History** dialog (`Control+H`) and **Recent Documents** list (`D`)! Press **F2** (or click the new **Rename** button) on any item in the list to give it a custom, meaningful title. Custom titles are stored permanently and preserved even when reopening, re-scanning, or continuing your reading.
- **Welcome & Quick Start Onboarding Dialog**: For new users installing the add-on without configured API keys, Vision Assistant Pro now greets you with an accessible **Welcome & Quick Start** dialog on your first launch after restarting NVDA! It introduces the Command Layer Master Key (`NVDA + Shift + V`), summarizes essential capabilities (such as multi-page OCR, video audio description, live voice assistant, and AI operator), and provides direct one-click buttons to automatically generate a free Gemini API key, open Settings, or view Shortcuts Help. It automatically saves its completion status in the configuration so it never interrupts subsequent restarts, completely replacing the old disruptive installation prompt.
- **Fixed AI Operator Clicking Accuracy on Scaled Displays**: Resolved an issue where computer control actions could miss their target or click in the wrong position when Windows display scaling was set higher than 100%. Full-screen captures now maintain exact screen proportions across all display scaling settings.
- **Screen Capture with Active Screen Curtain via WGC**: Integrated Windows Graphics Capture (WGC) for NVDA 2026.3 and later on Windows 10 and 11. Full screen, active window, and object vision captures now capture screen content cleanly even when NVDA's Screen Curtain is active, without requiring users to disable the curtain.
- **Phone Camera (Wi-Fi) Video Source**: Use your smartphone as a wireless camera for Live Assistant and Ambient Observer over local Wi-Fi without installing extra apps. Simply open the displayed link in your phone's browser to stream video live to NVDA, switch between front and rear cameras, and toggle the flashlight directly on your phone.
- **Audio Ducking in Ambient Observer**: Added optional background audio ducking for Translator and Screen Watcher modes. Automatically ducks volume across active Windows applications while the model is speaking, smoothly restoring original volume when explanation completes.

## Änderungen für 2026.10.15

- **Der am häufigsten gewünschte Fix – Das Erstellen eines Gemini-API-Schlüssels ist endlich einfach**: Das Abrufen eines API-Schlüssels unter **aistudio.google.com** war früher der schwierigste Schritt überhaupt. Mit einem Screenreader waren die Seiten unübersichtlich, und einige Personen konnten überhaupt keinen Schlüssel erstellen. Dieses Problem wurde nun direkt im Add-On gelöst. Drücken Sie **G** in der Befehlsebene (oder verwenden Sie **Gemini-API-Schlüssel abrufen...** in den Einstellungen), melden Sie sich über Ihren Standardbrowser ohne externe Einrichtung an, und Ihr Schlüssel wird mit einer einzigen Bestätigung erstellt und konfiguriert – selbst wenn Sie zuvor noch nie ein Projekt hatten.
- **Umgebungsbeobachter (Ambient Observer)**: Der Hintergrundassistent ist da. Drücken Sie **Shift+O** in der Befehlsebene, um ihn zu starten, und drücken Sie ihn erneut, um ihn zu stoppen. Er kann übersetzen, was er hört (Ihr Mikrofon oder den Systemton), den Bildschirm überwachen und Ihnen mitteilen, was sich geändert hat, oder den Live-Assistenten mit Ihrer Webcam und Push-to-Talk öffnen, damit Sie Fragen zu allem stellen können, was die Kamera sieht. Er sendet nur dann ein Bild, wenn sich wirklich etwas geändert hat, sodass ein stiller Bildschirm Sie nichts kostet und er ruhig bleibt, wenn nichts passiert. Sie können den Beobachter auch direkt über benutzerdefinierte Prompts und dedizierte Tastenkombinationen mit `[ambient_screen]`, `[ambient_webcam]` oder `[ambient_audio]` zusammen mit Modifikatoren (`[loopback]`, `[mic]`, `[brief]`, `[detailed]`, `[lang:code]`) starten und umschalten, einschließlich automatischer Validierung gegen widersprüchliche Variablenkombinationen.
- **Live-Operator**: Der Live-Assistent kann nun das ausführen, worum Sie ihn auf Ihrem Computer bitten, während Sie mit ihm sprechen. Drücken Sie **Control+A** in der Befehlsebene, um eine Live-Operator-Sitzung zu starten, und fragen Sie einfach in natürlicher Sprache. Er arbeitet mehrstufige Anfragen ab, spricht jeden Schritt mit der eigenen Stimme des Live-Assistenten aus, kümmert sich um die benötigten Tastenkombinationen und entscheidet selbst, wann die Aufgabe erledigt ist. **Live-Direktausgabe (kein Fenster)** ist ebenfalls in den Schnell-Einstellungen verfügbar.
- **Charakter-Wörterbuch & Serienverwaltung**: Der Videoanalyse-Dialog enthält jetzt ein leistungsstarkes **Charakter-Wörterbuch**-System! Fügen Sie Charakternamen, physische Beschreibungen und Rollen pro Serie hinzu, bearbeiten, importieren oder verwalten Sie sie – die KI gleicht entdeckte Charaktere automatisch mit Ihrem Wörterbuch ab und führt neue zusammen, während Sie weitere Episoden analysieren. Ihre manuellen Notizen bleiben stets mit Priorität gegenüber KI-Aktualisierungen erhalten, während physische Beschreibungen über Episoden hinweg aktuell bleiben. Das Wörterbuch wird pro Serie gespeichert und für jedes Video in dieser Serie wiederverwendet. Drücken Sie in der Charakterliste **F2**, um den ausgewählten Charakter zu bearbeiten, und **Entfernen (Delete)**, um ihn zu löschen.
- **SOCKS5-, HTTP- und Reverse-Proxy-Unterstützung mit Latenztests**: Umgehen Sie Netzwerkeinschränkungen nahtlos mit vollständiger Proxy-Unterstützung im gesamten Add-On – einschließlich Live-Assistent, Umgebungsbeobachter und TTS-Generierung! Wählen Sie aus 4 Betriebsmodi in den allgemeinen Einstellungen: **Automatisch erkennen**, **SOCKS5-Proxy**, **HTTP-Proxy** oder **Reverse-Proxy**. SOCKS5 unterstützt RFC 1929-Benutzername/Passwort-Authentifizierung und Domain-Tunneling; der HTTP-Proxy unterstützt die Standard-Authentifizierung (Basic). Eine neue Schaltfläche **Proxy-Verbindung testen** läuft im Hintergrund und gibt Ihre Verbindungslatenz in Millisekunden aus.
- **48-Stunden-Zwischenspeicherung von Videodateien:** Zu Gemini hochgeladene Videos werden 48 Stunden lang zwischengespeichert! Sie können SRT- oder MP3-Ausgaben für dasselbe Video ohne erneuten Upload neu generieren – selbst nach einem Neustart von NVDA. Der Cache erkennt den verwendeten API-Schlüssel und wird bei einem Schlüsselwechsel automatisch ungültig.
- **KI-gestützte Stilleerkennung (Silero VAD)**: Extended AD verwendet nun das neuronale Modell Silero VAD für eine präzise Stilleerkennung – wodurch natürliche Dialogpausen von Musik und Hintergrundgeräuschen unterschieden werden. Das Modell wird bei der ersten Verwendung (mit Ihrer Erlaubnis) automatisch heruntergeladen, genau wie ffmpeg und eSpeak.
- **Webcam-Video für den Live-Assistenten**: Das Fenster des Live-Assistenten verfügt jetzt über ein Kontrollkästchen **Webcam v&erwenden**, um den Feed Ihrer Webcam anstelle Ihres Bildschirms an die KI zu senden – ideal zum Stellen von Fragen zu physischen Objekten, Dokumenten oder Ihrer Umgebung. Wenn ffmpeg noch nicht installiert ist, wird es durch das Aktivieren des Kontrollkästchens heruntergeladen (einmalig, mit Ihrer Erlaubnis). Die Option ist deaktiviert, wenn keine Kamera erkannt wird oder die Windows-Datenschutzeinstellungen den Kamerazugriff blockieren, zusammen mit einer Schaltfläche zum Öffnen der Kamera-Datenschutzeinstellungen. Wenn die Kamera aktiviert ist, aber keine Bilder liefert, wird das Problem zur Diagnose in das NVDA-Protokoll geschrieben, anstatt stillschweigend zum Bildschirm zurückzukehren.
- **Auswahl des Audioausgabegeräts**: Sie können nun ein dediziertes Audioausgabegerät für den Live-Assistenten und den Umgebungsbeobachter auswählen. Wählen Sie zwischen NVDAs Standardausgabe, dem Windows Sound Mapper oder einer beliebigen angeschlossenen physischen Soundkarte (wie USB-Kopfhörern oder externen Lautsprechern) auf der Registerkarte „Live-Einstellungen“, direkt im Dialog des Live-Assistenten oder im laufenden Betrieb über die Schnell-Einstellungen (NVDA+Shift+V und dann Hoch/Runter/Links/Rechts).
- **Prompt-Manager**: Die Registerkarte „Standard-Prompts“ verfügt jetzt über eine **Filter**-Liste, mit der Sie alle Prompts oder nur einen bestimmten Bereich (zum Beispiel **Umgebung**) anzeigen können. Sie können dort auch die Kontexttexte des Beobachters sowie die neue **Live-Operator-Anweisung** bearbeiten.
- **Intelligente Modellfilterung im erweiterten Routing**: Dropdown-Menüs für das erweiterte Modell-Routing kategorisieren Gemini-Modelle jetzt dynamisch nach Leistungsfähigkeit, ohne unübersichtlich zu sein. Der Live-Assistent zeigt nur echte bidirektionale Live- und native Audiomodelle an, TTS zeigt nur dedizierte Sprachsynthesemodelle, STT priorisiert Transkriptions- und multimodale Modelle, und Videoanalyse, OCR sowie der KI-Operator filtern reine Hilfsmodelle (wie Bildgenerierungs-, Videogenerierungs- und Einbettungsmodelle) sauber heraus. Zukünftige Modelle werden basierend auf ihren Fähigkeiten automatisch erkannt, ohne dass Versionsupdates erforderlich sind.
- **Verfolgung des ersten Auftretens von Charakteren**: Die KI beschreibt das äußere Erscheinungsbild jedes Charakters nun nur noch einmal – bei seinem ersten Auftreten im Video. Nachfolgende Auftritte verwenden nur noch Namen, wodurch repetitive Beschreibungen über Segmente hinweg vermieden und die Erzählung frisch und natürlich gehalten wird.
- **Einheitliches Datenverzeichnis**: Alle Add-On-Datendateien (Verlauf, Serien, Beschriftungen, OCR-Fortschritt, Caches und Protokolle) wurden in einen einzigen `VisionAssistant`-Ordner in Ihrem NVDA-Konfigurationsverzeichnis migriert – so bleibt alles übersichtlich und manuelle Backups werden zum Kinderspiel.
- **Verbessertes Speichern von Videos**: Beim Speichern von SRT- oder MP3-Dateien öffnet sich der Dateidialog nun standardmäßig im Ordner des Quellvideos, unabhängig davon, ob Sie das Video über den Dateidialog oder mit Shift+V aus dem Explorer öffnen.
- **Dokumente mit oder ohne zwischengespeicherten Text löschen**: Der Verlaufsdialog (`Control + H`) bietet nun zwei Möglichkeiten zum Löschen eines Dokumentes – drücken Sie die Entf-Taste und wählen Sie **Nur aus dem Verlauf löschen** oder **Aus dem Verlauf und zwischengespeicherten Text löschen**. Die zweite Option löscht den zwischengespeicherten OCR-Text dieses Dokuments, sodass das nächste Öffnen es von Grund auf neu scannt – ideal nach einem schlechten Scan. Ein Kontrollkästchen **Nicht erneut fragen** merkt sich Ihre Auswahl für zukünftige Löschvorgänge. Die Fortsetzungsdaten für unterbrochene Vorgänge werden niemals angetastet.
- **Engine-bewusster, zusammenführender OCR-Cache im Dokumentenleser**: Zwischengespeicherter OCR-Text wird nun pro OCR-Engine gespeichert, sodass ein Wechsel der OCR-Engine immer einen erneuten Scan mit der neuen Engine durchführt, anstatt das alte Ergebnis wiederzugeben. Das erneute Öffnen eines Dokuments zeigt den Seitenbereichsdialog erneut an (vorausgefüllt mit Ihrer letzten Auswahl), wobei bereits gescannte Seiten sofort wiederverwendet und nur die fehlenden gescannt werden – der Cache wird Seite für Seite zusammengeführt, anstatt ersetzt zu werden, sodass jeder von Ihnen gelesene Bereich für später erhalten bleibt.
- **PDF-Kompression im Dokumentenleser**: Die Option **PDF-Seiten vor der Verarbeitung komprimieren** wurde im Seitenbereichsdialog des Dokumentenlesers hinzugefügt. Beim Hochladen großer oder hochauflösender gescannter PDF-Dokumente zu Gemini oder Mistral werden Seiten automatisch skaliert und rekomprimiert, um die Upload-Nutzlast drastisch zu reduzieren, die Verarbeitung zu beschleunigen und Netzwerkzeitüberschreitungen zu verhindern. Diese Option ist standardmäßig deaktiviert und wird bei Verwendung der Chrome-Engine oder von auf Base64 basierenden Bildanbietern automatisch ausgeblendet.
- **Anpassung des Feedback-Verhaltens pro Prompt**: Passen Sie individuell an, wie jeder benutzerdefinierte Prompt seine Ausgabe liefert! Wählen Sie im Editor für benutzerdefinierte Prompts zwischen **Globale Einstellung**, **In Zwischenablage kopieren**, **Direkte Ausgabe (NVDA-Meldung)**, **In Zwischenablage kopieren und Direkte Ausgabe** oder **Chat-Fenster**. Dies ermöglicht es bestimmten Prompts, direkt zu sprechen, ohne ein Fenster zu öffnen, während andere einen vollständigen Chat öffnen.
- **Neue dynamische Prompt-Variablen (`[currentURL]` & `[text]`)**: Benutzerdefinierte Prompts unterstützen jetzt `[currentURL]` zur Erfassung der aktiven Dokument-URL in Google Chrome, Mozilla Firefox und Microsoft Edge sowie `[text]` zum dynamischen Einfügen des vollständigen Textinhalts des aktuell fokussierten Eingabefelds (wobei geschützte Passwortfelder ignoriert werden).
- **Überholung des Twitter/X-Video-Downloaders**: Das Herunterladen und Analysieren von Twitter/X-Videos wurde nach Ausfällen von Upstream-Scrapern wiederhergestellt. Die Videoextraktion nutzt nun die robuste FixTweet-API, um MP4-Streams in höchster Qualität direkt vom Twitter-CDN abzurufen, komplett mit automatischem TwitSave-Fallback und Proxy-Unterstützung.
- **Fix für Instagram-Video-Downloader**: Das Herunterladen und Analysieren von Instagram Reels und Video-URLs wurde nach Upstream-Formularänderungen beim Downloader-Dienst wiederhergestellt.
- **Fehlerbehebungen & Leistung**: Push-to-Talk antwortet in dem Moment, in dem Sie die Taste drücken, der Live-Assistent beginnt nicht mehr mitten in einem Satz mit einer Antwort, der Beobachter meldet nicht mehr das vorherige Bild, und die Liste für die Denktiefe (Thinking Depth) bietet nur das an, was Ihr Modell tatsächlich unterstützt. Der KI-Operator kann jetzt auch nach links und rechts scrollen. Ein `AttributeError` bei der Analyse von Online-Videos wurde behoben, und es wurde verhindert, dass benutzerdefinierte Prompts ohne Textauswahl versehentlich Hintergrundfenstertitel in KI-Anfragen einfügen.

## Änderungen in 2026.09.01

- **Verlauf (Control + H)**: Die Befehlsebene enthält nun einen **Verlauf**-Dialog (`Control + H`), der Ihre vergangenen Chats und Dokumente mit Filtern für Alle, Chats und Dokumente auflistet. Öffnen Sie jeden Chat mit seiner vollständigen Konversation erneut – angehängte Dateien werden automatisch wieder angehängt – oder öffnen Sie ein Dokument und lesen Sie weiter. Drücken Sie **Entf** (Delete) auf einem beliebigen Element, um es zu entfernen, oder löschen Sie alles auf einmal.
- **Letzte Dokumente im Reader**: Wenn Sie in der Befehlsebene **D** drücken, werden nun zuerst Ihre kürzlich gelesenen Dokumente angezeigt. Wählen Sie eines aus, um ab der Seite fortzufahren, auf der Sie sich befanden – selbst wenn die OCR bereits abgeschlossen ist – oder drücken Sie **Datei öffnen...** (`Strg + O`), um wie gewohnt zu browsen.
- **Push-to-Talk für den Live-Assistenten**: Übernehmen Sie die vollständige Kontrolle über Ihre Live-Gespräche! Aktivieren Sie **Push-to-Talk** auf der neuen Einstellungsseite für den Live-Assistenten und weisen Sie eine beliebige Taste – oder sogar eine einzelne Modifikatortaste wie `Linke Strg` – zum Sprechen zu. Halten Sie die Taste zum Sprechen gedrückt und lassen Sie sie los, wenn Sie fertig sind, begleitet von einem kurzen Signalton. Ein entsprechender Schalter erscheint auch direkt im Fenster des Live-Assistenten, sodass Sie zwischen Push-to-Talk und dem Modus mit offenem Mikrofon wechseln können, ohne das Gespräch zu verlassen.
- **Natives Audio für Gemini 2.5 Flash**: Der Live-Assistent unterstützt nun das native Audiomodell von Gemini 2.5 Flash (`gemini-2.5-flash-native-audio-preview-12-2025`) für latenzarme, natürliche Sprachgespräche. Sie können über **Einstellungen → Erweiterte Modell-Routen → Live-Assistent-Modell (nur Gemini)** darauf umschalten oder „Auto“ beibehalten, um das empfohlene Modell zu nutzen.
- **Sicherung & Wiederherstellung von Einstellungen**: Ein leistungsstarkes Sicherungs- und Wiederherstellungssystem wurde im Tab **Erweitert** hinzugefügt! Sie können nun alle Ihre Add-On-Einstellungen – einschließlich API-Schlüssel, Modelle, benutzerdefinierter Prompts und Einstellungen – in einer einzigen JSON-Datei speichern und diese jederzeit, auf jedem Computer oder nach einer Neuinstallation von NVDA perfekt wiederherstellen. Beim Sichern wählen Sie aus, was eingeschlossen werden soll: **Alles** (Einstellungen, benutzerdefinierte Beschriftungen, OCR-Fortschritt und Verlauf) oder **Nur Einstellungen**.
- **Direktes Lesen von Text & HTML**: Der Dokumenten-Reader kann nun Klartextdateien (`.txt`) und HTML-Dateien (`.html`, `.htm`) direkt öffnen! Er erkennt automatisch die Dateikodierung, entfernt Skripte und Formatierungswirrwarr und teilt den Inhalt intelligent in lesbare Seiten auf – wobei sogar eigene exportierte Dateien unter Beibehaltung der Seitenstruktur reimportiert werden –, sodass Sie diese sofort ohne OCR- oder KI-Verarbeitung lesen können!
- **Gemini Live TTS für den Dokumenten-Reader**: Die Schaltfläche „Audio generieren“ unterstützt jetzt Gemini Live – eine hochwertige, natürlich fließende Streaming-Text-to-Speech-Engine! Wenn Gemini Ihr aktiver Anbieter ist, können Sie direkt im Reader zwischen Standard-TTS und Gemini Live wählen, und Ihre Auswahl wird für das nächste Mal gespeichert!
- **Schnellstarttasten für benutzerdefinierte Prompts**: Sie können nun direkt über den Prompt-Manager jedem Ihrer benutzerdefinierten Prompts eine Tastenkombination zuweisen! Weisen Sie jedem Prompt eine eigene, dedizierte Taste oder Tastenkombination zu, um ihn sofort auszuführen und Ihre aktuelle Auswahl oder Ihren Kontext automatisch und ohne zusätzliche Schritte zu erfassen!
- **Chat-Nachrichten-Navigation**: Überprüfen Sie jede Konversation hands-free! Drücken Sie in jedem Chat-Fenster (Direktchat, Dokumenten-chat, Verfeinern und mehr) `Alt + Unten`, um die nächste Nachricht zu hören, und `Alt + Oben`, um die vorherige zu hören – mit klaren „Du“-/„KI“-Präfixen und der Ansage von „Erste Nachricht“ / „Letzte Nachricht“ an den jeweiligen Grenzen.
- **Chat-Nachricht kopieren (Alt + C)**: Wenn Sie eine Konversation mit `Alt + Oben/Unten` durchgehen, drücken Sie `Alt + C`, um die Nachricht, auf der Sie sich gerade befinden, in die Zwischenablage zu kopieren – unter Berücksichtigung Ihrer Einstellung für bereinigtes Markdown – mit einer gesprochenen Bestätigung.
- **System-Prompt für den Direktchat**: Der Direktchat (`Shift + C`) hat nun einen eigenen bearbeitbaren System-Prompt – „Direktchat-Anweisung“ –, der die Persona des Assistenten und die Antwortsprache für jedes Gespräch festlegt. Sie können ihn im Tab „Standard-Prompts“ des Prompt-Managers anpassen.
- **Seiten-Navigation mit dem Cursor im Dokumenten-Reader**: Das Lesen mehrseitiger Dokumente wurde flüssiger gestaltet! Wenn im Dokumentenbetrachter Ihr Cursor die letzte Zeile einer Seite erreicht und Sie `Unten` drücken, springt der Reader automatisch zur nächsten Seite. Wenn Sie am Anfang einer Seite `Oben` drücken, gelangen Sie nahtlos zur vorherigen zurück – kein manuelles Blättern mehr beim Lesen!
- **Neue Schnellstart-Schalter**: Das Kopieren von KI-Antworten in die Zwischenablage, die Direktausgabe (ohne Chat-Fenster), bereinigtes Markdown im Chat und der intelligente Wechsel können nun sofort über die Schnellstart-Einstellungen der Befehlsebene ein- und ausgeschaltet werden!
- **Einstellungs-Tab für den Live-Assistenten**: Der Live-Assistent hat nun einen eigenen, dedizierten Einstellungs-Tab! Die Option „Live-Assistent: Direktausgabe (Kein Fenster)“ wurde vom Verbindungs-Tab hierher verschoben, und der Tab wird nur angezeigt, wenn Google Gemini (oder ein Gemini-kompatibler, benutzerdefinierter Anbieter) Ihr aktiver Anbieter ist.

## Änderungen für 2026.08.06

- **UI-Explorer-Beschriftung**: Sie können gefundenen Elementen im UI-Explorer nun direkt Beschriftungen hinzufügen! Eine neue Schaltfläche „Beschriftung hinzufügen“ wurde hinzugefügt, und die Benutzeroberfläche bleibt intelligent geöffnet und behält den Fokus, sodass Sie mehrere Objekte schnell und ohne Unterbrechung beschriften können.
- **Erweiterung der Schnellwechselebene**: Die Vision-Assistant-Ebene (`NVDA+Shift+V` bzw. `Insert+Shift+V`) ist jetzt dauerhaft aktiv und hochgradig interaktiv! Sie können die `Pfeil auf`/`Pfeil ab`-Tasten verwenden, um zwischen den Schnellwechseleinstellungen (Anbieter, Modell, KI-Antwortsprache, TTS-Modell) zu navigieren, und die `Pfeil links`/`Pfeil rechts`-Tasten, um deren Werte durch intelligentes, prägnantes Sprachfeedback sofort zu ändern. Ihre Auswahl wird sofort wirksam (einschließlich der automatischen Aktivierung des erweiteten Routings bei Bedarf), und die Ebene bleibt während der Konfiguration aktiv.
- **Direkter Chat (`Shift+C`)**: Ein neuer Befehl wurde zur Ebene hinzugefügt! Drücken Sie `Shift+C`, um sofort ein „Direkt-Chat“-Fenster zu öffnen. Dies bietet sofort eine übersichtliche, textbasierte Unterhaltungsschnittstelle mit der KI, ohne dass ein Bild oder Dokument als Ausgangspunkt erforderlich ist.
- **Fehlerfreie Chat-Verlaufsabfrage**: Ein größerer Fehler wurde behoben, bei dem das Drücken der `Leertaste` zum Abrufen des letzten Ergebnisses den nachfolgenden Chat-Verlauf löschte. Das Add-On verfolgt Ihre Unterhaltung nun global. Wenn Sie chatten, das Dialogfeld schließen und die `Leertaste` drücken, um es wieder aufzurufen, wird Ihr gesamter Hin- und Her-Verlauf perfekt wiederhergestellt! Funktioniert für Direkt-Chat, Bildanalyse, Dokumenten-Chat und Übersetzung.
- **Inline-Bildbeschreibungen in OCR**: Eine optionale Funktion zum Inline-Beschreiben von Bildern während der Dokumenten-OCR wurde hinzugefügt. Sie können diese Einstellung in den OCR-Einstellungen des Add-Ons, in den Dokumentleser-Optionen vor der Extraktion sowie schnell direkt über die Schnellwechselebene umschalten.
- **Sprachübersetzung (`Control+T`)**: Eine leistungsstarke neue Funktion wurde hinzugefügt! Diktieren Sie Sprache und lassen Sie diese basierend auf Ihren konfigurierten Quell- und Zielsprachen mithilfe von KI sofort übersetzen und eintippen.
- **Verbesserungen beim Update-Downloader**: Das Dialogfeld zum Herunterladen von Updates zeigt den Download-Fortschritt nun korrekt in Prozent an, und ein Fehler wurde behoben, bei dem beim Abbrechen der Installation eine Phantom-Meldung „Update wird heruntergeladen“ angezeigt wurde.
- **Verbesserungen beim eSpeak-NG-Downloader**: Es wurde eine prozentuale Fortschrittsverfolgung für eSpeak-NG-Downloads hinzugefügt.
- **Stabilität bei der Stapel-OCR**: Ein Problem bei der Stapel-PDF-OCR wurde behoben, bei dem der Prozess abbrach, wenn der aktive API-Schlüssel mitten im Prozess sein Kontingent erreichte; das Add-On schaltet nun automatisch auf den nächsten verfügbaren Schlüssel um und setzt den Prozess fort.
- **Unterstützung für visuelle Captchas**: Robuste Unterstützung für das Lösen visueller Captchas wurde hinzugefügt. Es wird versucht, komplexe Bildherausforderungen wie hCaptcha und reCAPTCHA automatisch zu lösen, was die Barrierefreiheit bei anspruchsvollen Webformularen erheblich verbessert.
- **Überarbeitung des Audio-Transkribierers**: Das Modul für den Audio-Transkribierer wurde komplett neu entwickelt und unterstützt nun sowohl Audio- als auch Videodateien. Es bietet 3 verschiedene Betriebsmodi: „Transkribieren (Originalsprache)“, „Transkribieren und Übersetzen (Zielsprache)“ und eine neue, leistungsstarke Option „Synchronisieren und Übersetzen (Zielsprache)“ (exklusiv für Gemini), die eine übersetzte Audiosynchronisation der Originalsprache generiert.
- **Optionale Seitenzahlen im Dokumentleser**: Eine neue Einstellung wurde hinzugefügt, um das Einbinden von Seitenzahlen und Trennzeichen in mehrseitigen Dokumentenausgaben ein- und auszuschalten. Sie können diese Option ganz einfach in den Haupteinstellungen verwalten oder sie direkt über die Schnellwechselebene umschalten. Diese Funktion gilt sowohl für Text-/HTML-Dateiexporte als auch für das Inline-Fenster „Formatiert anzeigen“, sodass Sie kombinierte Dokumente nahtlos lesen können.
- **Unbegrenztes Gemini-Live-TTS für Videobeschreibungen**: Sie können nun „Gemini Live TTS“ als Sprach-Engine auswählen, wenn Sie eine synchronisierte Audionarrationsspur (MP3) für Videos generieren. Dies nutzt die Gemini-Live-API, um hochwertige Audiodeskriptionen ohne jegliche Zeichen- oder Längenbeschränkungen zu synthetisieren.
- **Modularisierung der Codebasis**: Die Struktur des Add-Ons wurde zur besseren Wartbarkeit von einer einzelnen Datei auf eine multifunktionale, modulare Architektur umgestellt.
- **Neugestaltung der Einstellungs-Benutzeroberfläche**: Das Einstellungsdialogfeld wurde komplett neu gestaltet, um eine moderne, registerkartenbasierte Benutzeroberfläche anstelle eines gruppierten Layouts zu verwenden. Dies sorgt für eine bessere Organisation und einfachere Navigation, während alle bestehenden Optionen erhalten bleiben.
- **Globale & dedizierte Dateiprotokollierung**: Ein optionales globales Dateiprotokollierungssystem unter der neuen Registerkarte „Erweitert“ in den Einstellungen wurde hinzugefügt. Es erfasst automatisch Betriebsereignisse, API-Datenverkehr und Fehler über alle Add-On-Module hinweg in einer dedizierten Datei (`vision_assistant.log`). Es unterstützt konfigurierbare Protokoll-Ausführlichkeitsstufen (Debug, Info, Warning, Error), automatische Aufbewahrungsfristen (1 Stunde bis 90 Tage) sowie das direkte Öffnen oder Löschen von Protokollen aus den Einstellungen heraus, ohne Leistungseinbußen oder Störungen des NVDA-Protokolls.
- **Verfolgung des Gemini-Upload-Fortschritts**: Es wurden prozentuale Echtzeit-Fortschrittsmeldungen beim Hochladen großer Dateien (Video, Audio, Dokumente) an die Google Gemini API hinzugefügt.

## Änderungen für 2026.07.15

- **Intelligente API-Modellfilterung**: Vollständige Überarbeitung des Modellfiltersystems, um einen reinen Blacklist-Ansatz anstelle von Whitelists zu verwenden. Es wurden strengere Filter-Schlüsselwörter hinzugefügt (`embedding`, `bison`, `gecko`, `audio`, `realtime`, `babbage`, `moderation`, `deep`, `antigravity`, `computer`), um sicherzustellen, dass das Dropdown-Menü des Haupt-Chat-Modells perfekt sauber und zukunftssicher bleibt, während alle spezialisierten Modelle im Abschnitt für erweitertes Routing zugänglich bleiben.
- **Erweiterte Routing-Suche**: Alle Dropdown-Menüs für das erweiterte Modell-Routing (OCR, STT, TTS, Operator, Video, Live) sowie der eSpeak-Varianten-Auswahldialog sind jetzt vollständig durchsuchbar. Sie können schnell tippen, um das gewünschte Modell oder die gewünschte Variante zu filtern und zu finden.
- **Neue Tastenkombinationen für die Befehlsebene**:
  - **Einstellungen (`Alt + S`)**: Öffnet sofort das Einstellungsdialogfeld von Vision Assistant Pro.
  - **Bericht über erschöpfte API-Schlüssel (Quota Exhausted Keys Report) (`Alt + Q`)**: Meldet die genaue Anzahl der Gemini-API-Schlüssel, deren tägliches Kontingent erschöpft ist, ermittelt, bei welchem spezifischen Modell sie erschöpft sind, und gibt deren genaue Rücksetzzeit bekannt.
  - **Routing-Prüfung (Routing Audit) (`Alt + M`)**: Überprüft und verkündet Ihre aktuelle Konfiguration für das erweiterte Routing, wobei vorgelesen wird, welche Modelle aktiv für spezialisierte Aufgaben ausgewählt sind (Standardeinstellungen werden übersprungen).
- **Vollständige Überarbeitung des Video-Analyzers**: Der Video-Analyzer wurde komplett umgestaltet! Bisher bot er nur eine einfache Beschreibung von Online-Videos. Jetzt ist er eine umfassende Videoverarbeitungssuite, die auf blinde Nutzer zugeschnitten ist:
  - **Lokale Bildschirmaufnahme (`Control+V`)**: Sie können jetzt stumme Videos direkt von Ihrem Bildschirm aufnehmen. Die KI analysiert den aufgenommenen Ausschnitt und liefert eine äußerst detaillierte Beschreibung der Szene, des Layouts und der Aktionen.
  - **Generierung von Audiodeskriptionen (SRT)**: Das Add-On kann jetzt hochdetaillierte Audiodeskriptionsskripte (im Standard-SRT-Format) für Videos generieren, komplett mit intelligenter Pausenzeitsteuerung, um Beschreibungen intelligent an natürliche Pausen in der Audiospur anzubinden, sowie wortgetreuer OCR für jeden Text auf dem Bildschirm.
  - **Synchronisierte Audionarration (MP3-Export)**: Über textbasierte Untertitel hinaus kann das Add-On die Audiodeskription in Sprache synthetisieren, sie automatisch mit der Original-Audiospur des Videos mischen, Audio-Ducking (Absenken der Hintergrundlautstärke bei Beschreibungen) anwenden und das finale synchronisierte Ergebnis als MP3-Datei exportieren!
  - **Intelligente Videodatei-Aktion**: Wenn Sie den Fokus auf eine lokale Videodatei setzen und die Video-Tastenkombination drücken, erkennt das Add-On diese automatisch und verarbeitet die Datei direkt.
  - **Erweiterte Charakterverfolgung (Character Tracking)**: Die KI führt nun einen Textextraktions-Vorlauf (Pre-Pass) durch. Sie erstellt ein globales Figurenverzeichnis und verfolgt Figuren Segment für Segment genau, ohne Identitäten zu verwechseln.
  - **Konfiguration der Videoanalyse**: Es wurden neue Einstellungen hinzugefügt, um SRT-Chunk-Größen, Figuren-Untertitelung (Subtitling) und Haftungsausschlüsse (Disclaimers) zu steuern.
  - **Erweitertes Modell-Routing**: Sie können jetzt in den Einstellungen für das erweiterte Modell-Routing explizit spezialisierte Videomodelle (`gemini_video_model`, `custom_video_model`) auswählen.
- **Intelligentes API-Kontingentmanagement (Quota Management)**: Verbesserte Behandlung von 429-Fechern (Tageslimit) durch Kontingentverfolgung pro Modell. Wenn ein Schlüssel sein Tageslimit für ein Modell erreicht, wird er intelligent nur für dieses spezifische Modell unter Quarantäne gestellt, sodass der Schlüssel für die Verwendung mit anderen Modellen weiterhin verfügbar bleibt.

## Änderungen in 7.0.0

- **Fortsetzen nicht beendeter Scans:** Eine Fortsetzungsfunktion wurde sowohl für den Dokumentenleser als auch für die Smarten Datei-Aktionen hinzugefügt. Wenn ein Scan unterbrochen wird, können Sie nun an der Stelle weitermachen, an der er gestoppt wurde, anstatt von vorne beginnen zu müssen.
- **Neue Variable `[screen_fg_obj]`:** Eine neue Variable für eigene Prompts wurde hinzugefügt, um einen Screenshot ausschließlich des aktiven Vordergrundfensters anstelle des gesamten Bildschirms aufzunehmen.
- **Smarte Wiederholungen & Schlüsselrotation:** Das Add-on versucht nun bei temporären Serverüberlastungen (wie hoher Auslastung oder fehlerhaften Antworten) bis zu 5-mal unbemerkt eine Wiederholung mit demselben Schlüssel. Schlagen die Versuche fehl, wird automatisch zum nächsten API-Schlüssel in Ihrer Liste gewechselt.
- **Bildschirmvorhang-Erkennung:** Eine Prüfung wurde hinzugefügt, die verhindert, dass Screenshots aufgenommen werden, wenn der NVDA-Bildschirmvorhang aktiv ist (egal ob dauerhaft oder temporär über die Tastenkombination aktiviert). Das Add-on warnt Sie und bricht ab, um das Senden schwarzer Bilder und das Verschwenden von API-Tokens zu verhindern.
- **Verbesserungen im Dokumentenleser:** Der PDF-Seitenbereichsdialog wählt nun automatisch die in den Add-on-Einstellungen festgelegte Zielsprache vor. Zudem wurde die Thread-Verarbeitung optimiert, um sicherzustellen, dass Hintergrundaufgaben sauber beendet werden, wenn der Leser geschlossen wird.
- **Native Mistral OCR-Integration:** Die native Document OCR API von Mistral wurde integriert. Mehrseitige Dokumente werden automatisch zusammengeführt, hochgeladen und in Stapeln über den spezialisierten `/v1/ocr`-Endpunkt von Mistral verarbeitet, während einseitige Bilder ohne unnötige PDF-Konvertierung direkt verarbeitet werden.
- **Dynamische Handhabung benutzerdefinierter URLs:** Das Ändern der benutzerdefinierten API-URL löscht nun sofort die zwischengespeicherte Modellliste und stellt das manuelle Texteingabefeld für Modelle wieder her. Dies gewährleistet volle Kompatibilität mit benutzerdefinierten Endpunkten (wie Cloudflare AI Gateway), die den Standard-Endpunkt `/v1/models` nicht unterstützen.
- **Überarbeitete Eingabe-Engine für den KI-Operator:** Das zugrundeliegende Maus- und Tastatursimulationssystem für den KI-Operator wurde komplett neu geschrieben. Die veraltete `mouse_event`-API wurde durch die moderne Windows `SendInput`-API ersetzt, was eine deutlich höhere Kompatibilität mit modernen Anwendungen, benutzerkontengesteuerten Fenstern (UAC) und High-DPI-Displays mit sich bringt.
- **Stabile Drag & Drop-Aktionen:** Drag-and-Drop-Aktionen im KI-Operator laufen nun absolut stabil und zuverlässig. Die neue Engine nutzt natürliche Bewegungskurven, präzise Cursorpositionierung, optimiertes Timing und eine intelligente Anstups-Technik, um sicherzustellen, dass Windows und Anwendungen Drag-and-Drop-Gesten fehlerfrei erkennen.
- **Mehrere Monitore unterstützt:** Der KI-Operator unterstützt nun vollständig Setups mit mehreren Monitoren. Mausbewegungen und Klicks funktionieren über das `MOUSEEVENTF_VIRTUALDESK`-Flag korrekt auf allen Bildschirmen, was eine präzise Positionierung unabhängig vom Monitor der Zielanwendung garantiert.
- **Verbesserte Tastatursimulation:** Die Tastatureingabe wurde verbessert, um "Erweiterte Tasten" (wie Pfeiltasten, Pos1, Ende, BildAuf/Ab, Einfügen, Entf und F1-F12) vollständig zu unterstützen. Dies stellt sicher, dass Navigations- und Tastaturbefehle des KI-Operators in allen Anwendungen fehlerfrei funktionieren.
- **HEIC/HEIF-Bildunterstützung:** Native Unterstützung für iPhone-Fotoformate wurde hinzugefügt. Sie können nun `.heic`- und `.heif`-Dateien direkt für KI-Beschreibungen, OCR oder den Dokumentenleser auswählen, ohne sie vorher konvertieren zu müssen.

## Änderungen in 6.5.0

- **Live-Assistent:** Echtzeit-Sprach- und Bildschirmassistent hinzugefügt, der exklusiv für Google Gemini (oder Gemini-kompatible benutzerdefinierte Anbieter) verfügbar ist. Beinhaltet eine interaktive Anpassung von Stimme und Denktiefe direkt im Dialog, mit automatischer Wiederverbindung nach Einstellungsänderungen.
- **MiniMax KI-Anbieter:** MiniMax wurde als gleichwertiger Anbieter mit vollständiger multimodaler Unterstützung (Chat, Vision, OCR), benutzerdefiniertem TTS mit über 300+ dynamischen Stimmen und automatischem Entfernen von Denkblöcken (z. B. `<think>...</think>`) aus den Ausgaben integriert.
- **Übersetzung im Dokumentenleser:** Ein stiller Übersetzungsfehler für nicht-englische NVDA-Benutzer wurde behoben, indem sichergestellt wird, dass der standardmäßige zweistellige Sprachcode an Google Translate gesendet wird anstelle des lokalisierten Sprachnamens.
- **PDF-Stapelscan-Wiederholung:** Eine hochoptimierte, separate und stille Wiederholungslogik für das Scannen von PDF-Dokumentenstapeln wurde implementiert, um redundante Uploads zu vermeiden und störende Fehler-Popups während der Wiederholungen zu verhindern.
- **Status des Dokumentenlesers:** Ein Fehler wurde behoben, bei dem der Gesamtstatus des Plugins (überprüft mit `I`) während langer Dokumentenscans auf „Stapelverarbeitung gestartet“ hängen blieb.
- **Threading-Absturz behoben:** Ein schwerwiegender Thread-Assertion-Absturz (`IsMain() failed in wxTimerImpl`) beim Öffnen von Dokumenten aus einem Hintergrund-Thread wurde behoben, indem die GUI-Callback-Warteschlange auf `wx.CallAfter` umgestellt wurde.

## Änderungen in 2.6

- **Vorabprüfung auf doppelte Beschriftungen:** Ein Problem bei der Einzelbeschriftung wurde behoben, bei dem die Prüfung auf Duplikate alte Koordinatenschlüssel verwendete. Dies führte dazu, dass NVDA doppelte KI-Anfragen für bereits beschriftete Objekte stellte, anstatt die vorhandene Beschriftung anzusagen.
- **Dokumenten-Chat für Nicht-Gemini-Anbieter:** Eine strikte API-Schlüsselprüfung im Dokumenten-Chat (`on_ask`) wurde korrigiert, um sicherzustellen, dass Benutzer von OpenAI, Groq oder lokalen benutzerdefinierten Anbietern (wie Ollama) erfolgreich mit Dokumenten chatten können, ohne blockiert zu werden.
- **Schnelle Chrome-OCR-Übersetzung:** Die kostenlose, schlüssellose Übersetzungs-API für Chrome-OCR wurde wiederhergestellt. Das Übersetzen von extrahiertem Text umgeht nun Gemini-KI, was API-Kontingente spart und den Übersetzungsprozess beschleunigt.
- **Alphanumerischer Filter für CAPTCHAs:** Die Filterlogik im CAPTCHA-Löser wurde korrigiert, um sicherzustellen, dass nicht-alphanumerische Zeichen in allen Situationen ordnungsgemäß bereinigt werden.
- **Aktualisierung der Hilfe für die Befehlsebene:** Die Tastenkombination für die Statusansage im Hilfemenü wurde von `L` auf `I` korrigiert und beide Beschriftungsbefehle (`L` und `Umschalt+L`) wurden zur Liste hinzugefügt.

## Änderungen in 6.1.2

- **Korrektur der Denkausgabe bei Gemma 4:** Ein Problem mit Gemma 4-Modellen wurde behoben, bei dem der gesamte interne Denkprozess als endgültige Antwort angezeigt wurde oder das Deaktivieren des Denkens zu leeren Antworten führte. Das Add-on isoliert und extrahiert nun korrekt nur die finale, bereinigte Textantwort.
- **Stapel-OCR aus dem Datei-Explorer:** Sie können nun mehrere Fotos oder PDFs direkt im Windows Datei-Explorer auswählen und als Stapel Text extrahieren oder analysieren lassen. Das Add-on filtert und verarbeitet automatisch nur die unterstützten Dateiformate.

## Änderungen in 6.1.1

- **Universelle lokale KI-Integration (Lokale KI einrichten):** Eine neue Schaltfläche **"Lokale KI einrichten"** wurde in den Einstellungen für benutzerdefinierte Anbieter hinzugefügt. Benutzer können nun lokale KI-Engines wie **Ollama**, **LM Studio**, **Jan.ai** und **KoboldCPP** sofort automatisch konfigurieren.
- **Intelligenter lokaler Proxy-Bypass:** Die Verbindungslogik wurde mit einem fortschrittlichen Proxy-Bypass-Mechanismus neu aufgebaut. Das Add-on ist nun intelligent genug, um Windows-System-Proxys für lokale Loopback-Verbindungen vollständig zu umgehen, was stabile lokale KI-Verbindungen gewährleistet, selbst wenn Ihr VPN/TUN-Modus aktiv ist.
- **Ultra-stabile KI-Beschriftung (v2):** Absolute Bildschirmkoordinatenschlüssel wurden durch ein fortschrittliches, hybrides **Objektsignatur-System** ersetzt. Beschriftungen basieren nun auf programmgesteuerten Identifikatoren (UIA **AutomationId** oder Win32 **ControlID**) und fensterrelativen Koordinaten.
- **Nahtlose automatische Beschriftungsmigration:** Das Upgrade erfolgt völlig transparent. Das Add-on migriert Ihre älteren, auf Legacy-Koordinaten basierenden Beschriftungen beim ersten Fokussieren automatisch im Hintergrund in das neue, stabile Fingerabdruckformat – ganz ohne Datenverlust.

## Änderungen in 6.0

- **Einführung der semantischen KI-Beschriftung:** Benutzer können nun unbenannte Schaltflächen und Symbole mithilfe von KI dauerhaft beschriften. Drücken Sie **L**, um das aktuelle Navigator-Objekt zu beschriften (unterstützt sowohl den Tab-Fokus als auch die Objektnavigation), oder **Umschalt+L**, um die gesamte Anwendung auf einmal zu scannen und zu beschriften.
- **Intelligente Beschriftungsverwaltung:** Ein neuer, vollständig barrierefreier Beschriftungs-Manager-Dialog wurde hinzugefügt (erreichbar über **Umschalt+L**, falls Beschriftungen existieren), um benutzerdefinierte Beschriftungen anzuzeigen, umzubenennen oder im Stapel zu löschen.
- **Direkte Dateianalyse (Dateidialog umgehen):** Das Add-on ist nun intelligent genug, um zu erkennen, ob Sie gerade eine PDF- oder Bilddatei im Windows Datei-Explorer fokussieren. Das Drücken von **F (Smarte Datei-Aktion)** oder **D (Dokumentenleser)** auf einer markierten Datei verarbeitet diese sofort und umgeht den Standard-"Öffnen"-Dialog komplett.

## Änderungen in 6.1.0

- **OCR-Engine "Keine (Textschicht extrahieren)" hinzugefügt:** Benutzer können nun Text direkt aus durchsuchbaren PDFs extrahieren, ohne KI-Guthaben zu verbrauchen, was die Geschwindigkeit und den Datenschutz bei textbasierten Dokumenten erheblich verbessert.
- **Verfeinerte UI-Explorer-Genauigkeit:** Die UI-Explorer-Eingabeaufforderung wurde verbessert, um Elementtypen (wie Listeneinträge) besser zu identifizieren und Zustände wie „(Aktiviert)“, „(Ausgewählt)“ oder „(Erweitert)“ korrekt zu melden, während Windows-Systemkomponenten wie die Taskleiste und die Uhr ignoriert werden.
- **Installations-Einrichtungshinweis:** Nach der Installation wurde eine Benachrichtigung hinzugefügt, um Benutzer zum Einstellungsmenü zu führen, damit sie ihre API-Schlüssel und Präferenzen konfigurieren können.

## Änderungen in 5.5.2

- **Problem beim Tippen des KI-Operators behoben:** Ein Fehler wurde behoben, bei dem auf bestimmten Systemen der Buchstabe 'v' getippt wurde, anstatt Text einzufügen. Diese Korrektur behebt Timing-Konflikte, die bei hoher Systemlast auftraten.
- **Erhöhte Stabilität:** Es wurde eine robuste Fehlerbehandlung für Zwischenablage-Operationen hinzugefügt, um Abstürze des Add-ons zu verhindern, wenn die Systemzwischenablage vorübergehend durch andere Anwendungen gesperrt ist.
- **Timing-Optimierung:** Interne Verzögerungen für Tastaturereignisse wurden angepasst, um eine höhere Zuverlässigkeit bei unterschiedlichen Systemgeschwindigkeiten und eine bessere Kompatibilität mit Zwischenablage-Managern von Drittanbietern zu gewährleisten.

## Änderungen in 5.5 (Das Automatisierungs-Update)

- **KI-Operator (Autonome Steuerung - Umschalt+A):** Dies ist das Herzstück von v5.5. KI Assistent pro hat sich von einem passiven Assistenten zu Ihrem persönlichen **KI-Operator** weiterentwickelt. Er beschreibt nicht mehr nur den Bildschirm – er übernimmt das Kommando.
  - _Wie es funktioniert:_ Sie können jetzt sprachliche oder schriftliche Anweisungen geben, um Ihren PC zu steuern. In einer völlig unzugänglichen Anwendung, in der Ihr Screenreader stumm bleibt, können Sie beispielsweise **Umschalt+A** drücken und eingeben: _„Klicke auf die Schaltfläche Einstellungen“_ oder _„Suche das Suchfeld, tippe 'Aktuelle Nachrichten' ein und drücke Enter.“_ Die KI identifiziert die Elemente visuell, bewegt die Maus und führt die Aufgabe für Sie aus.
  - _Leistungshinweis:_ Diese Funktion ist für **Gemini 3.0 Flash (Preview)** optimiert und liefert unglaublich schnelle und intelligente Antworten, die selbst mit komplexesten UI-Layouts umgehen können.
  - **⚠️ Warnung zur API-Nutzung:** Da der KI-Operator genau „sehen“ muss, was passiert, um präzise zu sein, sendet er bei jedem Schritt einen hochauflösenden Screenshot. Bitte beachten Sie, dass eine häufige Nutzung Ihr API-Kontingent viel schneller verbraucht als standardmäßige textbasierte Aufgaben.
- **Visueller UI-Explorer (E):** Müde davon, durch „unbenannte Schaltflächen“ zu navigieren? Drücken Sie **E**, um den UI-Explorer zu aktivieren. Die KI scannt das gesamte Fenster und erstellt eine Liste aller anklickbaren Elemente, die sie sieht – einschließlich Symbolen, Grafiken und Menüs. Wählen Sie einfach ein Element aus der Liste aus, und der KI-Operator klickt es für Sie an. Es ist wie eine „barrierefreie Schicht“ über jeder App.
- **Kontextabhängige smarte Datei-Aktion (F):** Die Taste „F“ wurde komplett überarbeitet. Sie geht nicht mehr pauschal davon aus, dass Sie nur OCR möchten. Wenn Sie eine einzelne Bilddatei auswählen, fragt sie nun intelligent nach Ihrer Absicht: Sie können eine **Detaillierte visuelle Beschreibung** wählen, um die Szene zu verstehen, oder eine **Strukturierte Textextraktion (OCR)** zum Lesen. Das Menü passt sich dynamisch an den Dateityp und Ihre aktive KI-Engine an.
- **Kernoptimierung:** Wir haben die interne Logik des Add-ons gründlich bereinigt, ungenutzte Legacy-Funktionen und redundanten Code entfernt. Dies führt zu einer schlankeren, schnelleren und zuverlässigeren Benutzererfahrung für alle.

## Änderungen in 5.6

- **Multi-Anbieter-Architektur**: Volle Unterstützung für **OpenAI**, **Groq** und **Mistral** neben Google Gemini hinzugefügt. Benutzer können nun ihr bevorzugtes KI-Backend wählen.
- **Erweitertes Modell-Routing**: Benutzer nativer Anbieter (Gemini, OpenAI etc.) können nun spezifische Modelle für verschiedene Aufgaben (OCR, STT, TTS) aus einer Liste wählen.
- **Erweiterte Endpunkt-Konfiguration**: Benutzerdefinierte Anbieter können URLs und Modellnamen manuell eingeben, um die volle Kontrolle über lokale oder Drittanbieter-Server zu haben.
- **Intelligente Sichtbarkeit von Funktionen**: Das Einstellungsmenü und die Benutzeroberfläche des Dokumentenlesers blenden nicht unterstützte Funktionen (wie TTS) basierend auf dem gewählten Anbieter automatisch aus.
- **Dynamisches Abrufen von Modellen**: Das Add-on ruft die Liste der verfügbaren Modelle nun direkt über die API des Anbieters ab, um Kompatibilität mit neuen Modellen sofort nach deren Erscheinen sicherzustellen.
- **Hybrid-OCR & Übersetzung**: Die Logik wurde optimiert, um Google Translate für Geschwindigkeit bei Chrome-OCR zu nutzen und KI-basierte Übersetzung bei Gemini/Groq/OpenAI-Engines zu verwenden.
- **Universelles "Erneuter Scan mit KI"**: Die Re-Scan-Funktion des Dokumentenlesers ist nicht mehr auf Gemini beschränkt. Sie nutzt nun den jeweils aktiven KI-Anbieter zur Neuverarbeitung von Seiten.

## Änderungen in 5.0

- **Interaktives Abrufen von Ergebnissen:** Die **Leertaste** wurde zur Befehlsebene hinzugefügt, wodurch Benutzer die letzte KI-Antwort sofort in einem Chat-Fenster für Folgefragen öffnen können, auch wenn der Modus "Direkte Ausgabe" aktiv ist.
- **Telegram Community-Hub:** Link zum "Offiziellen Telegram-Kanal" im NVDA-Werkzeuge-Menü hinzugefügt.
- **Erhöhte Antwortstabilität:** Kernlogik für Übersetzung, OCR und Vision optimiert, um eine zuverlässigere Leistung bei direkter Sprachausgabe zu gewährleisten.
- **Verbesserte Benutzerführung:** Beschreibungen in den Einstellungen aktualisiert, um das neue Abrufsystem besser zu erklären.

## Änderungen in 4.5

- **Erweiterter Prompt-Manager:** Separater Verwaltungsdialog in den Einstellungen zum Anpassen von System-Prompts und Verwalten benutzerdefinierter Prompts (Hinzufügen, Bearbeiten, Sortieren, Vorschau).
- **Umfassende Proxy-Unterstützung:** Sichergestellt, dass Proxy-Einstellungen strikt auf alle API-Anfragen angewendet werden.
- **Automatisierte Datenmigration:** System zur automatischen Aktualisierung alter Prompt-Konfigurationen auf das v2 JSON-Format beim ersten Start.
- **Aktualisierte Kompatibilität (2025.1):** Erforderliche Mindestversion von NVDA auf 2025.1 gesetzt.
- **Optimierte Benutzeroberfläche:** Bereinigung der Einstellungen durch Auslagerung der Prompt-Verwaltung in einen eigenen Dialog.
- **Leitfaden für Prompt-Variablen:** Integrierter Leitfaden in den Prompt-Dialogen zur Verwendung von Variablen wie [selection], [clipboard] und [screen_obj].

## Änderungen in 4.0.3

- **Verbesserte Netzwerk-Resilienz:** Automatischer Wiederholungsmechanismus bei instabilen Verbindungen hinzugefügt.
- **Visueller Übersetzungsdialog:** Neues Fenster für Übersetzungsergebnisse. Lange Übersetzungen lassen sich nun – wie bei OCR-Ergebnissen – bequem Zeile für Zeile lesen und durchgehen.
- **Aggregierte formatierte Ansicht:** Die Funktion "Formatiert anzeigen" im Dokumentenleser zeigt nun alle verarbeiteten Seiten in einem einzigen, organisierten Fenster an.
- **Optimierter OCR-Workflow:** Überspringt die Seitenbereichsauswahl bei einseitigen Dokumenten automatisch.
- **Verbesserte API-Stabilität:** Umstellung auf Header-basierte Authentifizierung zur Vermeidung von Fehlern bei der Schlüsselrotation.
- **Fehlerbehebungen:** Mehrere mögliche Abstürze wurden behoben, darunter ein Problem beim Beenden des Add-ons und ein Fokusfehler im Chat-Dialog.

## Änderungen in 4.0.1

- **Fortgeschrittener Dokumentenleser:** Neuer Viewer für PDF und Bilder mit Seitenbereichsauswahl und Hintergrundverarbeitung.
- **Neues Werkzeuge-Untermenü:** Untermenü "KI Assistent" unter NVDA-Werkzeuge für schnelleren Zugriff hinzugefügt.
- **Flexible Anpassung:** OCR-Engine und TTS-Stimme direkt in den Einstellungen wählbar.
- **API-Schlüssel:** Erforderlich. Sie können mehrere Schlüssel eingeben (getrennt durch Kommas oder neue Zeilen), um eine automatische Rotation zu ermöglichen.
- **Alternative OCR-Engine:** Neue Engine zur Texterkennung hinzugefügt, falls das Gemini-Kontingent erschöpft ist.
- **Visuelle CAPTCHA-Unterstützung:** Unterstützung für das automatische Lösen komplexer visueller Aufgaben wie hCaptcha und reCAPTCHA hinzugefügt.
- **Dokument zu MP3/WAV:** Fähigkeit zur Erzeugung hochwertiger Audiodateien direkt im Reader integriert.
- **Instagram Stories & TikTok Support:** Analyse von Stories und TikTok-Videos über deren URLs hinzugefügt.
- **Überarbeitung der Audio-Transkription:** Das Modul unterstützt nun Audio- und Videodateien und bietet 3 Modi: Transkribieren, Transkribieren & Übersetzen sowie eine neue Sprach-Synchronfassung ("Dub and Translate", exklusiv für Gemini).
- **Neu gestalteter Update-Dialog:** Neue barrierefreie Oberfläche mit einem scrollbaren Textfeld, in dem sich die Versionsänderungen vor der Installation klar nachlesen lassen.
- **Einheitlicher Status & Bedienung:** Dateidialoge im gesamten Add-on vereinheitlicht und den Befehl 'L' so erweitert, dass er den Fortschritt in Echtzeit meldet.

## Änderungen in 3.5.0

- **Hilfesystem:** Hilfe-Befehl (`H`) innerhalb der Befehlsebene hinzugefügt.
- **Online-Videoanalyse:** Unterstützung für **Twitter (X)** Videos hinzugefügt sowie URL-Erkennung und Stabilität für ein zuverlässigeres Erlebnis verbessert. Also improved URL detection and stability for a more reliable experience.
- **Projektunterstützung:** Optionaler Spendendialog für Benutzer hinzugefügt, die künftige Updates und das kontinuierliche Wachstum des Projekts unterstützen möchten.

## Änderungen in 4.6

**Einzeltaste** (z. B. `1`, `p` oder `F3`): Funktioniert innerhalb der Befehlsebene und global als `NVDA + Umschalt + Taste`. Statt beispielsweise `NVDA+Strg+Umschalt+T` für die Übersetzung zu drücken, drücken Sie nun `NVDA+Umschalt+V` gefolgt von `T`.
**Online-Videoanalyse:** Neue Funktion zur Analyse von YouTube- und Instagram-Videos direkt über eine URL hinzugefügt.

## Änderungen in 1.0

- **Direkter Ausgabemodus:** Option zum Überspringen des Chat-Dialogs, um KI-Antworten sofort per Sprache zu hören.
- **Zwischenablage-Integration:** Einstellung zum automatischen Kopieren von KI-Antworten in die Zwischenablage.

## Änderungen in 3.0

- **Neue Sprachen:** Persisch und Vietnamesisch hinzugefügt.
- **Erweiterte KI-Modelle:** Modellliste mit Präfixen (`[Free]`, `[Pro]`, `[Auto]`) neu organisiert. Unterstützung für **Gemini 3.0 Pro** und **Gemini 2.0 Flash Lite**.
- **Diktat-Stabilität:** Die Stabilität des Intelligenten Diktats wurde deutlich verbessert. Audioclips unter 1 Sekunde werden nun durch eine Sicherheitsprüfung ignoriert, um KI-Halluzinationen und leere Fehler zu vermeiden.
- **Dateihandhabung:** Fehler beim Hochladen von Dateien mit nicht-englischen Namen behoben.
- **Prompt-Optimierung:** Übersetzungslogik verbessert und Vision-Ergebnisse strukturierter aufbereitet.

## 2.1 Tastenkombinationen im Dokumentenleser (Innerhalb des Viewers)

- **Französische und türkische Übersetzungen hinzugefügt.**
- **Formatierte Ansicht:** Schaltfläche "Formatiert anzeigen" in Chat-Dialogen hinzugefügt (Überschriften, Fettdruck, Code).
- **Markdown-Einstellung:** Neue Option „Bereinigtes Markdown im Chat“ in den Einstellungen. Ist sie deaktiviert, sehen Benutzer die rohe Markdown-Syntax (z. B. `**`, `#`) im Chat-Fenster.
- **Dialogverwaltung:** Ein Problem wurde behoben, bei dem sich das Fenster „Text optimieren“ oder Chat-Fenster mehrfach öffneten oder den Fokus nicht korrekt erhielten.
- **Verbesserte Bedienung:** Titel von Dateidialogen einheitlich auf „Öffnen“ gesetzt und überflüssige Sprachansagen (z. B. „Menü wird geöffnet...“) für ein flüssigeres Erlebnis entfernt. for a smoother experience.

## Änderungen in 2.8

- Italienische Übersetzung hinzugefügt.
- **Statusbericht:** Neuer Befehl (NVDA+Strg+Umschalt+I) zum Ansagen des aktuellen Status.
- **HTML-Export:** Speichern-Schaltfläche exportiert nun als formatiertes HTML.
- **Einstellungsoberfläche:** Layout des Einstellungsbereichs durch barrierefreie Gruppierung verbessert.
- **Neue Modelle:** Unterstützung für gemini-flash-latest und gemini-flash-lite-latest hinzugefügt.
- **Sprachen:** Nepali hinzugefügt.
- **Logik des Optimierungsmenüs:** Ein kritischer Fehler wurde behoben, durch den Befehle von „Text optimieren“ fehlschlugen, wenn die NVDA-Oberflächensprache nicht Englisch war.
- **Diktat:** Stille-Erkennung verbessert, um fehlerhafte Textausgaben zu verhindern, wenn keine Sprache eingegeben wurde.
- **Update-Einstellungen:** „Beim Start nach Updates suchen“ ist nun standardmäßig deaktiviert, um den Richtlinien des Add-on-Stores zu entsprechen.
- Code-Bereinigung.

## Änderungen in 2.7

- Projektstruktur auf die offizielle NV Access Vorlage migriert.
- Automatisches Retry bei HTTP 429 (Rate Limit) Fehlern.
- Optimierte Übersetzungs-Prompts für höhere Genauigkeit und eine bessere Handhabung der „Smart Swap“-Logik.
- Russische Übersetzung hinzugefügt.

## Änderungen in 3.6.0

- Übersetzt von **BFW Würzburg** im Rahmen des Projekts "NVDA Nachhaltig"
- Fehlermeldungen überarbeitet, um aussagekräftigere Rückmeldungen zu Verbindungsproblemen zu geben.
- Standard-Zielsprache auf Englisch geändert.

## Änderungen in 2.5

- Native Datei-OCR (NVDA+Strg+Umschalt+F) hinzugefügt.
- "Chat speichern" Schaltfläche hinzugefügt.
- Vollständige Unterstützung für Lokalisierung (i18n) implementiert.
- Akustische Rückmeldungen auf das native tones-Modul von NVDA umgestellt.
- Umstellung auf Gemini File API für bessere PDF- und Audio-Handhabung.
- Absturz beim Übersetzen von Text mit geschweiften Klammern behoben.

## Änderungen in 2.1.1

- Es wurde ein Fehler behoben, bei dem die Variable [file_ocr] in benutzerdefinierten Prompts nicht ordnungsgemäß funktionierte.

## Änderungen in 3.1.0

- Standardisierung aller Kürzel auf NVDA+Strg+Umschalt, um Konflikte mit dem Laptop-Layout zu vermeiden.

## Änderungen in 2.0

- Integriertes Auto-Update-System.
- Intelligenter Übersetzungscache hinzugefügt.
- Konversationsgedächtnis für Kontext im Chat hinzugefügt.
- Separater Befehl für Zwischenablage-Übersetzung (NVDA+Strg+Umschalt+Y).
- KI-Prompts optimiert, um die Ausgabe strikt in der Zielsprache zu erzwingen.
- Absturz durch Sonderzeichen im Eingabetext behoben.

## Änderungen in 1.5

- Unterstützung für über 20 neue Sprachen.
- Interaktiver Optimierungs-Dialog für Folgefragen.
- Native "Intelligentes Diktat" Funktion.
- Kategorie „KI Assistent“ im NVDA-Dialog „Eingabegesten“ hinzugefügt.
- COMError-Abstürze in bestimmten Anwendungen wie Firefox und Word behoben.
- Automatischer Wiederholungsmechanismus bei Serverfehlern hinzugefügt.

## Änderungen in 2.9

- Erstveröffentlichung.
