#!/usr/bin/env python3
"""text/<page>.<lang>.txt -> <page>.html. A new language = new text files + a line in LANGS and HOME."""
import hashlib, html, re, pathlib
R = pathlib.Path(__file__).parent
LANGS = ["en", "fr", "de", "nl", "it", "uk"]
# the version in the link makes browsers and GitHub drop the old copy at once
V = lambda f: f + "?v=" + hashlib.md5((R / f).read_bytes()).hexdigest()[:8]
TITLES = {"privacy": "Privacy Policy", "terms": "Terms of Use", "support": "Help and feedback"}
HOME = {
    "en": ("Hearts, Spades and Euchre", "Play, learn and get better. No bets, no coins, just cards.", ["Privacy Policy", "Terms of Use", "Help and feedback"]),
    "fr": ("Hearts, Spades et Euchre", "Jouez, apprenez, progressez. Ni mises ni pièces, juste des cartes.", ["Politique de confidentialité", "Conditions d'utilisation", "Aide et avis"]),
    "de": ("Hearts, Spades und Euchre", "Spielen, lernen, besser werden. Keine Einsätze, keine Münzen, nur Karten.", ["Datenschutzerklärung", "Nutzungsbedingungen", "Hilfe und Feedback"]),
    "nl": ("Hearts, Spades en Euchre", "Speel, leer en word beter. Geen inzetten, geen munten, alleen kaarten.", ["Privacybeleid", "Gebruiksvoorwaarden", "Hulp en feedback"]),
    "it": ("Hearts, Spades ed Euchre", "Gioca, impara, migliora. Niente scommesse né monete, solo carte.", ["Informativa sulla privacy", "Termini di utilizzo", "Aiuto e commenti"]),
    "uk": ("Hearts, Spades і Euchre", "Грайте, вчіться, ставайте кращими. Без ставок і монет, лише карти.", ["Політика конфіденційності", "Умови використання", "Допомога й відгуки"]),
}
def inline(s):
    s = html.escape(s, quote=False)
    s = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", s)
    return re.sub(r"\[(.+?)\]\((.+?)\)", r'<a href="\2">\1</a>', s)
def body(t):
    out, ul, card, q = [], False, False, False
    def shut():
        nonlocal ul
        if ul: out.append("</ul>"); ul = False
    def end():
        nonlocal q
        shut()
        if q: out.append("</details>"); q = False
    def opened():
        nonlocal card
        if not card: out.append('<div class="card">'); card = True
    for l in filter(None, map(str.strip, t.splitlines())):
        if l.startswith("# "): out.append(f"<h1>{inline(l[2:])}</h1>")
        elif l.startswith("> "): out.append(f'<p class="meta">{inline(l[2:])}</p>')
        elif l.startswith("== "):
            end()
            if card: out.append("</div>")
            out.append(f'<div class="card"><h2>{inline(l[3:])}</h2>'); card = True
        elif l.startswith("## "): opened(); shut(); out.append(f"<h2>{inline(l[3:])}</h2>")
        elif l.startswith("- "):
            if not ul: out.append("<ul>"); ul = True
            out.append(f"<li>{inline(l[2:])}</li>")
        elif l.startswith("? "): end(); out.append(f"<details><summary>{inline(l[2:])}</summary>"); q = True
        elif l.startswith("!! "): shut(); a, b = l[3:].split(" | "); out.append(f'<a class="btn" href="{b}">{a}</a>')
        else: opened(); shut(); out.append(f"<p>{inline(l)}</p>")
    end()
    if card: out.append("</div>")
    return "\n".join(out)
def page(name, title, desc, parts):
    sw = "".join(f'<button type="button" data-set="{l}">{l.upper()}</button>' for l in LANGS)
    secs = "\n".join(f'<section data-lang="{l}" lang="{l}"{"" if l == "en" else " hidden"}>\n{parts[l]}\n</section>' for l in LANGS)
    (R / name).write_text(f'''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="color-scheme" content="dark">
<title>{title}</title>
<meta name="description" content="{desc}">
<link rel="icon" href="icon.png">
<link rel="apple-touch-icon" href="icon.png">
<link rel="stylesheet" href="{V("style.css")}">
</head>
<body>
<div class="wrap">
<header>
<a class="brand" href="index.html"><img src="icon.png" alt=""><span>Cardsville</span></a>
<div class="lang" role="group" aria-label="Language">{sw}</div>
</header>
<main>
{secs}
</main>
<p class="foot">© 2026 Oleksandr Boiko · <a href="mailto:boiko.cooperation@gmail.com">boiko.cooperation@gmail.com</a></p>
</div>
<script src="{V("lang.js")}"></script>
</body>
</html>
''')
for p, t in TITLES.items():
    page(f"{p}.html", f"Cardsville - {t}", f"{t} for the Cardsville card game.", {l: body((R / f"text/{p}.{l}.txt").read_text()) for l in LANGS})
# opened from Settings in the app; not on the start page
page("report.html", "Cardsville - Report an ad", "Report an ad seen in the Cardsville card game.", {l: body((R / f"text/report.{l}.txt").read_text()) for l in LANGS})
page("index.html", "Cardsville", "Cardsville: Hearts, Spades and Euchre. Privacy policy, terms of use and support.",
     {l: f"<h1>{h}</h1>\n<p class=\"meta\">{m}</p>\n<div class=\"links\">" + "".join(f'<a href="{p}.html">{t}</a>' for p, t in zip(TITLES, n)) + "</div>" for l, (h, m, n) in HOME.items()})
