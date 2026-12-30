# Änderungen

## 2026-12-30
- Newsletter-Anmeldung läuft über b77.de (Frankfurt) statt direkt über den Versanddienst, mit Spam-Schutz und verständlichen Fehlermeldungen. Gemeinsames Skript `newsletter.js`, Datenschutztext angepasst.
- Schriften und Chart.js liegen auf dem eigenen Server (`fonts/`, `vendor/`), kein Abruf mehr bei Google oder jsdelivr.
- Nach Änderungen an alten Artikeln: `python3 tools/newsletter_umstellen.py`.
