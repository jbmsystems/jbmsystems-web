# jbmsystems.github.io

Hemsidan för JBM Systems AB, jbmsystems.se.

```bash
python3 scripts/build.py                 # bygger dist/ från src/
python3 -m http.server -d dist 8000      # förhandsgranska på http://localhost:8000
```

Varje push till `main` byggs och publiceras med GitHub Pages. Mer om upplägg och regler finns i `CLAUDE.md`.
