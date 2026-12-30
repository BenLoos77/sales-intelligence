#!/usr/bin/env python3
"""Stellt alle Seiten vom offenen Brevo-Formular auf /newsletter.js um und
bindet Schriften und Chart.js lokal ein statt von Google und jsdelivr.

  python3 tools/newsletter_umstellen.py          umstellen (mehrfach aufrufbar)
  python3 tools/newsletter_umstellen.py --test   nur prüfen, nichts schreiben

Vor dem Livegang noch einmal laufen lassen: Das Magazin bekommt täglich einen
Artikel, der bis dahin aus der alten Vorlage entsteht. Bricht ab, wenn eine
Seite nicht zum erwarteten Aufbau passt, und schreibt dann gar nichts.
"""
import re, sys
from pathlib import Path

WURZEL = Path(__file__).resolve().parent.parent
ZIEL = "https://www.b77.de/api/newsletter"
ART = {"submitForm": "haupt", "submitMiniForm": "klein", "submitSideForm": "klein", "submitNlWidget": "fenster"}
FALLE = ('<input type="text" name="zusatz" value="" autocomplete="off" tabindex="-1" aria-hidden="true" '
         'style="position:absolute;left:-9999px;width:1px;height:1px;opacity:0">')
DANKE = "Sie erhalten gleich eine Mail mit dem Bestätigungslink, sofern Ihre Adresse noch nicht angemeldet ist."
SKRIPT = '<script src="/newsletter.js" defer></script>\n'


def ersetze(t, muster, neu, anzahl, name, was):
    t, n = re.subn(muster, neu, t, flags=re.S)
    if n != anzahl:
        sys.exit(f"{name}: {was} {n} mal gefunden, erwartet {anzahl}. Nichts geschrieben.")
    return t


def umstellen(t, name):
    start = name == "index.html"
    formulare = 3 if start else 2
    t = ersetze(t, r' onsubmit="return (submit\w+)\(event\)" action="https://6cd10c7b\.sibforms\.com/serve/[^"]+"',
                lambda m: f' data-newsletter="{ART[m[1]]}" action="{ZIEL}"', formulare, name, "Formular")
    t = ersetze(t, r'<input type="text" name="email_address_check"[^>]*>', FALLE, formulare, name, "verstecktes Feld")
    t = ersetze(t, r'\n *<input type="hidden" name="locale" value="de">', "", formulare, name, "Sprachfeld")
    t = ersetze(t, r'(?://[^\n]*\n)*function brevoSubmit.*?\n}\n(?:function submit\w+.*?\n}\n)+'
                   r"document\.getElementById\('nlClose'\).*?\n}\);\n", "", 1, name, "altes Skript")
    t = ersetze(t, r'(<div class="ok-text">)[^<]*(</div>)', rf"\g<1>{DANKE}\g<2>", 1, name, "Danke-Text")
    t = ersetze(t, r'(?=</body>\s*</html>\s*$)', SKRIPT, 1, name, "Seitenende")
    if start:
        # Vorname und Unternehmen kennt das Brevo-Formular nicht, sie gingen bisher ins Leere.
        t = ersetze(t, r'\n *<label for="name">Vorname</label>\n *<input[^>]*name="FIRSTNAME"[^>]*>\n', "", 1, name, "Vorname")
        t = ersetze(t, r'\n *<label for="company">[^<]*</label>\n *<input[^>]*name="COMPANY"[^>]*>\n', "", 1, name, "Unternehmen")
        t = ersetze(t, r'Bitte bestätigen Sie Ihre Anmeldung über die E-Mail, die wir Ihnen gerade gesendet haben\.', DANKE, 1, name, "Danke-Text")
        t = ersetze(t, r'(<div class="label">Newsletter-Anmeldung</div>\s*<div class="value">).*?(</div>)', lambda m: m[1] + DATENSCHUTZ + m[2], 1, name, "Datenschutz")
    if "sibforms" in t or "brevoSubmit" in t:
        sys.exit(f"{name}: Rest vom alten Formular gefunden. Nichts geschrieben.")
    return t


def lokal(t, name):
    """Schriften und Chart.js vom eigenen Server, ohne Aufruf bei Dritten."""
    if "fonts.googleapis.com" in t:
        t = ersetze(t, r'<link href="https://fonts\.googleapis\.com/css2[^"]+" rel="stylesheet">',
                    '<link href="/fonts/fonts.css" rel="stylesheet">', 1, name, "Google Fonts")
    if "cdn.jsdelivr.net" in t:
        t = ersetze(t, r'<script src="https://cdn\.jsdelivr\.net/npm/chart\.js@4\.5\.0/dist/chart\.umd\.js"[^>]*></script>',
                    '<script src="/vendor/chart-4.5.0.umd.js"></script>', 1, name, "Chart.js")
    return t


DATENSCHUTZ = (
    "Wenn Sie unseren Newsletter bestellen, verarbeiten wir Ihre E-Mail-Adresse, um Ihnen den Newsletter zu schicken. "
    "Rechtsgrundlage ist Ihre Einwilligung nach Art. 6 Abs. 1 lit. a DSGVO. Sie bekommen zuerst eine Mail mit einem "
    "Bestätigungslink, erst nach dem Klick darauf sind Sie angemeldet. Abbestellen können Sie jederzeit über den Link im Newsletter. "
    "Das Formular läuft über unsere Website b77.de (Verarbeitung in Frankfurt am Main), der Versand über den E-Mail-Dienst Brevo "
    "als Auftragsverarbeiter. Zum Schutz vor Missbrauch prüfen wir, wie oft über denselben Anschluss und für dieselbe Adresse "
    "Anmeldungen eingehen. Die IP-Adresse halten wir dafür nur kurz im Arbeitsspeicher und speichern sie nicht dauerhaft, die "
    "Versandprotokolle bei Brevo werden nach einem Monat gelöscht. Rechtsgrundlage dafür ist unser berechtigtes Interesse an "
    "einem sicheren Formular (Art. 6 Abs. 1 lit. f DSGVO)."
)

if __name__ == "__main__":
    neu = {}
    for f in [WURZEL / "index.html", WURZEL / "article-template.html", *sorted((WURZEL / "articles").glob("*.html"))]:
        alt = f.read_text(encoding="utf-8")
        t = lokal(alt if "/newsletter.js" in alt else umstellen(alt, f.name), f.name)
        if t != alt:
            neu[f] = t
    if "--test" not in sys.argv:
        for f, t in neu.items():
            f.write_text(t, encoding="utf-8")
    print(f"{len(neu)} Seiten", "geprüft" if "--test" in sys.argv else "umgestellt")
