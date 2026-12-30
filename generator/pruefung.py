"""Prüft die Regeln aus recherche.py ohne Netz und ohne API-Schlüssel. Aufruf: python generator/pruefung.py"""
import copy
import sys
from types import SimpleNamespace as N

import generate as g
import recherche as r

fehlt = []


def ok(name, wahr):
    print("ok    " if wahr else "FEHLER", name)
    if not wahr:
        fehlt.append(name)


def beleg(i, zitat, zahlen, url, wer):
    return {"id": i, "aussage": zitat, "zahlen": zahlen, "zitat": zitat, "url": url, "erhoben_von": wer,
            "veroeffentlicht_von": wer, "titel": f"Studie {wer}", "jahr": 2026}


BELEGE = [
    beleg("F1", "Von den befragten Unternehmen nutzen 41 Prozent Künstliche Intelligenz im Betrieb.", ["41 %"], "https://www.amt.example/ki", "Amt"),
    beleg("F2", "The survey covered 1,250 firms and found 2.3 million open quotes per year.", ["1.250", "2,3"], "https://verband.example/a?id=2", "Verband"),
    beleg("F3", "Im Mittelstand fehlt vor allem das Personal für solche Vorhaben im Vertrieb.", [], "https://uni.example/b/", "Hochschule"),
    beleg("F4", "Rund 17,5 Prozent der Betriebe planen im Vertrieb den Einsatz bis 2028.", ["17,5 %"], "https://kammer.example/c", "Kammer"),
    beleg("F5", "Die Verordnung gilt für Anbieter und Betreiber von KI-Systemen gleichermaßen.", [], "https://recht.example/d", "Behörde"),
]
SEITEN = {r.adresse(b["url"]): "Vorspann. " + b["zitat"].replace("Künstliche", "Künst-\nliche").replace(" im ", " **im** ") + " Ende." for b in BELEGE}
RECHERCHE = {"thema": "t", "these": "t", "grenzen": "g", "belege": BELEGE}


def ohne(i, **neu):
    d = copy.deepcopy(RECHERCHE)
    d["belege"][i].update(neu)
    return " ".join(r.belege_pruefen(d, SEITEN, 2026))


ok("echte Belege bestehen", r.belege_pruefen(RECHERCHE, SEITEN, 2026) == [])
ok("erfundenes Zitat fällt auf", "steht so nicht" in ohne(0, zitat="Von den befragten Unternehmen nutzen 70 Prozent Künstliche Intelligenz im Betrieb.", zahlen=["70 %"]))
ok("Zahl außerhalb des Zitats fällt auf", "steht nicht im Zitat" in ohne(0, zahlen=["70 %"]))
ok("verschobenes Komma fällt auf", "steht so nicht" in ohne(3, zitat=BELEGE[3]["zitat"].replace("17,5", "175")))
ok("nicht geöffnete Seite fällt auf", "nicht geöffnet" in ohne(0, url="https://amt.example/andere"))
ok("eigenes Magazin ist keine Quelle", "nicht erlaubt" in ohne(0, url="https://sales-intelligence.b77.de/articles/x.html"))
ok("nur echte Webadressen", "nicht geöffnet" in ohne(0, url="javascript://amt.example/ki"))
ok("alte Studie fällt auf", "zu alt" in ohne(0, jahr=2019))
ok("zu wenige Belege fallen auf", "nötig sind" in " ".join(r.belege_pruefen({**RECHERCHE, "belege": BELEGE[:3]}, SEITEN, 2026)))

TEXT = ("Im Vertrieb entscheidet am Ende nicht das Werkzeug, sondern die Frage, wer es im Alltag wirklich benutzt und pflegt. " * 11).strip()
ARTIKEL = {
    "slug": "ki-im-angebot", "eyebrow": "Schwerpunkt", "title_html": "Wer das Angebot schreibt, wenn <em>die Technik fehlt</em>",
    "deck": "41 Prozent der Unternehmen nutzen KI [[F1]].", "reading_time": "6 Minuten", "kpi": "41 %", "color": "#FFFFFF", "sources": "Amt 2026",
    "cover": {"curved_title": "KI im Betrieb", "kpi": "41 %", "subtitle": "nutzen KI im Betrieb"},
    "cover_svg": {"eyebrow_caps": "SCHWERPUNKT", "kpi": "41 %", "caps_line": "DER UNTERNEHMEN", "italic1": "a", "italic2": "b", "bottom_caps": "KI"},
    "hero_svg": {"top_caps": "KI", "big_number": "41", "big_units": "%", "caption_caps": "NUTZEN KI · AMT 2026", "italic1": "a", "italic2": "b",
                 "box_value": "17,5 %", "box_caps": "PLANEN", "right1": "a", "right2": "b", "right3": "c", "source_caps": "QUELLE · AMT 2026"},
    "body": [
        {"type": "p", "html": f"41 Prozent nutzen KI [[F1]]. {TEXT}"}, {"type": "h3", "html": "Der <em>Alltag</em>"},
        {"type": "p", "html": f"Befragt wurden 1.250 Firmen mit 2,3 Millionen Angeboten [[F2]]. {TEXT}"}, {"type": "pullquote", "html": "Es fehlt an Menschen."},
        {"type": "h3", "html": "Das Personal"}, {"type": "p", "html": f"Es fehlt an Personal [[F3]]. {TEXT}"},
        {"type": "inline_fig", "title_caps": "DREI SCHRITTE", "cap": "Schritte", "cols": [{"num": f"0{i}", "head": "Klein anfangen", "lines": ["Ein Team"]} for i in (1, 2, 3)]},
        {"type": "h3", "html": "Der Plan"}, {"type": "p", "html": f"17,5 Prozent planen es bis 2028 [[F4]]. {TEXT}"}],
}
FRUEHER = ["Siebzig Prozent der Angebote, die niemand prüft"]


def text(aendern):
    a = copy.deepcopy(ARTIKEL)
    aendern(a)
    return " ".join(r.text_pruefen(a, BELEGE, FRUEHER))


ok("sauberer Artikel besteht", r.text_pruefen(ARTIKEL, BELEGE, FRUEHER) == [])
ok("erfundene Zahl fällt auf", "Zahl 70" in text(lambda a: a["body"][0].update(html=f"70 Prozent [[F1]]. {TEXT}")))
ok("Zahl mit falschem Verweis fällt auf", "Zahl 41" in text(lambda a: a["body"][0].update(html=f"41 Prozent [[F3]]. {TEXT}")))
ok("erfundene Zahl in der Grafik fällt auf", "Zahl 20" in text(lambda a: a["hero_svg"].update(box_value="+20 %")))
ok("Zahl als Wort fällt auf", "in Ziffern" in text(lambda a: a["body"][0].update(html=f"Siebzig Prozent [[F1]]. {TEXT}")))
ok("alte Titelformel fällt auf", "Schlagzeile enthält" in text(lambda a: a.update(title_html="Siebzig Prozent der <em>Angebote</em>")))
ok("fremder Studienname fällt auf", "Gartner wird genannt" in text(lambda a: a["body"][0].update(html=f"Laut Gartner [[F1]]. {TEXT}")))
ok("unbekannter Verweis fällt auf", "F9 gibt es nicht" in text(lambda a: a["body"][0].update(html=f"So [[F9]]. {TEXT}")))

# Ausgabe
DATEN = g.saeubern({**copy.deepcopy(ARTIKEL), "recherche": RECHERCHE})
html = g.build_body_html(DATEN, "1. Januar 2027")
ok("Verweis führt zur Quelle", '<sup class="beleg"><a href="https://www.amt.example/ki"' in html and "[[F" not in html)
ok("Quellenliste vollständig", html.count("<li>") == 4 and 'href="https://kammer.example/c"' in html)
ok("Vorlesetext ohne Verweise", "[[" not in g.build_narration(DATEN))
ok("fremdes Markup wird entfernt", g.saeubern('<em>a</em><script src="x">b</script>') == '<em>a</em>script src="x"b/script')


# Ablauf mit nachgestelltem Claude: erst falsche, dann richtige Belege; erst falscher, dann richtiger Artikel
class Block(N):
    def model_dump(self):
        return {k: v for k, v in self.__dict__.items()}


class Falsch:
    def __init__(self, antworten):
        self.antworten, self.anfragen = antworten, []
        self.beta = N(messages=self)

    def stream(self, **kw):
        self.anfragen.append(kw)
        stop, inhalt = self.antworten.pop(0)
        u = N(input_tokens=1, output_tokens=1, cache_read_input_tokens=0, cache_creation_input_tokens=0, server_tool_use=None)

        class S:
            def __enter__(s):
                return N(get_final_message=lambda: N(stop_reason=stop, content=inhalt, usage=u))

            def __exit__(s, *a):
                return False
        return S()


def js(d):
    import json
    return [N(type="text", text=json.dumps(d, ensure_ascii=False))]


holen = []
for n, b in enumerate(BELEGE):
    holen += [Block(type="server_tool_use", id=f"s{n}", name="web_fetch", input={"url": b["url"]}),
              Block(type="web_fetch_tool_result", tool_use_id=f"s{n}", content={"type": "web_fetch_result", "url": "https://ziel.example/weiter" if n == 0 else b["url"],
                    "content": {"type": "document", "source": {"type": "text", "data": SEITEN[r.adresse(b["url"])]}}})]
falsch = copy.deepcopy(RECHERCHE)
falsch["belege"][0].update(zitat="Von den befragten Unternehmen nutzen 70 Prozent bereits solche Systeme.", zahlen=["70 %"])
schlecht = {**copy.deepcopy(ARTIKEL), "kpi": "70 %"}
c = Falsch([("pause_turn", holen), ("tool_use", [Block(type="tool_use", id="t1", name="belege_abgeben", input=falsch)]),
            ("tool_use", [Block(type="tool_use", id="t2", name="belege_abgeben", input=RECHERCHE)])])
ok("falsche Belege gehen zurück, richtige kommen durch", r.recherchieren(c, "1. Januar 2027", 2026, FRUEHER) == RECHERCHE
   and c.anfragen[2]["messages"][3]["content"][0]["is_error"] is True)
c = Falsch([("end_turn", js(schlecht)), ("schema_enforcement_failed", []), ("end_turn", js(ARTIKEL)), ("end_turn", js({"beanstandungen": [{"stelle": "x", "grund": "zu stark"}]})),
            ("end_turn", js(ARTIKEL)), ("end_turn", js({"beanstandungen": []}))])
ok("Artikel wird bis zur Freigabe überarbeitet", r.schreiben(c, "1. Januar 2027", RECHERCHE, FRUEHER, g.ARTICLE_SCHEMA) == ARTIKEL and not c.antworten)
c = Falsch([("end_turn", js(schlecht))] * r.RUNDEN)
try:
    r.schreiben(c, "1. Januar 2027", RECHERCHE, FRUEHER, g.ARTICLE_SCHEMA)
    ok("Unbelegtes erscheint nicht", False)
except r.NichtBelegt:
    ok("Unbelegtes erscheint nicht", True)

print(f"\n{'ALLES BESTANDEN' if not fehlt else 'NICHT BESTANDEN: ' + ', '.join(fehlt)}")
sys.exit(bool(fehlt))
