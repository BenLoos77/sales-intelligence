# Sales Intelligence: Artikel-Generator

Zwei recherchierte Artikel pro Woche, dienstags und donnerstags. Läuft in GitHub Actions
([`daily-article.yml`](../.github/workflows/daily-article.yml)) und veröffentlicht direkt auf `main`.

## Ablauf

1. **Recherche** (`recherche.py`): Claude sucht im Web, öffnet die Seiten und liefert Belege mit
   Zitat, Zahlen und Adresse. Das Programm sucht jedes Zitat auf der geöffneten Seite und jede Zahl im Zitat.
2. **Schreiben**: Claude schreibt nur mit diesen Belegen. Das Programm prüft, dass jede Zahl in einem
   Beleg steht, der im selben Absatz verlinkt ist. Ein zweiter Durchgang sucht Behauptungen ohne Beleg.
3. **Ausgabe** (`generate.py`): baut HTML, Grafiken, `articles.json`, die Blöcke `SI:*` in `index.html` und die MP3.

Besteht ein Artikel die Prüfung nach vier Runden nicht, erscheint nichts und der Lauf endet rot.
Der zweite Termin am selben Tag versucht es erneut.

Grenze der Prüfung: Das Programm erkennt erfundene Zahlen und Zitate. Ob eine Studie gut gemacht ist,
beurteilt nur Claude. Die Belege jedes Laufs liegen 90 Tage als Datei `belege-…` am Lauf in GitHub Actions.

## Von Hand starten

*Actions* → *Sales Intelligence Artikel* → *Run workflow*. `probe` veröffentlicht nichts und legt das Ergebnis
zum Herunterladen ab, `sofort` veröffentlicht auch an anderen Tagen.

```bash
python generator/pruefung.py    # Prüfregeln testen, ohne Netz und Schlüssel
python generator/generate.py --sample --date 2027-01-05   # Beispielinhalt rendern
```

Danach `git checkout index.html articles.json && git clean -f articles/`.

## Stellschrauben

| Was | Wo |
|-----|----|
| Tage | `ERSCHEINT` in `generate.py` **und** `cron` in `daily-article.yml` (UTC) |
| Modell | `SI_MODEL` oder Vorgabe in `recherche.py` |
| Auftrag, Stil, Mindestzahl der Belege, gesperrte Seiten | oben in den Abschnitten von `recherche.py` |

Schlüssel: Secrets `ANTHROPIC_API_KEY` und `OPENAI_API_KEY` (nur für die MP3). Die `SI:*`-Marker in
`index.html` nicht entfernen, daran erkennt der Generator seine Bereiche.
