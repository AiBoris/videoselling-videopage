# page.json – Schema

Alle Textfelder können `{{firstname}}` / `{{company}}`, `**fett**` und Zeilenumbrüche enthalten. Umlaute einfach normal schreiben, der Build wandelt sie in HTML-Entities um.

```json
{
  "name": "firma-zielunternehmen",
  "recipient": {"firstname": "Julia", "company": "Muster AG"},
  "meta": {"title": "Für {{company}}: …", "description": "Ein Satz zum Nutzen.", "lang": "de"},
  "theme": {"primary":"#1F6FEB","primary_text":"#FFFFFF","ink":"#0D1B2A","text":"#4A5568","bg":"#F7F8FA",
            "hero_bg":"#FFFFFF","card":"#FFFFFF","dark":"#0D1B2A","icon_bg":"#E6F0FF",
            "font":"Inter","font_source":"google|fontshare|none","radius":16,"max_width":1140},
  "sections": [ … ]
}
```

`recipient` ist Pflicht. Der Build ersetzt `{{firstname}}` / `{{company}}` überall fest; bleibt danach eine `{{…}}`-Variable übrig, bricht er mit Fehler ab.

## Sektionen

```text
{"type":"nav","logo":"URL","logo_alt":"","button":{"label":"Termin vereinbaren","href":"#termin"},"bg":"#052A5E"}

{"type":"hero","greeting":"Hallo {{firstname}},","headline":"Wie … bei **{{company}}** …?","text":"…",
 "media":{"kind":"video","src":"https://<player-url>","sticky":"top-left"},
 "media_side":"right|left|below","video_first_on_phone":true,
 "buttons":[{"label":"…","href":"#termin"},{"label":"Weiterlesen","href":"#idee","style":"ghost"}],
 "note":"30 Minuten, unverbindlich.","fold":true,"fold_logos":true}

{"type":"stats","headline":"…","text":"…","items":[{"value":"120+","label":"Teams"}],"note":"Angaben laut firma.com"}
{"type":"logos","dark":false,"headline":"optional","images":["URL","…"]}
{"type":"features","headline":"…","text":"…","card_title":"…","items":[{"icon":"🧩","text":"…"}],"image":"URL"}
{"type":"steps","headline":"…","cols":3,"items":[{"title":"…","text":"…"}]}
{"type":"testimonials","headline":"…","items":[{"quote":"…","name":"…","role":"…","image":"URL"}]}
{"type":"faq","headline":"…","items":[{"q":"…","a":"…"}]}
{"type":"cta","headline":"…","text":"…","button":{"label":"…","href":"https://…"}}
{"type":"text","headline":"…","text":"…"}
{"type":"video","headline":"…","media":{"kind":"video","src":"https://<player-url>"}}
{"type":"calendar","id":"termin","headline":"…","text":"…","url":"https://<kalender-link>","height":860,"height_phone":1040}
{"type":"footer","text":"…","links":[{"label":"Impressum","href":"https://…"}]}
```

Jede Sektion kennt optional `id` (Anker für `#…`-Buttons, weiches Scrollen) und `bg`. Buttons mit `http…` öffnen in einem neuen Tab.

## Video

- `"src": "<Player-URL>"` – z. B. Livid, Vimeo, YouTube (`/embed/…`), Google Drive (`/preview`).
- `"code": "<kompletter Embed-Code>"` – der Build holt sich die Player-URL aus dem `<iframe src=…>`.
- `"placeholder": "Hier kommt das Video hin"` – neutraler Platzhalter, bis das echte Video da ist (der Build warnt).
- `media.kind` kann auch `image` (`src`) oder `none` sein.

## Above the fold

Standard im Hero (`"fold": false` schaltet es ab): Auf Desktop/Laptop füllen Nav + Hero (+ direkt folgende Logo-Leiste) genau den ersten Bildschirm (max. 1000 px). Die Höhe kommt per Script von der umgebenden Seite, nie über Viewport-Einheiten im iframe. `**…**` in der Headline wird zur Marker-Hervorhebung (gut für `{{company}}`). Auf dem Handy bleibt die natürliche Höhe (Video zuerst).

## Mini-Player

`"sticky": "top-left"` (auch `top-right`, `bottom-left`, `bottom-right`): Nur solange das Video LÄUFT und aus dem Bild gescrollt ist, schrumpft es auf 340 px (Handy 52 % Breite) und folgt dem Besucher in dieser Ecke, mit × zum Schliessen. Livid (player.js), Vimeo und YouTube melden Play/Pause per postMessage; bei Playern ohne API (Google Drive) gilt ein Klick ins Video als Start.
