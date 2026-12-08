# videoselling-videopage

Ein Skill für Claude Code (und andere Agenten mit Skill-Unterstützung), der eine **fertige, personalisierte Videoseite** für **einen** Empfänger baut – im Look der Firma, mit ihrem Angebot, ihrem Video und ihrem Call-to-Action.

- Vorname und Zielunternehmen des Empfängers stehen **fest im Code** – keine sichtbaren Variablen, kein Mapping.
- Inhalte aus einer **Website-URL**, einer kurzen **Abfrage**, einem **PDF** oder einer **Präsentation** – oder einer Kombination.
- Die Seite ist eine **Botschaft**, kein Baukasten: Begrüssung, eine klare Frage zum Ziel des Empfängers, das Video als Antwort, darunter alles zum Nachlesen, am Ende eine Einladung mit Gruss.
- Ergebnis läuft als **Sendr „Custom Embed“** und genauso als **eigenständige Webseite** ohne Sendr.

![Beispiel](docs/beispiel.png)

## Installation

```bash
git clone https://github.com/AiBoris/videoselling-videopage.git ~/.claude/skills/videoselling-videopage
```

Danach Claude Code neu starten. Der Skill startet, wenn du zum Beispiel schreibst: „Erstelle eine Videopage für Julia von der Muster AG aus https://firma.de“.

**Voraussetzungen:** Python 3.8 oder neuer (nur Standardbibliothek). Optional für Screenshots: Google Chrome oder Chromium (Pfad notfalls per `CHROME_PATH`) und `pip install pillow`.

## So läuft es ab

1. **Klären:** Name und Zielunternehmen des Empfängers, der CTA (immer abgefragt) und die Quellen.
2. **Quellen auswerten:** alles in eine `BRIEF.md`, bei jeder Angabe die Quelle.
3. **Ziel des Empfängers klären:** Was will er erreichen? Daraus wird die eine Frage im Hero – mit Varianten zur Auswahl.
4. **Seitenplan**, dann **Texte und Build**, dann live im Browser ansehen.
5. **Übergabe:** `sendr-embed.html`, `seite.html`, `kopieren.html`.

Jeder Schritt wird kurz gezeigt und erst nach Freigabe fortgesetzt.

## Build von Hand

```bash
cp ~/.claude/skills/videoselling-videopage/template/page.json meine-seite/page.json
python3 ~/.claude/skills/videoselling-videopage/scripts/build.py meine-seite/page.json --shots
```

Ausgaben neben `page.json`:

| Datei | Wofür |
|---|---|
| `sendr-embed.html` | Block für Sendr: Add section → Custom Embed → einfügen (ASCII, < 60 000 Bytes) |
| `seite.html` | dieselbe Seite als eigenständige Webseite, für jedes Hosting |
| `kopieren.html` | der Code in einer Box mit „Code kopieren“-Button |
| `test.html` | der Block im Nachbau von Sendrs Rahmen |
| `shot-*.png` | Screenshots Desktop, Handy und erster Bildschirm (mit `--shots`) |

Das Schema aller Sektionen steht in [`docs/page-json.md`](docs/page-json.md).

## Ansehen

```bash
cd meine-seite && python3 -m http.server 8000 --bind 127.0.0.1
```

Dann `http://localhost:8000/seite.html` öffnen.

## Lizenz

MIT – siehe [LICENSE](LICENSE).
