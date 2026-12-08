---
name: videoselling-videopage
description: "Builds a FINISHED personalised video page for ONE recipient (first name + target company written into the code, no visible variables, no mapping) for a company's offer, in the company's look, as an HTML block that works as Sendr 'Custom Embed' AND as a standalone web page without Sendr. Content comes from a website URL, a short question round (Abfrage), a PDF or a presentation (PPTX / Google Slides / Keynote PDF) – or any combination. Delivers sendr-embed.html, seite.html and kopieren.html; no hosting, no Sendr setup, no URL. Always asks for the recipient's name and target company and for the CTA, and clarifies the recipient's goal before writing the hero question. Use it when someone says 'videoselling-videopage', 'videoselling videopage', 'fertige personalisierte Videoseite', 'Videopage für <Name> von <Firma>', 'personalisierte Videopage ohne Variablen', 'Videopage aus Website/PDF/Präsentation', 'Videoseite aus dieser Präsentation', 'personalised video page', 'video landing page for one prospect'. Not for videos themselves, Sendr campaigns or hosting."
---

# videoselling-videopage – fertige personalisierte Videoseite

Eine Seite für **einen** Empfänger, im Look der Firma, mit ihrem Angebot, ihrem Video und ihrem CTA. Vorname und Zielunternehmen des Empfängers stehen **fest im Code** – keine sichtbaren Variablen, kein Mapping. Nächster Empfänger = neuer Ordner mit kopierter `page.json` und neuem `recipient`.

**Nicht in diesem Skill:** kein Sendr-Setup, keine Kampagne, kein Hosting, keine URL, kein Hochladen. Ergebnis ist der fertige Code; wo und wie er läuft, entscheidet der Nutzer.

Dateien (im Skill-Ordner):
- `scripts/build.py` – baut aus `page.json` die Seite: Name/Firma fest einsetzen, Begrüssungszeile, Variablen-Sperre, festes Video aus Embed-Code bzw. Platzhalter, Zahlen-Leiste `stats`, `seite.html`.
- `scripts/engine.py` – Sektionen, CSS und Sendr-Technik (wird von `build.py` geladen, nicht direkt aufrufen).
- `scripts/harness.html` – Nachbau von Sendrs Rahmen für `test.html`.
- `template/page.json` – Startdatei (fiktives Beispiel im Brief-Stil, baut sofort).
- `docs/page-json.md` – vollständiges Schema aller Sektionen.

## Ablauf – Schritt für Schritt, jeder Schritt mit Freigabe

Nie alles in einem Rutsch durchbauen. Jeden Schritt kurz zeigen (max. 5 Zeilen), dann „Freigeben?“ fragen und auf das Ja warten.

### 1. Empfänger, CTA und Quellen klären (ein Frage-Menü)

**Name und Zielunternehmen IMMER abfragen:** Vorname des Empfängers (bei Sie-Anrede auf Wunsch „Frau/Herr <Nachname>“) und Zielunternehmen, oder Testnamen (Julia / Muster AG), die später getauscht werden. Dazu, wo die Personalisierung sichtbar ist (Standard: Begrüssung im Hero, Firma in der Headline, Firma im CTA-Band).

Welche Quellen? (Mehrfachauswahl) **Website-URL**, **Abfrage**, **PDF**, **Präsentation**. Dazu, falls nicht genannt: das Video (Embed-Code oder Player-URL) und die Anrede (wie auf der Website der Firma; unklar → fragen).

**CTA IMMER abfragen – auch wenn Website, PDF oder Präsentation schon einen nahelegen:** Was soll der Besucher am Ende tun? Optionen aus den Quellen vorschlagen (z. B. Termin im eingebetteten Kalender, Kontaktseite der Firma, Anruf, E-Mail, Demo, Anmeldung/Kauf) + Freitext; dazu Ziel-Link bzw. Kalender-Link und Button-Text. Nie selbst festlegen.

Projektordner: `videopages/<firma>-<zielunternehmen>/` im aktuellen Arbeitsordner (Quellen und `BRIEF.md` einmal je Firma, z. B. in `videopages/<firma>-allgemein/`; pro Empfänger nur `page.json` kopieren).

### 2. Quellen auswerten → `BRIEF.md`

- **Website:** mit einem Browser-Tool öffnen (z. B. Claude in Chrome: `get_page_text`) oder per WebFetch lesen – Startseite + 1–3 relevante Unterseiten (Angebot, Ablauf, Referenzen, FAQ). Look erfassen: Logo-URL, Primärfarbe (Buttons), Text-/Hintergrundfarben, Schrift (mit Browser-Tool per `getComputedStyle`). Nur sichtbarer Text zählt, nie ausgeblendete Abschnitte.
- **Abfrage:** kurze Fragen an den Nutzer, je Frage mit sinnvollen Optionen + Freitext, **nie fragen, was eine andere Quelle schon beantwortet**: Angebot in einem Satz · Zielgruppe (Rolle) · die 3 wichtigsten Nutzen · Ablauf/Schritte · Belege (Kunden, Zahlen, Stimmen – nur echte) · Anrede. (Der CTA wird immer separat abgefragt, siehe Schritt 1.)
- **PDF:** mit `Read` (bei > 10 Seiten `pages` in Blöcken). Bilder/Logos nur als URL von der Website, nichts Grosses einbetten.
- **Präsentation:** PPTX → Text je Folie auslesen (PPTX-Skill, falls vorhanden, sonst `python-pptx`); Google Slides → Slides-Connector oder als PDF exportieren lassen; Keynote → als PDF exportieren lassen.
- **Kombination:** alles in eine `BRIEF.md`: Firma, Angebot, Zielgruppe, Nutzen, Ablauf, Belege, CTA, Look – **bei jeder Angabe die Quelle** (Website / Abfrage / PDF S. 4 / Folie 7). Bei Widerspruch gilt Abfrage vor PDF/Präsentation vor Website; Widersprüche in einer Zeile nennen.

Kurz zeigen, **Freigeben?**

### 2b. Ziel des Empfängers klären → Hero-Frage (Pflicht)

Bevor ein Text entsteht, drei Fragen beantworten und mit dem Nutzer abklären:

1. **Was ist das Ziel des Empfängers mit dem Angebot?** Nicht was er tut, sondern welches Ergebnis er will. Aus den Quellen ableiten, 2–3 Ziele nennen und das eigentliche markieren, mit Quelle oder als „meine Ableitung“ gekennzeichnet. Beispiel Online-Prüfungsvorbereitung → Sprachschule: (1) mehr Teilnehmende bestehen die Prüfung ← eigentliches Ziel, (2) weniger Aufwand für Lehrkräfte, (3) Material rechtssicher im Unterricht.
2. **Wie lässt sich das als EINE klare, einfache Frage formulieren?** 2–3 Varianten (A/B/C), je in einer Zeile, mit Empfehlung zuerst; die Frage nennt die Firma des Empfängers, zielt auf das Ergebnis und unterstellt nichts. Beispiel: „Wie bestehen möglichst viele Ihrer Teilnehmenden bei <Firma> die Deutschprüfung?“
3. **Deute ich das richtig?** Ziel und Varianten dem Nutzer vorlegen und fragen („Ist das das Ziel? Welche Frage?“), nie still festlegen. Erst nach der Antwort weiter.

Die gewählte Frage trägt die ganze Seite: Das Video beantwortet sie, jeder Abschnitt zahlt auf dieses Ziel ein, der CTA ist der nächste Schritt dahin. In `BRIEF.md` unter „Ziel + Hero-Frage“ festhalten.

### 3. Seitenplan

Sektionen in Reihenfolge, je eine Zeile: was dort steht und aus welcher Quelle. Standard: Nav → Hero (Begrüssung + Frage, Video gross) → woher die Idee/Belege kommen → was es für den Empfänger bedeutet → Wege/Ablauf → Stimmen (nur echte) → Fragen (nur wenn Quelle) → Einladung zum CTA mit Gruss → Footer der Firma (Impressum, Datenschutz). Jede Zeile des Plans schon als anknüpfender Satz formulieren. Leere Sektionen fallen weg. **Freigeben?**

### 4. Texte + Build

`page.json` aus `template/page.json` füllen (Schema: `docs/page-json.md`). Empfänger: `"recipient": {"firstname": "Julia", "company": "Muster AG"}`; in den Texten stehen `{{firstname}}` / `{{company}}`, der Build schreibt die Werte fest ein. Begrüssung: Hero `"greeting": "Hallo {{firstname}},"`. Video fest:
`"media": {"kind":"video","src":"https://<player-url>"}` oder `"media": {"kind":"video","code":"<kompletter Embed-Code>"}` (der Build holt sich die Player-URL daraus). Noch kein Video → `"media": {"kind":"video","placeholder":"Hier kommt das Video hin"}` (neutraler Platzhalter, Build warnt).

Zusätzliche Sektion – Zahlen-Leiste: `{"type":"stats","items":[{"value":"9 500+","label":"Übungen"}, …],"note":"Angaben laut <firma>.com"}` (nur echte Zahlen, kleine Quellenzeile). `meta.title` z. B. `Für {{company}}: <kurzer Nutzen> mit <Firma>`, `meta.description` ein Satz zum Nutzen.

```bash
python3 ~/.claude/skills/videoselling-videopage/scripts/build.py videopages/<ordner>/page.json --shots
```

Muss melden: `variables: none (fertige Seite)`, `fixed: firstname=…, company=…`, `ASCII only: True`, keine ERROR-Zeile. Exit 1 = harter Fehler (kein `recipient`, übrige Variable `{{…}}`, kein Video, Block > 60 000 Bytes). Mit `--shots` (braucht Chrome, für die Handy-Ansicht Pillow) dann `shot-fold-1280x720.png` und `shot-fold-phone.png` selbst prüfen (Read): Hero mit Video und Button auf dem ersten Bildschirm, nichts überlappt.

**Live zeigen:** im Ordner `videopages/` einen lokalen Server starten (`python3 -m http.server 8000 --bind 127.0.0.1`, im Hintergrund) und `http://localhost:8000/<ordner>/seite.html` im Browser öffnen (mit Browser-Tool, falls vorhanden). Vorher selbst prüfen, dass das Video abspielt und die Buttons zum Ziel springen. Änderungen in `page.json`, neu bauen, mit `?v=<n>` neu laden. **Freigeben?**

### 5. Übergabe

- `sendr-embed.html`, `seite.html` und `kopieren.html` übergeben (Pfade nennen bzw. als Datei schicken); `kopieren.html` im Browser öffnen – dort steht der Code mit einem Kopier-Button.
- Eine Zeile: In Sendr → Add section → Custom Embed → einfügen (Name und Firma stehen schon drin, keine Variablen, kein Mapping). Ohne Sendr → `seite.html` ist eine fertige eigenständige Webseite (Titel und Beschreibung gesetzt) für jedes Hosting.
- Kein Hosting, kein Sendr-Setup, keine URL – nur auf ausdrücklichen Wunsch.

## Text-Regeln (hart)

**Eine BOTSCHAFT, keine Website:** Die Seite ist ein persönlicher Brief der Firma an den Empfänger, menschlich und flüssig formuliert, kein Baukasten aus Marketing-Sprüchen und Label-Überschriften.
- **Hero = EINE klare, einfache Frage:** „Hallo Julia,“ → „Wie bestehen möglichst viele Ihrer Teilnehmenden bei <Firma> die Deutschprüfung?“ Nie verschachtelt („Wir haben uns gefragt, wie …“), keine Einleitungsfloskel. Die Frage zielt auf das **Ziel des Empfängers** (das Ergebnis, das er mit dem Angebot erreichen will), nicht auf die Tätigkeit: „Wie bestehen möglichst viele Ihrer Teilnehmenden …?“ statt „Wie können Ihre Gruppen gezielt üben?“. Ablauf dafür: Schritt 2b.
- **Kurze Sätze überall:** ein Gedanke pro Satz, keine Nebensatz-Ketten. Lieber zwei Sätze als ein verschachtelter.
- Aufbau wie ein Brief: Begrüssung + klare Frage → Hinweis aufs Video und darauf, dass darunter alles zum Nachlesen steht → Abschnitte → Einladung zum nächsten Schritt → Gruss („Herzliche Grüße, Ihr Team von <Firma>“).
- **Jede Überschrift ist ein Satz, der an den vorigen Abschnitt anknüpft** („Die Idee dahinter kommt aus dem Unterricht“ → „Was das für Ihren Unterricht bedeutet“ → „Es gibt zwei Wege“). Keine nackten Labels wie „Vorteile“, „Unsere Leistungen“, „Was Kunden sagen“, keine Eyebrow-Zeilen über der Headline.
- Listen lesen sich als ein Satz: Kartentitel „Im Lehrerbereich können Sie“ + Punkte, die ihn fortsetzen („eigene Gruppen anlegen, …“, „und Fragen direkt in der Gruppe beantworten.“).
- Keine Slogans, keine Superlative, kein „alles an einem Ort“-Sprech; konkret sagen, was der Empfänger davon hat.
- Vor dem Build den ganzen Text einmal am Stück lesen: Klingt er wie ein Mensch, der schreibt? Versteht man jeden Übergang?
- **Personalisiert, aber fertig:** Name und Zielunternehmen nur an den vereinbarten Stellen, nie eine sichtbare Variable. Über das Zielunternehmen nichts behaupten, was nicht aus einer Quelle stammt; nie erzählen, was der Empfänger macht. Satzbau so wählen, dass jeder Firmenname passt („für die Gruppen von <Firma>“ statt „der <Firma>“).
- **Keine Befehle:** keine Imperative in Headlines, Texten, Notes („So testen Sie …“ statt „Testen Sie …“). Ausnahme nur reine Button-Labels („Termin vereinbaren“).
- **Keine negativen Unterstellungen:** Probleme nie pauschal dem Empfänger zuschreiben, nie absolut („manchmal“, „oft“ statt „nie/immer/alle“); Nutzen und Funktionen bleiben direkt. Nichts, was die Zielgruppe abwertet (z. B. „besser als klassische Kurse“ an eine Sprachschule).
- **Nie gegen den eigenen Übertragungsweg** (E-Mail, LinkedIn, Link, Seite, Video): nichts von „geht unter“, „wird übersehen“, „im vollen Postfach“.
- Nutzen zuerst, konkret statt Floskel; „Personen“ statt „Leute“.
- Zahlen, Logos, Kundenstimmen nur aus echten Quellen (Website, PDF, Präsentation, Angaben des Nutzers). Nichts erfinden; Quelle klein, nie belehrend.
- Eine Anrede auf der ganzen Seite (Sie / du / ihr), passend zur Firma.

## Technik

- Block < 60 000 Bytes (Sendr verwirft grössere still), Bilder nur als URL (kleine SVG-Logos als data-URL gehen), Klassen ohne „embed“/„widget“, Ausgabe nur ASCII (Umlaute werden zu HTML-Entities).
- Kein `100vh` im Block – die Höhe kommt per Script von der umgebenden Seite.
- `seite.html` setzt den Block in einen iframe auf einer schlichten Host-Seite, genau wie Sendr. Dadurch verhalten sich Höhe, „Above the fold“ und der Mini-Player gleich wie in Sendr.
- Mini-Player (`"sticky": "top-left"` …) und Anker-Buttons (`#termin`, `#vorteile`) funktionieren in beiden Varianten.
