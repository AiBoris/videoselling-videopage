#!/usr/bin/env python3
"""videoselling-videopage: FERTIGE personalisierte Videoseite fuer EINEN Empfaenger, im Look der Firma.

  python3 scripts/build.py <ordner>/page.json [--shots]

page.json-Sektionen (nav, hero, logos, features, steps, testimonials, faq,
cta, text, video, calendar, footer). Unterschiede:
  - "recipient": {"firstname": "Julia", "company": "Sprachschule Muster"} ist Pflicht. In allen Texten stehen
    {{firstname}} / {{company}} als Platzhalter; der Build schreibt die Werte FEST ein -> keine sichtbaren
    Variablen, kein Mapping in Sendr. Uebrige {{...}} = Fehler. Kein "presentation"-Modus.
  - Hero "greeting": "Hallo {{firstname}}," -> Begruessungszeile ueber der Headline
  - das Video ist fest: "media": {"kind":"video","src":"<Player-URL>"} oder "code": "<kompletter Embed-Code>"
  - zusaetzlich seite.html: eigenstaendige Webseite ohne Sendr (Titel/Beschreibung aus page.json "meta")

Ausgaben neben page.json:
  sendr-embed.html  Block fuer Sendrs "Custom Embed" (ASCII, < 60 000 Bytes)
  seite.html        dieselbe Seite als eigenstaendige Webseite (laeuft ohne Sendr, z. B. auf eigenem Hosting)
  kopieren.html     Code in einer Box mit 'Code kopieren'
  test.html         Block im Nachbau von Sendrs Rahmen
  shot-*.png        mit --shots
Rendering, CSS und Sendr-Technik kommen aus scripts/engine.py (im selben Ordner).
"""
import html, importlib.util, json, os, re, sys

_spec = importlib.util.spec_from_file_location("sendr_build", os.path.join(os.path.dirname(os.path.abspath(__file__)), "engine.py"))
sb = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(sb)

SKILL = "videoselling-videopage"
IFRAME_SRC = re.compile(r'<iframe\b[^>]*\bsrc\s*=\s*["\']([^"\']+)["\']', re.I)


def placeholder_src(label):
    """Video placeholder as a data: URL (works in Sendr and standalone, no file needed)."""
    import urllib.parse
    doc = ('<html style="height:100%"><body style="margin:0;height:100%;display:flex;align-items:center;justify-content:center;background:#1d2330;'
           'color:#fff;font:600 20px/1.4 Arial,sans-serif;text-align:center">&#9654;&nbsp; ' + html.escape(label) + '</body>')
    return "data:text/html;charset=utf-8," + urllib.parse.quote(doc)


# ---------- extra section: numbers strip ("stats") ----------
def s_stats(s):
    items = "".join(f'<div class="sp-stat"><b>{sb.esc(i.get("value"))}</b><span>{sb.esc(i.get("label"))}</span></div>'
                    for i in s.get("items", []))
    note = f'<p class="sp-stat-note">{sb.esc(s["note"])}</p>' if s.get("note") else ""
    return sb.sec_open(s, "sp-band sp-center sp-stats-band") + f'<div class="sp-wrap">{sb.head(s)}<div class="sp-stats">{items}</div>{note}</div></section>'


STATS_CSS = """<style>
.sp-stats-band{padding-top:40px !important;padding-bottom:40px !important}
.sp-stats{display:grid;grid-template-columns:repeat(auto-fit,minmax(170px,1fr));gap:16px;margin-top:8px}
.sp-stat{background:var(--card);border-radius:var(--r);padding:22px 16px;box-shadow:0 8px 28px rgba(0,0,0,.06)}
.sp-stat b{display:block;font-size:38px;line-height:1.1;font-weight:700;color:var(--p)}
.sp-stat span{display:block;margin-top:6px;font-size:15px;color:var(--tx);font-weight:500}
.sp-stat-note{margin-top:12px !important;font-size:12px;color:var(--tx);opacity:.75}
@media (max-width:767px){.sp-stats{grid-template-columns:1fr 1fr}.sp-stat b{font-size:30px}}
</style>"""
GREET_CSS = """<style>
.sp-greet{margin:0 0 10px !important;font-size:22px;line-height:1.3;font-weight:600;color:var(--ink)}
/* a message, not a slogan: the sentence after the greeting is set calmer than a marketing headline */
.sp-hero-band .sp-greet+h1{font-size:clamp(28px,2.5vw,38px) !important;line-height:1.22 !important;letter-spacing:-.01em}
@media (max-width:767px){.sp-greet{font-size:19px}.sp-hero-band .sp-greet+h1{font-size:26px !important}.sp-nav .sp-btn{display:none}}
</style>"""
sb.SECTIONS["stats"] = s_stats
_css = sb.css
sb.css = lambda t: _css(t) + STATS_CSS + GREET_CSS

ALIASES = {"firstname": "firstname", "first_name": "firstname", "vorname": "firstname", "name": "firstname",
           "company": "company", "firma": "company", "unternehmen": "company"}


def personalise(cfg, errors):
    """Writes the recipient's name and company into every text of page.json (sections + meta)."""
    r = cfg.get("recipient") or {}
    if not r.get("firstname") or not r.get("company"):
        errors.append('page.json needs "recipient": {"firstname": "...", "company": "..."} - ask the user for name and target company')
        return r
    vals = {"firstname": r["firstname"].strip(), "company": r["company"].strip()}
    def sub(v):
        if isinstance(v, str):
            return sb.TOKEN.sub(lambda m: vals.get(ALIASES.get(m.group(1).strip().lower(), ""), m.group(0)), v)
        if isinstance(v, list):
            return [sub(x) for x in v]
        if isinstance(v, dict):
            return {k: (x if k in ("logo", "src", "code", "url", "href", "image", "images") else sub(x)) for k, x in v.items()}
        return v
    cfg["sections"] = sub(cfg["sections"])
    if cfg.get("meta"):
        cfg["meta"] = sub(cfg["meta"])
    return vals


def fixed_videos(cfg, errors):
    """"code": kompletter Embed-Code (Livid, Drive, Vimeo, YouTube, Loom ...) -> "src" seines Players.
    "placeholder": "Text" -> neutraler Platzhalter, bis das echte Video da ist (WARN)."""
    for s in cfg["sections"]:
        m = s.get("media")
        if not m or m.get("kind") != "video":
            continue
        if m.get("placeholder") and not (m.get("src") or m.get("code")):
            m["src"] = placeholder_src(m["placeholder"] if isinstance(m["placeholder"], str) else "Hier kommt das Video hin")
            print(f'WARN section "{s.get("type")}": video placeholder - replace it with "src" or "code" before use')
            continue
        if m.get("code") and not m.get("src"):
            found = IFRAME_SRC.findall(m["code"])
            if not found:
                errors.append(f'section "{s.get("type")}": no <iframe src="..."> in media.code')
                continue
            src = html.unescape(found[0])
            m["src"] = "https:" + src if src.startswith("//") else src
        if not m.get("src"):
            errors.append(f'section "{s.get("type")}": video needs "src" or "code" (one fixed video for everyone, no Sendr variable)')


def standalone(code, cfg):
    """seite.html: the same block in an iframe on a plain host page - exactly the setup it has in Sendr
    (the block's script sizes its iframe and the sticky player reads the host page's scroll)."""
    meta = cfg.get("meta", {})
    title = html.escape(meta.get("title") or cfg.get("name", "Videoseite"))
    desc = html.escape(meta.get("description", ""), quote=True)
    lang = html.escape(meta.get("lang", "de"), quote=True)
    bg = html.escape(dict(sb.DEFAULT_THEME, **cfg.get("theme", {})).get("bg", "#ffffff"), quote=True)
    # same wrapper class as Sendr's iframe: the builder's font rule is scoped to .custom-embed-content
    inner = ('<!doctype html><html><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">'
             '<style>html,body{margin:0;padding:0}.custom-embed-content{width:100%}</style></head><body>'
             f'<div class="custom-embed-content">{code}</div></body></html>')
    src = html.escape(inner, quote=True)
    page = (f'<!doctype html><html lang="{lang}"><head><meta charset="utf-8">'
            '<meta name="viewport" content="width=device-width,initial-scale=1">'
            f'<title>{title}</title>' + (f'<meta name="description" content="{desc}">' if desc else "")
            + f'<meta property="og:title" content="{title}">' + (f'<meta property="og:description" content="{desc}">' if desc else "")
            + f'<style>html,body{{margin:0;padding:0;background:{bg}}}#sp-host{{display:block;width:100%;height:100vh;border:0;overflow:hidden}}</style>'
            '</head><body>'
            '<iframe id="sp-host" title="Videoseite" scrolling="no" allow="autoplay; encrypted-media; picture-in-picture; fullscreen" '
            'allowfullscreen sandbox="allow-scripts allow-forms allow-popups allow-same-origin allow-presentation '
            f'allow-popups-to-escape-sandbox allow-top-navigation-by-user-activation" srcdoc="{src}"></iframe>'
            '</body></html>')
    return page.encode("ascii", "xmlcharrefreplace").decode("ascii")


def main():
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    path = os.path.abspath(sys.argv[1])
    cfg = json.load(open(path, encoding="utf-8"))
    outdir = os.path.dirname(path)
    errors = []
    if cfg.get("presentation"):
        errors.append('"presentation" is not supported by this skill - remove it')
        cfg.pop("presentation")
    vals = personalise(cfg, errors)
    fixed_videos(cfg, errors)
    greet = next((s.get("greeting") for s in cfg["sections"] if s.get("type") == "hero" and s.get("greeting")), "")
    code = sb.build(cfg)
    if greet:   # greeting line above the hero headline
        code = code.replace("<h1>", f'<p class="sp-greet">{sb.esc(greet)}</p><h1>', 1)
        code = code.encode("ascii", "xmlcharrefreplace").decode("ascii")
    tokens = sorted(set(sb.TOKEN.findall(code)))
    if tokens:
        errors.append("unresolved variables (only {{firstname}} / {{company}} are filled in): "
                      + ", ".join("{{%s}}" % k for k in tokens))
    plain = html.unescape(code)
    for k, v in (vals or {}).items():
        if v and v not in plain:
            print(f"WARN {k} '{v}' does not appear on the page - is it really personalised?")
    open(os.path.join(outdir, "sendr-embed.html"), "w", encoding="ascii").write(code)
    open(os.path.join(outdir, "seite.html"), "w", encoding="ascii").write(standalone(code, cfg))
    open(os.path.join(outdir, "kopieren.html"), "w", encoding="ascii").write(
        sb.copy_page(code, cfg.get("name", "page")).replace(
            "In der Sendr-Vorlage: Add section &rarr; Custom Embed &rarr; einf&uuml;gen.",
            "In Sendr: Add section &rarr; Custom Embed &rarr; einf&uuml;gen. Ohne Sendr: die Datei seite.html verwenden."))
    test_path = os.path.join(outdir, "test.html")
    open(test_path, "w", encoding="utf-8").write(sb.harness(code, {}))
    problems, _, _, neg = sb.checks(code, cfg)
    problems = errors + problems
    if not (cfg.get("meta") or {}).get("title"):
        print('WARN page.json has no "meta": {"title": ..., "description": ...} - seite.html uses the name as title')
    print(f"sendr-embed.html  {len(code)} bytes, ASCII only: {not any(ord(c) > 127 for c in code)}")
    print("variables: none (fertige Seite)" if not tokens else "variables: " + ", ".join(tokens))
    if vals:
        print(f"fixed: firstname={vals.get('firstname')!r}, company={vals.get('company')!r}")
    if neg:
        print("WARN wording may imply a negative assumption about the reader:", ", ".join(neg))
    for p in problems:
        print("ERROR", p)
    if "--shots" in sys.argv:
        for r in sb.shots(test_path, outdir):
            print("shot:", r)
    print("test page:", test_path)
    print("standalone:", os.path.join(outdir, "seite.html"))
    print("copy page:", os.path.join(outdir, "kopieren.html"))
    sys.exit(1 if problems else 0)


if __name__ == "__main__":
    main()
