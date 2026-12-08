#!/usr/bin/env python3
"""Page engine (based on a Sendr Custom Embed builder): page.json -> one HTML block. Used by build.py, not called directly.

Usage:
  python3 build.py <project>/page.json            build + check + test page
  python3 build.py <project>/page.json --copy     ... and put the HTML on the clipboard (UTF-8 safe, verified)
  python3 build.py <project>/page.json --shots    ... and render desktop + phone screenshots with headless Chrome

Outputs next to page.json:
  sendr-embed.html   the code that goes into Sendr (pure ASCII: every umlaut/emoji is an HTML entity)
  kopieren.html      the code in a box with a 'Code kopieren' button
  test.html          the same code inside a replica of Sendr's iframe wrapper, filled with the sample values
  shot-desktop.png / shot-phone.png (with --shots)
"""
import html, json, os, re, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
import shutil
CHROME = next((c for c in [os.environ.get("CHROME_PATH", ""),
                           "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
                           "/Applications/Chromium.app/Contents/MacOS/Chromium",
                           r"C:\Program Files\Google\Chrome\Application\chrome.exe",
                           shutil.which("google-chrome") or "", shutil.which("chromium") or "",
                           shutil.which("chromium-browser") or ""] if c and os.path.exists(c)), "")

DEFAULT_THEME = {
    "primary": "#FFC109", "primary_text": "#010101", "ink": "#140424", "text": "#5C6277",
    "bg": "#F8F9FA", "hero_bg": "#FFFCF2", "card": "#FFFFFF", "dark": "#070D17",
    "icon_bg": "#FBC92E", "font": "Satoshi", "font_source": "fontshare", "radius": 16, "max_width": 1140,
}
DEFAULT_SAMPLE = {"firstname": "Julia", "first_name": "Julia", "company": "Muster AG", "embded": "", "video_id": ""}
# words that usually mean a negative assumption about the reader 
NEGATIVE = ["brutal", "mangelnd", "schmerzhaft", "versag", "verlieren sie", "verliert ihr", "verlierst du",
            "ihr problem", "ihre schwäche", "veraltet", "sitzen bleiben", "peinlich"]

TOKEN = re.compile(r"\{\{\s*([^{}]+?)\s*\}\}")


# ---------- text helpers ----------
def esc(s):
    """Escape text for HTML but keep {{tokens}}; **bold** and line breaks allowed."""
    s = html.escape(str(s or ""), quote=False)
    s = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", s)
    return s.replace("\n", "<br>")


def attr(s):
    return html.escape(str(s or ""), quote=True)


def link(btn, cls="sp-btn"):
    if not btn:
        return ""
    href = btn.get("href", "#")
    style = ' sp-btn-ghost' if btn.get("style") == "ghost" else ""
    if href.startswith("#"):
        return f'<a class="{cls}{style}" href="{attr(href)}" data-go>{esc(btn.get("label"))}</a>'
    return f'<a class="{cls}{style}" href="{attr(href)}" target="_blank" rel="noopener">{esc(btn.get("label"))}</a>'


def buttons(sec):
    bs = sec.get("buttons") or ([sec["button"]] if sec.get("button") else [])
    if not bs:
        return ""
    return '<div class="sp-btns">' + "".join(link(b) for b in bs) + "</div>"


def media(m):
    """kind: video | image | none.  video.mode: embed_code | drive_id | youtube_id | url  (or "src": fixed URL for everyone)"""
    if not m or m.get("kind", "none") == "none":
        return ""
    if m["kind"] == "image":
        return f'<div class="sp-media"><img src="{attr(m["src"])}" alt="{attr(m.get("alt", ""))}"></div>'
    mode, tok = m.get("mode", "embed_code"), m.get("token", "embded")
    if m.get("src"):   # fixed video for every contact (e.g. a Drive preview URL), no Sendr variable
        mode = "fixed"
        inner = (f'<iframe src="{attr(m["src"])}" title="Video" allow="autoplay; encrypted-media; picture-in-picture" '
                 f'allowfullscreen></iframe>')
    elif mode == "embed_code":
        inner = "{{" + tok + "}}"
    else:
        src = {"drive_id": "https://drive.google.com/file/d/{{%s}}/preview",
               "youtube_id": "https://www.youtube-nocookie.com/embed/{{%s}}?rel=0&enablejsapi=1",
               "url": "{{%s}}"}[mode] % tok
        inner = (f'<iframe src="{src}" title="Video" allow="autoplay; encrypted-media; picture-in-picture" '
                 f'allowfullscreen></iframe>')
    ratio = m.get("ratio", "16/9")
    sticky = f' data-sticky="{attr(m["sticky"])}"' if m.get("sticky") else ""   # mini player that follows the scroll
    return f'<div class="sp-player"{sticky} style="aspect-ratio:{ratio}">{inner}</div>'


def sec_open(sec, cls, default_id=None):
    sid = sec.get("id") or default_id
    style = f' style="background:{attr(sec["bg"])}"' if sec.get("bg") else ""
    marks = (" data-fold-part" if sec.get("_fold_part") else "") + (" data-fold" if sec.get("_fold") else "")
    return f'<section class="{cls}"' + (f' id="{attr(sid)}"' if sid else "") + style + marks + ">"


def head(sec, tag="h2"):
    out = ""
    if sec.get("headline"):
        out += f"<{tag}>{esc(sec['headline'])}</{tag}>"
    if sec.get("text"):
        out += f'<p class="sp-lead">{esc(sec["text"])}</p>'
    return out


# ---------- sections ----------
def s_nav(s):
    logo = f'<img src="{attr(s["logo"])}" alt="{attr(s.get("logo_alt", ""))}">' if s.get("logo") else "<span></span>"
    return (sec_open(s, "sp-nav-band") + f'<div class="sp-wrap sp-nav">{logo}{link(s.get("button"))}</div></section>')


def s_hero(s):
    m = media(s.get("media"))
    eyebrow = ""
    if s.get("stars") or s.get("eyebrow"):
        stars = f'<b>{"&#9733;" * int(s.get("stars", 0))}</b>' if s.get("stars") else ""
        eyebrow = f'<div class="sp-eyebrow">{stars}{esc(s.get("eyebrow", ""))}</div>'
    note = f'<p class="sp-note">{esc(s["note"])}</p>' if s.get("note") else ""
    copy = f'<div class="sp-copy">{eyebrow}{head(s, "h1")}{buttons(s)}{note}</div>'
    side = s.get("media_side", "right")
    cls = "sp-hero" + ("" if m else " sp-hero-solo") + (" sp-media-left" if side == "left" else "") \
        + ("" if s.get("video_first_on_phone", True) else " sp-copy-first")
    body = (m + copy) if side == "left" else (copy + m)
    if side == "below":
        cls = "sp-hero sp-hero-solo"
        body = copy + f'<div class="sp-below">{m}</div>'
    return sec_open(s, "sp-hero-band") + f'<div class="sp-wrap {cls}">{body}</div></section>'


def s_logos(s):
    imgs = "".join(f'<img src="{attr(u)}" alt="">' for u in s.get("images", []))
    title = f'<p class="sp-logos-title">{esc(s["headline"])}</p>' if s.get("headline") else ""
    return sec_open(s, "sp-logos" + (" sp-dark" if s.get("dark", True) else "")) + \
        f'<div class="sp-wrap">{title}<div class="sp-logo-row">{imgs}</div></div></section>'


def s_features(s):
    items = "".join(f'<li><span class="sp-ico">{esc(i.get("icon", "&#10003;")) if i.get("icon") else "&#10003;"}</span>'
                    f'<span>{esc(i.get("text"))}</span></li>' for i in s.get("items", []))
    img = f'<img src="{attr(s["image"])}" alt="{attr(s.get("image_alt", ""))}">' if s.get("image") else ""
    card_title = f'<h3>{esc(s["card_title"])}</h3>' if s.get("card_title") else ""
    grid = "sp-card sp-split" if img else "sp-card"
    return sec_open(s, "sp-band sp-center") + f'<div class="sp-wrap">{head(s)}<div class="{grid}">' \
        f'<div>{card_title}<ul class="sp-list">{items}</ul></div>{img}</div></div></section>'


def s_cta(s):
    return sec_open(s, "sp-band sp-center") + f'<div class="sp-wrap"><div class="sp-card sp-cta">' \
        f'{head(s)}{buttons(s)}</div></div></section>'


def s_text(s):
    return sec_open(s, "sp-band sp-center") + f'<div class="sp-wrap sp-narrow">{head(s)}{buttons(s)}</div></section>'


def s_video(s):
    return sec_open(s, "sp-band sp-center") + f'<div class="sp-wrap">{head(s)}<div class="sp-video-solo">' \
        f'{media(s.get("media") or {"kind": "video"})}</div>{buttons(s)}</div></section>'


def grid_cols(s):
    """Optional fixed column count ("cols": 3) – e.g. six cards as 3 + 3 instead of 4 + 2. Phones stay one column."""
    n = int(s.get("cols") or 0)
    return f' data-cols style="--cols:{n}"' if n else ""


def s_steps(s):
    items = "".join(f'<div class="sp-step"><span class="sp-num">{n}</span><h3>{esc(i.get("title"))}</h3>'
                    f'<p>{esc(i.get("text"))}</p></div>' for n, i in enumerate(s.get("items", []), 1))
    return sec_open(s, "sp-band sp-center") + f'<div class="sp-wrap">{head(s)}<div class="sp-grid"{grid_cols(s)}>{items}</div></div></section>'


def s_testimonials(s):
    def one(i):
        pic = f'<img src="{attr(i["image"])}" alt="">' if i.get("image") else ""
        return (f'<figure class="sp-quote"><blockquote>{esc(i.get("quote"))}</blockquote><figcaption>{pic}<span>'
                f'<b>{esc(i.get("name"))}</b><br>{esc(i.get("role", ""))}</span></figcaption></figure>')
    return sec_open(s, "sp-band sp-center") + f'<div class="sp-wrap">{head(s)}<div class="sp-grid">' \
        + "".join(one(i) for i in s.get("items", [])) + "</div></div></section>"


def s_faq(s):
    items = "".join(f'<details class="sp-faq"><summary>{esc(i.get("q"))}</summary><p>{esc(i.get("a"))}</p></details>'
                    for i in s.get("items", []))
    return sec_open(s, "sp-band sp-center") + f'<div class="sp-wrap sp-narrow">{head(s)}{items}</div></section>'


def s_calendar(s):
    h, hm = int(s.get("height", 860)), int(s.get("height_phone", 1040))
    return sec_open(s, "sp-band sp-center sp-cal-band", "termin") + f'<div class="sp-wrap">{head(s)}<div class="sp-cal" ' \
        f'style="--h:{h}px;--hm:{hm}px"><iframe src="{attr(s["url"])}" title="Termin buchen" height="{h}"></iframe>' \
        f'</div></div></section>'


def s_footer(s):
    links = " &middot; ".join(link({"label": l["label"], "href": l["href"]}, "sp-flink") for l in s.get("links", []))
    return sec_open(s, "sp-footer") + f'<div class="sp-wrap"><p>{esc(s.get("text", ""))}</p>' \
        + (f"<p>{links}</p>" if links else "") + "</div></section>"


SECTIONS = {"nav": s_nav, "hero": s_hero, "logos": s_logos, "features": s_features, "cta": s_cta, "text": s_text,
            "video": s_video, "steps": s_steps, "testimonials": s_testimonials, "faq": s_faq,
            "calendar": s_calendar, "footer": s_footer}


# ---------- css / js ----------
def font_link(t):
    f, src = t["font"], t.get("font_source", "fontshare")
    if src == "fontshare":
        return f'<link rel="stylesheet" href="https://api.fontshare.com/v2/css?f[]={f.lower().replace(" ", "-")}@400,500,700&display=swap">'
    if src == "google":
        return f'<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family={f.replace(" ", "+")}:wght@400;500;700&display=swap">'
    return ""


def css(t):
    return f"""<style>
:root{{--p:{t['primary']};--pt:{t['primary_text']};--ink:{t['ink']};--tx:{t['text']};--bg:{t['bg']};--hero:{t['hero_bg']};--card:{t['card']};--dark:{t['dark']};--ico:{t['icon_bg']};--r:{t['radius']}px;--mw:{t['max_width']}px}}
html,body{{margin:0;padding:0;background:var(--bg)}}
.sp,.sp *{{box-sizing:border-box}}
.custom-embed-content .sp,.custom-embed-content .sp *{{font-family:"{t['font']}",-apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,Helvetica,Arial,sans-serif !important}}
.sp{{color:var(--ink);line-height:1.5;-webkit-font-smoothing:antialiased;overflow:hidden;background:var(--bg)}}
.sp h1,.sp h2,.sp h3,.sp p,.sp figure,.sp blockquote{{margin:0}}
.sp-wrap{{width:100%;max-width:var(--mw);margin:0 auto;padding:0 24px}}
.sp-narrow{{max-width:780px}}
.sp-btns{{display:flex;flex-wrap:wrap;gap:12px;margin-top:28px}}
.sp-center .sp-btns{{justify-content:center}}
.sp-btn{{display:inline-flex;align-items:center;justify-content:center;min-height:44px;padding:10px 22px;border-radius:8px;background:var(--p);color:var(--pt);font-weight:700;font-size:15px;text-decoration:none;cursor:pointer;transition:opacity .2s}}
.sp-btn:hover{{opacity:.8}}
.sp-btn-ghost{{background:transparent;color:var(--ink);box-shadow:inset 0 0 0 2px var(--ink)}}
.sp-nav-band,.sp-hero-band{{background:var(--hero)}}
.sp-nav{{display:flex;align-items:center;justify-content:space-between;gap:16px;padding-top:20px;padding-bottom:4px}}
.sp-nav img{{height:48px;width:auto;max-width:220px;object-fit:contain;display:block}}
.sp-hero{{display:grid;grid-template-columns:5fr 7fr;gap:48px;align-items:center;padding-top:48px;padding-bottom:64px}}
.sp-hero.sp-media-left{{grid-template-columns:7fr 5fr}}
.sp-hero-solo{{grid-template-columns:1fr;text-align:center;max-width:860px}}
.sp-hero-solo .sp-btns{{justify-content:center}}
.sp-below{{margin-top:36px}}
.sp-eyebrow{{display:flex;align-items:center;gap:8px;font-size:14px;color:var(--tx);margin-bottom:16px}}
.sp-hero-solo .sp-eyebrow{{justify-content:center}}
.sp-eyebrow b{{color:var(--p);letter-spacing:2px;font-size:17px;font-weight:400}}
.sp h1{{font-size:38px;line-height:1.18;font-weight:700;overflow-wrap:anywhere}}
.sp h2{{font-size:34px;line-height:1.2;font-weight:700}}
.sp h3{{font-size:21px;line-height:1.3;font-weight:700}}
.sp-hero .sp-lead{{margin-top:18px;font-size:17px;color:var(--tx);font-weight:500}}
.sp-center .sp-lead{{max-width:680px;margin:14px auto 0;font-size:17px;color:var(--tx);font-weight:500}}
.sp-player{{position:relative;width:100%;border-radius:var(--r);overflow:hidden;background:#10151f;color:#fff;display:flex;align-items:center;justify-content:center;font-size:14px;box-shadow:0 18px 50px rgba(20,4,36,.16)}}
.sp-player iframe{{position:absolute;inset:0;width:100% !important;height:100% !important;max-width:none;border:0;display:block}}
/* sticky mini player (media.sticky = top-left | top-right | bottom-left | bottom-right): JS pins it in the visitor's viewport */
.sp-player.sp-mini{{position:fixed !important;left:16px;right:auto;width:340px !important;z-index:60;border-radius:12px;box-shadow:0 0 0 4px #fff,0 18px 48px rgba(7,26,56,.35) !important;animation:spmini .25s ease-out}}
.sp-player.sp-mini-top-right,.sp-player.sp-mini-bottom-right{{left:auto;right:16px}}
@keyframes spmini{{from{{opacity:0;transform:scale(.9)}}to{{opacity:1;transform:none}}}}
.sp-mini-x{{display:none;position:absolute;top:6px;left:6px;width:30px;height:30px;border-radius:50%;border:0;padding:0;background:rgba(0,0,0,.7);color:#fff;font-size:20px;line-height:30px;text-align:center;cursor:pointer;z-index:3}}
.sp-mini .sp-mini-x{{display:block}}
@media (max-width:767px){{.sp-player.sp-mini{{width:52vw !important;left:12px}}.sp-player.sp-mini-top-right,.sp-player.sp-mini-bottom-right{{left:auto;right:12px}}}}
.sp-media img{{width:100%;height:auto;display:block;border-radius:var(--r)}}
.sp-video-solo{{max-width:900px;margin:36px auto 0}}
.sp-logos{{background:var(--card)}}
.sp-logos.sp-dark{{background:var(--dark)}}
.sp-logos .sp-wrap{{padding-top:30px;padding-bottom:30px}}
.sp-logos-title{{text-align:center;font-size:13px;letter-spacing:.08em;text-transform:uppercase;color:var(--tx);margin-bottom:18px !important}}
.sp-dark .sp-logos-title{{color:rgba(255,255,255,.6)}}
.sp-logo-row{{display:flex;flex-wrap:wrap;align-items:center;justify-content:space-between;gap:24px 40px}}
.sp-logo-row img{{height:32px;width:auto;max-width:150px;object-fit:contain;display:block}}
.sp-band{{background:var(--bg);padding:72px 0}}
.sp-center{{text-align:center}}
.sp-card{{background:var(--card);border-radius:var(--r);box-shadow:0 8px 30px rgba(0,0,0,.07);padding:40px;text-align:left;margin-top:40px}}
.sp-split{{display:grid;grid-template-columns:1fr 1fr;gap:40px;align-items:center}}
.sp-card h3{{margin-bottom:22px}}
.sp-card img{{width:100%;height:auto;display:block}}
.sp-cta{{text-align:center;max-width:860px;margin:0 auto}}
.sp-list{{list-style:none;margin:0;padding:0;display:grid;gap:20px}}
.sp-list li{{display:flex;gap:14px;align-items:flex-start;color:var(--tx);font-size:16px;font-weight:500}}
.sp-ico{{flex:none;width:42px;height:42px;border-radius:50%;background:var(--ico);color:var(--ink);display:flex;align-items:center;justify-content:center;font-size:19px}}
.sp-grid{{display:grid;grid-template-columns:repeat(auto-fit,minmax(240px,1fr));gap:24px;margin-top:40px;text-align:left}}
.sp-grid[data-cols]{{grid-template-columns:repeat(var(--cols),minmax(0,1fr))}}
@media (max-width:767px){{.sp-grid[data-cols]{{grid-template-columns:1fr}}}}
.sp-step,.sp-quote{{background:var(--card);border-radius:var(--r);box-shadow:0 8px 30px rgba(0,0,0,.06);padding:28px}}
.sp-step p,.sp-quote figcaption{{color:var(--tx);font-size:15px;margin-top:8px}}
.sp-num{{display:inline-flex;width:36px;height:36px;border-radius:50%;background:var(--p);color:var(--pt);font-weight:700;align-items:center;justify-content:center;margin-bottom:14px}}
.sp-quote blockquote{{font-size:17px;font-weight:500;line-height:1.55}}
.sp-quote figcaption{{display:flex;gap:12px;align-items:center;margin-top:18px}}
.sp-quote figcaption img{{width:44px;height:44px;border-radius:50%;object-fit:cover}}
.sp-faq{{background:var(--card);border-radius:12px;padding:18px 22px;margin-top:12px;text-align:left}}
.sp-faq:first-of-type{{margin-top:36px}}
.sp-faq summary{{cursor:pointer;font-weight:700;font-size:16px}}
.sp-faq p{{margin-top:10px;color:var(--tx)}}
.sp-cal-band{{padding-top:0}}
.sp-cal{{max-width:780px;margin:36px auto 0;border-radius:var(--r);overflow:hidden;background:var(--card)}}
.sp-cal iframe{{display:block;width:100% !important;height:var(--h) !important;border:0}}
.sp-footer{{background:var(--dark);color:rgba(255,255,255,.75);padding:32px 0;text-align:center;font-size:14px}}
.sp-footer p+p{{margin-top:8px}}
.sp-flink{{color:#fff;text-decoration:none}}
/* above the fold: nav + hero (+ logo strip) fill the first screen; JS sets the height from the real viewport */
.sp-hero-band[data-fold]{{display:flex;align-items:center;position:relative;isolation:isolate;background:radial-gradient(60% 70% at 78% 45%,color-mix(in srgb,var(--p) 22%,transparent),transparent 70%),var(--hero)}}
.sp-hero-band[data-fold]>.sp-wrap{{position:relative;z-index:1;max-width:calc(var(--mw) + 120px)}}
.sp-nav-band[data-fold-part]>.sp-wrap{{max-width:calc(var(--mw) + 120px)}}
.sp-hero-band[data-fold] .sp-hero{{grid-template-columns:11fr 13fr;gap:56px;padding-top:36px;padding-bottom:48px}}
.sp-hero-band[data-fold] .sp-hero.sp-media-left{{grid-template-columns:13fr 11fr}}
.sp-hero-band[data-fold] .sp-hero-solo{{grid-template-columns:1fr}}
.sp-hero-band[data-fold] h1{{font-size:clamp(34px,3.3vw,48px);line-height:1.1;letter-spacing:-.018em}}
.sp-hero-band[data-fold] .sp-lead{{font-size:18px;margin-top:20px;max-width:34em}}
.sp-hero h1 strong{{font-weight:700;background:linear-gradient(transparent 60%,color-mix(in srgb,var(--p) 60%,transparent) 60%,color-mix(in srgb,var(--p) 60%,transparent) 92%,transparent 92%);padding:0 .06em;-webkit-box-decoration-break:clone;box-decoration-break:clone}}
.sp-hero-band[data-fold] .sp-eyebrow{{display:inline-flex;background:var(--card);border-radius:999px;padding:7px 16px 7px 12px;box-shadow:0 2px 12px rgba(20,4,36,.07);margin-bottom:22px}}
.sp-hero-band[data-fold] .sp-btns{{margin-top:32px}}
.sp-hero-band[data-fold] .sp-btn{{min-height:54px;padding:14px 30px;font-size:16px;border-radius:10px;box-shadow:0 8px 22px color-mix(in srgb,var(--p) 40%,transparent)}}
.sp-hero-band[data-fold] .sp-btn-ghost{{box-shadow:inset 0 0 0 2px var(--ink)}}
.sp-note{{margin-top:12px !important;font-size:13px;color:var(--tx);font-weight:500}}
.sp-hero-band[data-fold] .sp-player{{box-shadow:0 0 0 8px rgba(255,255,255,.75),0 28px 70px rgba(20,4,36,.22)}}
@media (max-width:860px){{
  .sp-hero-band[data-fold] .sp-hero,.sp-hero-band[data-fold] .sp-hero.sp-media-left{{grid-template-columns:1fr;gap:24px;padding-top:20px;padding-bottom:40px}}
  .sp-hero-band[data-fold] h1{{font-size:27px;line-height:1.16}}
  .sp-hero-band[data-fold] .sp-lead{{font-size:16px;margin-top:14px}}
  .sp-hero-band[data-fold] .sp-eyebrow{{margin-bottom:14px;font-size:13px}}
  .sp-hero-band[data-fold] .sp-btns{{margin-top:22px}}
  .sp-hero-band[data-fold] .sp-btn{{width:100%}}
  .sp-hero-band[data-fold] .sp-player{{box-shadow:0 0 0 5px rgba(255,255,255,.75),0 16px 40px rgba(20,4,36,.18)}}
}}
@media (max-width:860px){{
  .sp-hero,.sp-hero.sp-media-left{{grid-template-columns:1fr;gap:28px;padding-top:32px;padding-bottom:44px}}
  .sp-hero .sp-player,.sp-hero .sp-media{{order:-1}}
  .sp-hero.sp-copy-first .sp-player,.sp-hero.sp-copy-first .sp-media{{order:0}}
  .sp h1{{font-size:28px}}
  .sp h2{{font-size:26px}}
  .sp-nav img{{height:40px}}
  .sp-logo-row{{justify-content:center}}
  .sp-logo-row img{{height:24px;max-width:110px}}
  .sp-band{{padding:52px 0}}
  .sp-cal-band{{padding-top:0}}
  .sp-card{{padding:26px 20px}}
  .sp-split{{grid-template-columns:1fr;gap:28px}}
  .sp-cal iframe{{height:var(--hm) !important}}
}}
</style>"""


JS = """<script>
/* Sendr sets the block iframe to 900px on phones, leaves an empty title area,
   caps the block at 1024px (.custom-html-wrapper) and pads it by 1rem
   (.custom-embed-container) - that gives white side stripes. This fits the
   iframe to the content and makes only THIS block full width, edge to edge. */
(function(){
  var root=document.querySelector('.sp'),frame=null;
  try{frame=window.frameElement}catch(e){}
  if(frame&&frame.ownerDocument){
    var d=frame.ownerDocument,s=d.createElement('style');
    frame.setAttribute('data-sp-page','');
    if(frame.parentElement)frame.parentElement.setAttribute('data-sp-wrap','');
    var box=frame.closest&&frame.closest('.custom-embed-container');
    if(box)box.setAttribute('data-sp-box','');
    d.head.appendChild(s);
    var fit=function(){
      var h=Math.ceil(root.getBoundingClientRect().height);
      if(h>0)s.textContent='iframe[data-sp-page]{height:'+h+'px !important;display:block;width:100% !important}'+
        '[data-sp-wrap]{max-width:none !important;width:100% !important;margin:0 !important}'+
        '[data-sp-box]{padding:0 !important;max-width:none !important;width:100% !important}'+
        '.custom-embed-container>div:empty{display:none}';
    };
    fit();
    addEventListener('load',fit);
    if(window.ResizeObserver)new ResizeObserver(function(){fold();fit()}).observe(root);
    if(d.defaultView)d.defaultView.addEventListener('resize',function(){fold();fit()});
  }
  /* Above the fold: nav + hero (+ logo strip) fill the visitor's first screen (desktop/laptop only).
     The height comes from the PARENT window, never from viewport units inside the iframe. */
  function fold(){
    var band=document.querySelector('.sp-hero-band[data-fold]');if(!band)return;
    var w=(frame&&frame.ownerDocument&&frame.ownerDocument.defaultView)||window;
    var W=w.innerWidth,H=w.innerHeight,top=0;
    if(frame){try{top=frame.getBoundingClientRect().top+w.scrollY}catch(e){}}
    if(W<861||H<560||top>240){band.style.minHeight='';return}
    var parts=0;document.querySelectorAll('[data-fold-part]').forEach(function(e){parts+=e.getBoundingClientRect().height});
    var t=Math.round(Math.min(H,1000)-top-parts);
    band.style.minHeight=(t>0?t:0)+'px';
  }
  fold();addEventListener('load',function(){fold()});
  if(!frame)addEventListener('resize',fold);
  /* Sticky mini player: the block is one tall iframe that never scrolls itself, so position:fixed alone
     would stick to the block, not to the screen. Read the scroll of the Sendr page (same origin) and move
     the player to the visitor's corner. The video iframe is never moved in the DOM, so it keeps playing. */
  var pl=document.querySelector('.sp-player[data-sticky]');
  if(pl){
    var PW=(frame&&frame.ownerDocument&&frame.ownerDocument.defaultView)||window,corner=pl.getAttribute('data-sticky');
    var ph=document.createElement('div');ph.className='sp-ph';
    var x=document.createElement('button');x.type='button';x.className='sp-mini-x';x.setAttribute('aria-label','Close');x.innerHTML='&times;';
    pl.appendChild(x);
    var on=false,off=false,playing=false,api=false,pt=null,vf=pl.querySelector('iframe');
    /* Only a PLAYING video follows the visitor. Players that speak player.js (Livid and others), Vimeo or
       YouTube (enablejsapi=1) report play/pause/ended by postMessage; we subscribe to those events. Players
       without an API (Google Drive): a click into the video (focus moves into its iframe) counts as play. */
    var play=function(v){
      if(v){clearTimeout(pt);if(!playing){playing=true;tick()}}
      else{clearTimeout(pt);pt=setTimeout(function(){playing=false;tick()},1200)}   /* short grace: seeking/buffering */
    };
    var subscribe=function(){
      if(!vf||!vf.contentWindow)return;var w=vf.contentWindow;
      ['play','pause','ended'].forEach(function(ev){
        try{w.postMessage(JSON.stringify({context:'player.js',version:'0.0.11',method:'addEventListener',value:ev,listener:'sp-'+ev}),'*')}catch(e){}
        try{w.postMessage(JSON.stringify({method:'addEventListener',value:ev==='ended'?'finish':ev}),'*')}catch(e){}
      });
      try{w.postMessage(JSON.stringify({event:'listening',id:'sp',channel:'widget'}),'*');
        w.postMessage(JSON.stringify({event:'command',func:'addEventListener',args:['onStateChange'],id:'sp',channel:'widget'}),'*')}catch(e){}
    };
    addEventListener('message',function(e){
      if(!vf||e.source!==vf.contentWindow)return;
      var d=e.data;if(typeof d==='string'){try{d=JSON.parse(d)}catch(err){return}}
      if(!d||typeof d!=='object')return;
      var ev=d.event,st=null;
      if(ev==='ready'){subscribe();return}
      if(ev==='play'||ev==='playing')st=1;
      else if(ev==='pause'||ev==='ended'||ev==='finish')st=0;
      else if(ev==='onStateChange')st=d.info===1?1:(d.info===2||d.info===0?0:null);
      else if(ev==='infoDelivery'&&d.info&&typeof d.info.playerState==='number')st=d.info.playerState===1?1:(d.info.playerState===2||d.info.playerState===0?0:null);
      if(st===null)return;
      api=true;play(st===1);
    });
    if(vf){vf.addEventListener('load',function(){subscribe();setTimeout(subscribe,1500)});subscribe()}
    setInterval(function(){if(!api&&!playing&&vf&&document.activeElement===vf)play(true)},400);
    var set=function(v){
      if(v===on)return;on=v;
      if(v){var r=pl.getBoundingClientRect(),cs=getComputedStyle(pl);ph.style.height=r.height+'px';ph.style.order=cs.order;
        pl.parentNode.insertBefore(ph,pl);pl.classList.add('sp-mini','sp-mini-'+corner)}
      else{pl.classList.remove('sp-mini','sp-mini-'+corner);pl.style.top='';if(ph.parentNode)ph.parentNode.removeChild(ph)}
    };
    /* Sendr lays a fixed bar over the top of the page (preview / page header): measure fixed or sticky
       elements at the top edge of the Sendr page and keep the mini player below them. */
    var inset=function(){
      var m=0;try{var pd=PW.document;[12,PW.innerWidth/2,PW.innerWidth-12].forEach(function(xx){
        var el=pd.elementFromPoint(xx,2);
        while(el&&el!==pd.body&&el!==pd.documentElement){var cs=PW.getComputedStyle(el);
          if(cs.position==='fixed'||cs.position==='sticky'){var rb=el.getBoundingClientRect().bottom;if(rb>m&&rb<PW.innerHeight*0.3)m=rb;break}
          el=el.parentElement}})}catch(e){}
      return frame?m:0;
    };
    var tick=function(){
      var ft=0;if(frame){try{ft=frame.getBoundingClientRect().top}catch(e){}}
      var b=(on?ph:pl).getBoundingClientRect().bottom+ft,vh=PW.innerHeight,top0=inset();
      if(b>=vh*0.4)off=false;
      if(!on&&!off&&playing&&b<top0)set(true);else if(on&&(b>=top0+40||!playing))set(false);
      if(on){
        var mh=pl.getBoundingClientRect().height,g=innerWidth<768?12:16;
        var t=corner.indexOf('bottom')===0?(-ft+vh-mh-g):(-ft+top0+g);
        t=Math.max(g,Math.min(t,document.documentElement.scrollHeight-mh-g));
        pl.style.top=t+'px';
      }
    };
    x.addEventListener('click',function(e){e.preventDefault();e.stopPropagation();off=true;set(false)});
    PW.addEventListener('scroll',function(){requestAnimationFrame(tick)},{passive:true});
    PW.addEventListener('resize',tick);addEventListener('load',tick);tick();
  }
  document.querySelectorAll('[data-go]').forEach(function(a){
    a.addEventListener('click',function(e){
      var t=document.querySelector(a.getAttribute('href'));
      if(!t)return;
      e.preventDefault();
      t.scrollIntoView({behavior:'smooth',block:'start'});
    });
  });
})();
</script>"""


# ---------- build ----------

def build(cfg):
    t = dict(DEFAULT_THEME, **cfg.get("theme", {}))
    parts = []
    secs = cfg["sections"]
    for i, s in enumerate(secs):
        if s.get("type") == "hero" and s.get("fold", True):
            s["_fold"] = True
            if i > 0 and secs[i - 1].get("type") == "nav":
                secs[i - 1]["_fold_part"] = True
            if i + 1 < len(secs) and secs[i + 1].get("type") == "logos" and s.get("fold_logos", True):
                secs[i + 1]["_fold_part"] = True
    for s in secs:
        if s.get("type") not in SECTIONS:
            sys.exit(f"Unknown section type: {s.get('type')} (allowed: {', '.join(SECTIONS)})")
        parts.append(SECTIONS[s["type"]](s))
    out = (f"<!-- Sendr Custom Embed: {cfg.get('name', 'page')} | built with videoselling-videopage | "
           f"variables: {', '.join('{{%s}}' % k for k in sorted(set(TOKEN.findall(''.join(parts)))))} -->\n"
           + font_link(t) + "\n" + css(t) + '\n<div class="sp">\n' + "\n".join(parts) + "\n</div>\n" + JS + "\n")
    # encoding guard: every non-ASCII character becomes a numeric entity, so no clipboard/editor can break it
    return out.encode("ascii", "xmlcharrefreplace").decode("ascii")


def harness(code, sample):
    vals = dict(DEFAULT_SAMPLE, **sample)
    blob = json.dumps({"code": code, "vals": vals}).replace("</", "<\\/")
    return open(os.path.join(HERE, "harness.html"), encoding="utf-8").read().replace("__DATA__", blob)


def checks(code, cfg):
    problems = []
    # Sendr drops a bigger block SILENTLY ("Page template updated" shows, the old code stays): 58 440 bytes saved,
    # 81 296 bytes were dropped (09.11.2026). Keep images small or hosted.
    if len(code) > 60000:
        problems.append(f"block is {len(code)} bytes - Sendr silently drops blocks above ~60 KB (58 KB tested ok, 81 KB lost)")
    if any(ord(c) > 127 for c in code):
        problems.append("non-ASCII characters left in the output")
    if re.search(r'class="[^"]*(embed|widget)', code, re.I):
        problems.append('a class name contains "embed"/"widget" (Sendr CSS catches those)')
    if "100vh" in code:
        problems.append("100vh inside the iframe makes the height grow forever")
    tokens = sorted(set(TOKEN.findall(code)))
    missing = [k for k in tokens if k not in dict(DEFAULT_SAMPLE, **cfg.get("sample", {}))]
    texts = html.unescape(re.sub(r"<[^>]+>", " ", code)).lower()
    neg = [w for w in NEGATIVE if w in texts]
    return problems, tokens, missing, neg


def copy_clipboard(code):
    env = dict(os.environ, LANG="en_US.UTF-8", LC_ALL="en_US.UTF-8")
    subprocess.run(["pbcopy"], input=code.encode("utf-8"), env=env, check=True)
    back = subprocess.run(["pbpaste"], capture_output=True, env=env, check=True).stdout.decode("utf-8")
    return back == code


def copy_page(code, name):
    """kopieren.html: the code in a box with one 'Code kopieren' button - open it any time, no clipboard surprises."""
    box = html.escape(code, quote=False)
    return ('<!doctype html><html lang="de"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">'
            f'<title>Sendr-Code {html.escape(name)}</title><style>'
            'body{margin:0;font:15px/1.5 -apple-system,BlinkMacSystemFont,"Segoe UI",sans-serif;background:#f4f5f7;color:#140424}'
            '.w{max-width:960px;margin:0 auto;padding:28px 20px}h1{font-size:20px;margin:0 0 4px}p{margin:0 0 16px;color:#5c6277}'
            'button{font:inherit;font-weight:700;font-size:16px;padding:12px 26px;border:0;border-radius:10px;background:#140424;color:#fff;cursor:pointer}'
            'button.ok{background:#1a9e5a}textarea{width:100%;height:60vh;margin-top:16px;box-sizing:border-box;padding:14px;border:1px solid #d9dce3;'
            'border-radius:10px;font:12px/1.45 ui-monospace,Menlo,monospace;background:#fff;color:#333}</style></head><body><div class="w">'
            f'<h1>Sendr-Code: {html.escape(name)}</h1><p>In der Sendr-Vorlage: Add section &rarr; Custom Embed &rarr; einf&uuml;gen.</p>'
            '<button id="b">Code kopieren</button>'
            f'<textarea id="t" readonly spellcheck="false">{box}</textarea></div><script>'
            'var b=document.getElementById("b"),t=document.getElementById("t");'
            'function done(){b.textContent="Kopiert \\u2713";b.className="ok";setTimeout(function(){b.textContent="Code kopieren";b.className=""},2500)}'
            'b.onclick=function(){var v=t.value;if(navigator.clipboard&&navigator.clipboard.writeText){navigator.clipboard.writeText(v).then(done,fb)}else fb();'
            'function fb(){t.focus();t.select();try{document.execCommand("copy");done()}catch(e){b.textContent="Bitte mit Cmd+C kopieren"}}};'
            '</script></body></html>')


def shots(test_path, outdir):
    if not CHROME:
        return ["Chrome not found (set CHROME_PATH), no screenshots"]
    res = []
    # headless Chrome will not lay out narrower than ~500 px, so the phone view runs inside a 390 px iframe
    phone = os.path.join(outdir, ".phone-frame.html")
    open(phone, "w").write('<!doctype html><body style="margin:0;background:#fff"><iframe src="test.html" '
                           'style="width:390px;height:7600px;border:0;display:block"></iframe></body>')
    for name, w, h, url in (("desktop", 1280, 5200, test_path), ("phone", 500, 7600, phone),
                            ("fold-1440x900", 1440, 900, test_path), ("fold-1280x720", 1280, 720, test_path)):
        out = os.path.join(outdir, f"shot-{name}.png")
        cmd = [CHROME, "--headless=new", "--disable-gpu", "--hide-scrollbars", f"--window-size={w},{h}",
               "--virtual-time-budget=9000", f"--screenshot={out}", "file://" + url]
        subprocess.run(cmd, capture_output=True, timeout=90)
        if os.path.exists(out) and name == "phone":
            try:
                from PIL import Image
                Image.open(out).crop((0, 0, 390, h)).save(out)
                Image.open(out).crop((0, 0, 390, 844)).save(os.path.join(outdir, "shot-fold-phone.png"))
            except ImportError:
                res.append("Pillow missing: phone shot keeps a white strip on the right")
        res.append(out if os.path.exists(out) else f"screenshot {name} failed")
    return res


def main():
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    path = os.path.abspath(sys.argv[1])
    cfg = json.load(open(path, encoding="utf-8"))
    outdir = os.path.dirname(path)
    code = build(cfg)
    open(os.path.join(outdir, "sendr-embed.html"), "w", encoding="ascii").write(code)
    open(os.path.join(outdir, "kopieren.html"), "w", encoding="ascii").write(copy_page(code, cfg.get("name", "page")))
    test_path = os.path.join(outdir, "test.html")
    open(test_path, "w", encoding="utf-8").write(harness(code, cfg.get("sample", {})))
    problems, tokens, missing, neg = checks(code, cfg)
    print(f"sendr-embed.html  {len(code)} bytes, ASCII only: {not any(ord(c) > 127 for c in code)}")
    print("variables:", ", ".join("{{%s}}" % k for k in tokens) or "none")
    if missing:
        print("WARN no sample value (test page shows the token):", ", ".join(missing))
    if neg:
        print("WARN wording may imply a negative assumption about the reader:", ", ".join(neg))
    for p in problems:
        print("ERROR", p)
    if "--copy" in sys.argv:
        print("clipboard:", "ok (verified, UTF-8)" if copy_clipboard(code) else "MISMATCH - copy the file by hand")
    if "--shots" in sys.argv:
        for r in shots(test_path, outdir):
            print("shot:", r)
    print("test page:", test_path)
    print("copy page:", os.path.join(outdir, "kopieren.html"))
    sys.exit(1 if problems else 0)


if __name__ == "__main__":
    main()
