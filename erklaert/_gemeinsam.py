"""Gemeinsamer Rahmen der Erklärseiten „einfach erklärt“ in lab/doku/ (Wunsch Reinhard 8.12.2026).

Jede Dokumentation auf lab/doku/ beginnt mit einer Erklärseite in einfacher Sprache und mit vielen Schaubildern, nach dem
Vorbild „So funktioniert KREMLAS“ (kremlas/werkzeuge/erklaert_bauen.py). Die Seiten liegen in erklaert/<doku-id>/:
  bauen.py    erzeugt index.html (DE und EN in einer Datei, Umschalter, ?lang=de|en)
  meta.json   Titel, Ziel und Titelbild des Kapitels, das doku_sammlung.py vorn in die Dokumentation setzt
bauen.py (Hauptskript) kopiert erklaert/<id>/ nach site/lab/doku/erklaert/<id>/.
Eingebettet (iframe in lab/doku) blendet die Seite Sprachumschalter, Abschnittsleiste und .nur-allein aus, gibt ihre Höhe an den
Rahmen und folgt Hell/Dunkel der Dokumentation.

Prof. Dr. Reinhard König in Zusammenarbeit mit Claude von Anthropic · 8.12.2026"""
import html as _html
import json
import os

STAND_DE, STAND_EN = "8.12.2026", "8 December 2026"
AUTOR_DE = "Prof. Dr. Reinhard König in Zusammenarbeit mit Claude von Anthropic"
AUTOR_EN = "Prof. Dr. Reinhard König in collaboration with Claude by Anthropic"


def L(de, en, tag="span", cls=""):
    """Text in beiden Sprachen; sichtbar ist nur die Sprache von <html lang>."""
    c = f' class="{cls}"' if cls else ""
    return f'<{tag}{c} lang="de">{de}</{tag}><{tag}{c} lang="en">{en}</{tag}>'


def P(de, en, cls=""):
    """Absatz in beiden Sprachen."""
    return L(de, en, "p", cls)


def T(de, en, x, y, cls="tx", anchor="middle", extra=""):
    """SVG-Text in beiden Sprachen."""
    return (f'<text class="{cls}" x="{x}" y="{y}" text-anchor="{anchor}" {extra} lang="de">{de}</text>'
            f'<text class="{cls}" x="{x}" y="{y}" text-anchor="{anchor}" {extra} lang="en">{en}</text>')


def svg(inhalt, vb="0 0 160 130", label="", breite=None):
    """Inline-SVG. breite: Diagramm in natürlicher Größe (Schrift wie im Text), auf schmalen Bildschirmen seitlich scrollbar."""
    breite = round(breite * 1.3) if breite else None
    w = f' width="{breite}" style="width:{breite}px;max-width:none"' if breite else ""
    return f'<svg viewBox="{vb}" role="img" aria-label="{_html.escape(label, quote=True)}"{w}>{inhalt}</svg>'


def tafel(inhalt_svg, titel_de, titel_en, text_de, text_en, cls=""):
    """Schaubild im Rahmen mit Bildunterschrift (fetter Titel + Satz)."""
    c = f' {cls}' if cls else ""
    return (f'<figure class="tafel{c}">{inhalt_svg}<figcaption>'
            f'{L(f"<b>{titel_de}</b>{text_de}", f"<b>{titel_en}</b>{text_en}")}</figcaption></figure>')


def bild(src, alt_de, alt_en, titel_de="", titel_en="", text_de="", text_en=""):
    """Foto oder Abbildung aus der Dokumentation (absolute Adresse, z. B. /lab/doku/img/bergdoerfer/…), mit Bildunterschrift."""
    cap = ""
    if titel_de or text_de:
        cap = f'<figcaption>{L(f"<b>{titel_de}</b>{text_de}" if titel_de else text_de, f"<b>{titel_en}</b>{text_en}" if titel_en else text_en)}</figcaption>'
    return (f'<figure class="tafel foto"><img src="{src}" alt="{_html.escape(alt_de, quote=True)}" loading="lazy" lang="de">'
            f'<img src="{src}" alt="{_html.escape(alt_en, quote=True)}" loading="lazy" lang="en">{cap}</figure>')


def karte(de_t, en_t, de_p, en_p, ico="", chips=""):
    """Karte im Raster (.grid): kleines Symbol, Titel, Satz."""
    i = f'<span class="ico">{ico}</span>' if ico else ""
    return f'<div class="card">{i}<h3>{L(de_t, en_t)}</h3>{P(de_p, en_p)}{chips}</div>'


def lehre(de_t, en_t, de_p, en_p):
    """Merksatz mit blauem Strich links."""
    return f'<div class="lehre"><b>{L(de_t, en_t)}</b>{P(de_p, en_p)}</div>'


def zahl(wert, de, en):
    """Große Kennzahl mit Beschriftung (in .zahlen)."""
    return f'<div class="zahl"><span class="zw">{wert}</span>{L(de, en, "span", "zl")}</div>'


def abschnitt(aid, h_de, h_en, inhalt, cls=""):
    """Band mit Überschrift; aid ist der Anker für die Abschnittsleiste."""
    c = f" {cls}" if cls else ""
    return f'<section class="band" id="{aid}"><div class="wrap{c}">\n  <h2>{L(h_de, h_en)}</h2>\n  {inhalt}\n</div></section>\n'


SPITZE = ('<svg width="0" height="0" style="position:absolute" aria-hidden="true"><defs>'
          '<marker id="spitze" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="5" markerHeight="5" orient="auto-start-reverse">'
          '<path d="M0 0 L10 5 L0 10 z" class="spf"/></marker>'
          '<marker id="spitzer" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="5" markerHeight="5" orient="auto-start-reverse">'
          '<path d="M0 0 L10 5 L0 10 z" class="spr"/></marker>'
          '<marker id="spitzeg" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="5" markerHeight="5" orient="auto-start-reverse">'
          '<path d="M0 0 L10 5 L0 10 z" class="spg"/></marker></defs></svg>')

CSS = r"""
:root{color-scheme:light dark;--bg:light-dark(#ffffff,#000000);--ink:light-dark(#141416,#f2f2f3);--ink2:light-dark(#4a4a52,#b9b9c0);--muted:light-dark(#767680,#8a8a92);--line:light-dark(#dedee2,#2a2a2e);--soft:light-dark(#f4f4f7,#0f0f12);--blue:light-dark(#4649e1,#9ea0f3);--blueSoft:light-dark(#ececfd,#16173a);--blue2:light-dark(#d9dbfb,#23255a);--red:light-dark(#c8410b,#ff8a5c);--redSoft:light-dark(#fdeee6,#2e150b);--green:light-dark(#1f8a4c,#6fd39a);--greenSoft:light-dark(#e6f5ec,#0d2a19);--grey:light-dark(#9a9aa3,#6c6c74);--room:light-dark(#f1f1f5,#17171c)}
:root[data-theme=light]{color-scheme:light}
:root[data-theme=dark]{color-scheme:dark}
html[lang=de] [lang=en]:not(html){display:none!important}
html[lang=en] [lang=de]:not(html){display:none!important}
*{box-sizing:border-box;min-width:0}
html{scroll-padding-top:60px}
body{margin:0;background:var(--bg);color:var(--ink);font:16px/1.55 "Geist",system-ui,sans-serif;overflow-x:clip}
a{color:var(--blue)}
.band{padding-block:clamp(28px,4vw,56px);padding-inline:max(5vw,16px);border-bottom:1px solid var(--line)}
.wrap{max-width:1180px;margin:0 auto}
h1{font-weight:300;font-size:clamp(30px,4.4vw,50px);line-height:1.06;letter-spacing:-.02em;margin:0 0 14px;text-wrap:balance;max-width:22ch}
h2{font-weight:300;font-size:clamp(26px,3.2vw,38px);line-height:1.1;letter-spacing:-.02em;margin:0 0 12px;text-wrap:balance}
h3{font-weight:600;font-size:17px;margin:0 0 6px}
p{margin:0 0 12px;max-width:70ch}
.lead{font-size:18px;color:var(--ink2);max-width:64ch}
.meta{color:var(--muted);font-size:14px}
.klein{font-size:14px;color:var(--muted)}
.kopfzeile{display:flex;justify-content:space-between;align-items:center;gap:12px;margin-bottom:18px}
.sprache{display:flex;border:1px solid var(--line);border-radius:999px;overflow:hidden;font-size:13px}
.sprache button{all:unset;cursor:pointer;padding:4px 12px;color:var(--muted)}
.sprache button[aria-pressed=true]{color:var(--ink);font-weight:600;background:var(--soft)}
.sprache button:focus-visible{outline:2px solid var(--blue);outline-offset:-2px}
.knoepfe{display:flex;flex-wrap:wrap;gap:10px;margin-top:20px}
.knopf{display:inline-block;border:1.5px solid var(--blue);color:var(--blue);background:transparent;border-radius:8px;padding:9px 16px;text-decoration:none;font-weight:600;font-size:15px}
.knopf:hover{background:var(--blueSoft)}
nav.scroll{position:sticky;top:0;z-index:5;background:var(--bg);border-bottom:1px solid var(--line);display:flex;gap:2px;overflow-x:auto;padding:0 max(5vw,16px)}
nav.scroll a{flex:none;padding:13px 11px;color:var(--ink2);text-decoration:none;font-size:15px}
nav.scroll a:hover{color:var(--ink)}
.zwei{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1.1fr);gap:clamp(24px,4vw,56px);align-items:center}
.tafel{border:1px solid var(--line);border-radius:12px;padding:12px;margin:0;background:var(--bg)}
.tafel svg{display:block;width:100%;height:auto}
.tafel img{display:block;width:100%;height:auto;border-radius:6px}
.tafel figcaption{font-size:14.5px;margin-top:8px;color:var(--ink2);line-height:1.4}
.tafel figcaption b{color:var(--ink);display:block;font-size:15.5px}
.weg{display:grid;grid-template-columns:minmax(0,1fr) auto minmax(0,1fr);gap:clamp(10px,2vw,24px);align-items:center;margin-top:18px}
.weg3{display:grid;grid-template-columns:minmax(0,1fr) auto minmax(0,1fr) auto minmax(0,1fr);gap:clamp(8px,1.6vw,20px);align-items:center;margin-top:18px}
.pfeil{font-size:30px;font-weight:300;color:var(--blue);text-align:center;line-height:1}
.film{display:grid;grid-template-columns:repeat(5,minmax(0,1fr));gap:10px;margin-top:18px}
.film4{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:10px;margin-top:18px}
.film .tafel,.film4 .tafel{padding:8px}
.n{font-family:"Geist Mono",ui-monospace,monospace;font-size:13px;color:var(--blue)}
.paar2{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:14px;margin-top:16px}
.paar3{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:14px;margin-top:16px}
.grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,250px),1fr));gap:14px;margin-top:16px}
.card{border:1px solid var(--line);border-radius:10px;padding:16px}
.card p{font-size:15px;color:var(--ink2);margin:6px 0 0}
.card .ico{display:block;width:44px;height:44px;margin-bottom:8px}
.card .ico svg{width:100%;height:100%}
.chips{display:flex;flex-wrap:wrap;gap:6px;margin-top:10px}
.chip{font-size:13.5px;padding:3px 10px;border-radius:999px;border:1px solid var(--line);color:var(--ink2)}
.chip b{font-weight:600;color:var(--ink)}
.chip.neg{border-color:var(--red)}
.chip.pos{border-color:var(--green)}
.zahlen{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,170px),1fr));gap:14px;margin-top:16px}
.zahl{border:1px solid var(--line);border-radius:10px;padding:14px 16px}
.zahl .zw{display:block;font-size:clamp(28px,3.4vw,40px);font-weight:300;letter-spacing:-.02em;color:var(--blue);font-variant-numeric:tabular-nums;line-height:1.1}
.zahl .zl{display:block;font-size:14.5px;color:var(--ink2);margin-top:4px}
.rows{display:grid;gap:10px;margin-top:6px}
.row{display:grid;grid-template-columns:minmax(0,15em) minmax(0,1fr) 4.5em;gap:12px;align-items:center;font-size:15px}
.bar{height:14px;background:var(--soft);border-radius:8px;overflow:hidden}
.bar span{display:block;height:100%;background:var(--blue);border-radius:8px}
.row .w{font-size:14px;color:var(--muted);text-align:right;font-variant-numeric:tabular-nums}
.row.neu .lab{font-weight:600}
.lehre{border-left:3px solid var(--blue);padding:2px 0 2px 14px;margin:14px 0}
.lehre p{color:var(--ink2);margin:4px 0 0}
.lehre b{color:var(--ink)}
ul.plain,ol.plain{padding-left:18px;margin:6px 0}
ul.plain li,ol.plain li{margin:6px 0;color:var(--ink2);max-width:80ch}
ul.plain li b,ol.plain li b{color:var(--ink)}
.quellen li{font-size:15px}
footer{padding:28px max(5vw,16px);color:var(--muted);font-size:14px}
footer p{max-width:90ch}
/* SVG: Linien und Umrisse, gleichwertige Flächen nur hell getönt */
svg text{font-family:"Geist",system-ui,sans-serif}
.tx{font-size:11px;fill:var(--ink)}
.kl{font-size:11px;fill:var(--ink2)}
.k9{font-size:9.5px;fill:var(--ink2)}
.kt{font-size:13px;font-weight:600;fill:var(--ink)}
.nm{font-size:8.5px;fill:var(--ink)}
.bu{font-size:10px;font-weight:600;fill:var(--ink)}
.wz{font-size:11.5px;fill:var(--ink);font-variant-numeric:tabular-nums}
.ax{font-size:10.5px;fill:var(--muted)}
.feld{fill:none;stroke:var(--grey);stroke-width:1.4;stroke-dasharray:4 3}
.r{fill:var(--blueSoft);stroke:var(--blue);stroke-width:1.3;fill-opacity:.8}
.rr{fill:var(--redSoft);stroke:var(--red);stroke-width:1.3}
.rg{fill:var(--greenSoft);stroke:var(--green);stroke-width:1.3}
.gh{fill:none;stroke:var(--grey);stroke-width:.9;stroke-dasharray:2 2}
.ov{fill:var(--red);fill-opacity:.45;stroke:var(--red);stroke-width:1}
.pr{fill:var(--room)}
.wi{stroke:var(--ink);stroke-width:1.6;fill:none}
.wa{stroke:var(--ink);stroke-width:3.2;fill:none}
.tu{stroke:var(--blue);stroke-width:3;stroke-linecap:round}
.ln{stroke:var(--ink2);stroke-width:1.2;fill:none}
.lb{stroke:var(--blue);stroke-width:1.6;fill:none}
.lr{stroke:var(--red);stroke-width:1.6;fill:none}
.lg{stroke:var(--grey);stroke-width:1;fill:none}
.ld{stroke:var(--grey);stroke-width:1;stroke-dasharray:3 3;fill:none}
.ar{stroke:var(--blue);stroke-width:1.6;fill:none}
.arr{stroke:var(--red);stroke-width:1.6;fill:none}
.arg{stroke:var(--grey);stroke-width:1.4;fill:none}
.spf{fill:var(--blue)}
.spr{fill:var(--red)}
.spg{fill:var(--grey)}
.ka{stroke:var(--blue);stroke-width:1.6}
.kn{fill:var(--bg);stroke:var(--blue);stroke-width:1.6}
.knf{fill:var(--blue)}
.knr{fill:var(--red)}
.kng{fill:var(--grey)}
.kast{fill:none;stroke:var(--line);stroke-width:1.2}
.kastb{fill:none;stroke:var(--blue);stroke-width:1.4}
.soft{fill:var(--soft)}
.bsoft{fill:var(--blueSoft)}
.b2{fill:var(--blue2)}
.fb{fill:var(--blue)}
.fr{fill:var(--red)}
.fg{fill:var(--grey)}
.fi{fill:var(--ink)}
.null{stroke:var(--ink2);stroke-width:1.2}
.trenn{stroke:var(--line)}
.diag{overflow-x:auto;max-width:100%}
/* eingebettet in die Dokumentation */
.eingebettet .sprache,.eingebettet nav.scroll,.eingebettet .ef-zurueck,.eingebettet .nur-allein{display:none!important}
.eingebettet body{overflow:hidden}
@media(max-width:900px){.zwei{grid-template-columns:minmax(0,1fr)}.film{grid-template-columns:repeat(3,minmax(0,1fr))}.paar3{grid-template-columns:repeat(2,minmax(0,1fr))}.weg3{grid-template-columns:minmax(0,1fr)}.weg3 .pfeil{transform:rotate(90deg)}}
@media(max-width:620px){.film,.film4{grid-template-columns:repeat(2,minmax(0,1fr))}.weg{grid-template-columns:minmax(0,1fr)}.weg .pfeil{transform:rotate(90deg)}.paar2,.paar3{grid-template-columns:minmax(0,1fr)}.row{grid-template-columns:minmax(0,1fr) 4.5em}.row .lab{grid-column:1/-1}}
"""

KOPF_SKRIPT = """<script>(function(){var d=document.documentElement,q=new URLSearchParams(location.search),e=window.self!==window.top,l="de";
try{if(localStorage.getItem("entwurfsforschung-sprache")==="en")l="en"}catch(x){}
if(q.get("lang")==="en"||q.get("lang")==="de")l=q.get("lang");d.lang=l;
if(e)d.classList.add("eingebettet");
var t=null;try{t=e?window.parent.document.documentElement.dataset.theme:localStorage.getItem("entwurfsforschung-theme")}catch(x){}
if(t==="light"||t==="dark")d.dataset.theme=t})();</script>"""

FUSS_SKRIPT = """<script>
(function(){
  var d=document.documentElement,titel=%s;
  function setze(l){d.lang=l;document.title=titel[l];document.querySelectorAll(".sprache button").forEach(function(b){b.setAttribute("aria-pressed",b.dataset.l===l?"true":"false")})}
  document.querySelectorAll(".sprache button").forEach(function(b){b.addEventListener("click",function(){try{localStorage.setItem("entwurfsforschung-sprache",b.dataset.l)}catch(e){}setze(b.dataset.l)})});
  setze(d.lang==="en"?"en":"de");
  if(window.self===window.top)return;
  /* eingebettet: Links im ganzen Fenster öffnen, Höhe an den Rahmen geben, Hell/Dunkel der Dokumentation folgen */
  document.querySelectorAll("a[href]").forEach(function(a){if(a.getAttribute("href").charAt(0)!=="#")a.target="_top"});
  var fe=null;try{fe=window.frameElement}catch(e){}
  if(fe){var hoehe=function(){fe.style.height=Math.ceil(document.body.getBoundingClientRect().height)+"px"};
    if(window.ResizeObserver)new ResizeObserver(hoehe).observe(document.body);addEventListener("load",hoehe);hoehe();}
  try{var pd=window.parent.document.documentElement;new MutationObserver(function(){var t=pd.dataset.theme;if(t==="light"||t==="dark")d.dataset.theme=t;else delete d.dataset.theme}).observe(pd,{attributes:true,attributeFilter:["data-theme"]})}catch(e){}
})();
</script>"""


def quellen_html(quellen):
    """quellen: [(Text mit HTML, URL oder None)] → <li>-Liste."""
    return "".join(f'<li>{t}{f" <a href=\"{u}\">{u.replace("https://", "")}</a>" if u else ""}</li>' for t, u in quellen)


def seite(*, doku_id, titel, kicker, lead, beschreibung, knoepfe, nav, inhalt, quellen, css_extra="", stand=(STAND_DE, STAND_EN)):
    """Ganze Seite.
    titel, kicker, lead, beschreibung: (de, en)
    knoepfe: [(href, de, en)] – App ausprobieren usw.; der Knopf „Ganze Dokumentation“ (nur allein sichtbar) kommt automatisch dazu
    nav: [(anker, de, en)] für die Abschnittsleiste
    inhalt: HTML der Abschnitte (abschnitt(...) aneinandergereiht)
    quellen: [(Text, URL|None)]"""
    kn = "".join(f'<a class="knopf" href="{h}">{L(de, en)}</a>' for h, de, en in knoepfe)
    kn += f'<a class="knopf nur-allein" href="/lab/doku/#{doku_id}">{L("Ganze Dokumentation", "Full documentation")}</a>'
    nv = "".join(f'<a href="#{a}">{L(de, en)}</a>' for a, de, en in nav)
    q = (abschnitt("quellen", "Quellen", "Sources", f'<ul class="plain quellen">{quellen_html(quellen)}</ul>'
                   + P("Alle Messwerte, Einzelheiten und Skripte stehen in der ganzen Dokumentation und im Quellcode.",
                       "All measurements, details and scripts are in the full documentation and the source code.", "klein"))
         if quellen else "")
    titel_js = json.dumps({"de": f"{titel[0]} · Entwurfsforschung", "en": f"{titel[1]} · Entwurfsforschung"}, ensure_ascii=False)
    return f"""<!DOCTYPE html>
<html lang="de">
<head>
{KOPF_SKRIPT}
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{titel[0]} · Entwurfsforschung</title>
<meta name="description" content="{_html.escape(beschreibung[0], quote=True)}">
<meta name="author" content="{AUTOR_DE}">
<link rel="license" href="https://creativecommons.org/licenses/by/4.0/">
<link rel="stylesheet" href="/schrift/geist.css">
<style>{CSS}{css_extra}</style>
</head>
<body>
{SPITZE}
<header class="band">
  <div class="wrap">
    <div class="kopfzeile">
      <span class="meta">{L(kicker[0], kicker[1])}</span>
      <div class="sprache" role="group" aria-label="Sprache / language"><button type="button" data-l="de">DE</button><button type="button" data-l="en">EN</button></div>
    </div>
    <h1>{L(titel[0], titel[1])}</h1>
    {P(lead[0], lead[1], "lead")}
    {P(f"{AUTOR_DE} · Bauhaus-Universität Weimar · Stand {stand[0]}", f"{AUTOR_EN} · Bauhaus-Universität Weimar · as of {stand[1]}", "meta")}
    <div class="knoepfe">{kn}</div>
  </div>
</header>
<nav class="scroll" aria-label="Abschnitte / sections">{nv}</nav>

{inhalt}
{q}
<footer><div class="wrap">
  {P(f"{AUTOR_DE} · Bauhaus-Universität Weimar, Professur für Informatik in der Architektur und Urbanistik · Stand {stand[0]} · Text und Schaubilder CC BY 4.0",
     f"{AUTOR_EN} · Bauhaus-Universität Weimar, Chair for Informatics in Architecture and Urbanism · as of {stand[1]} · text and diagrams CC BY 4.0")}
</div></footer>
{FUSS_SKRIPT % titel_js}
</body>
</html>
"""


def schreibe(ordner, html, meta):
    """index.html und meta.json in den Ordner der Erklärseite schreiben.
    meta: {"titel": {de, en}, "kurz": {de, en}, "ziel": {de, en}, "cover": "img/<doku-id>/…" (Bild aus der Dokumentation, optional)}"""
    for k in ("titel", "kurz", "ziel"):
        assert set(meta[k]) == {"de", "en"}, f"meta.{k} braucht de und en"
    open(os.path.join(ordner, "index.html"), "w", encoding="utf-8", newline="\n").write(html)
    json.dump(meta, open(os.path.join(ordner, "meta.json"), "w", encoding="utf-8", newline="\n"), ensure_ascii=False, indent=1)
    print(os.path.join(ordner, "index.html"), f"{len(html) // 1024} KB")
