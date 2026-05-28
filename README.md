# HydroPal

HydroPal is a pixel-art hydration and rest companion for macOS. It turns daily drinking and rest breaks into a small garden where plants grow, fruit appears, and a pet companion gets fed and grows with you.

## Run

```bash
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python app.py
```

The app uses PySide6 for the desktop UI and stores data locally in:

```text
data/hydropal_state.json
```

To migrate to another computer later, copy the `data` folder with the project.

## Project Docs

- `docs/requirements.md`
- `docs/plan.md`
