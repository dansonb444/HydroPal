# HydroPal

HydroPal is a pixel-art desktop companion for hydration and rest reminders. It was created for a simple real problem: sitting at a desk for a long time makes it easy to forget to drink water or take breaks.

The app turns those reminders into a small garden. When you log water, the plant grows and produces fruit. Fruit can be fed to your dog companion, and the dog responds with short dialogue bubbles, rest reminders, and weekly summaries.

## What It Helps With

- Remembering to drink water during long desk sessions.
- Building a gentle daily hydration habit.
- Taking focus breaks before sitting too long.
- Making health reminders feel less like alarms and more like a small companion.
- Tracking local progress without needing an account or cloud service.

HydroPal is a wellness helper, not a medical tool. Hydration goals are estimates and can be edited in settings.

## Current Features

- First-run setup for nickname, age, height, weight, and activity level.
- Automatic daily water goal calculation.
- Editable daily goal, quick water amount, pet name, weather display, focus time, and rest time.
- Local data persistence in `data/hydropal_state.json`.
- Pixel-art garden scene with animated weather, plant, basket, pet house, and dog.
- Manual water logging by entering an amount in ml.
- Quick water logging by clicking the cup or kettle in the garden.
- Configurable quick water amount, such as `250 ml` or `350 ml`.
- Daily water cap so records cannot exceed the daily goal.
- Plant growth based on hydration progress.
- Fruit production at `25%`, `50%`, `75%`, and `100%` of the daily goal.
- Fruit basket with expiring fruit.
- Feed the dog by clicking the basket or using the feed button.
- Dog dialogue bubbles for tips, interaction, water logging, and rest reminders.
- Focus/rest timer with start, pause, reset, and direct rest controls.
- Weekly summary based on calendar weeks, Monday through Sunday.

## Quick Start

From the project folder:

```bash
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python app.py
```

If the virtual environment already exists, you only need:

```bash
.venv/bin/python app.py
```

## Basic Use

1. Open HydroPal.
2. Complete the setup form.
3. Enter how much water you drank and click `Add Record`.
4. Or click the cup/kettle in the garden to quickly record your configured amount.
5. Watch the plant grow and produce fruit.
6. Click the basket to feed fruit to the dog.
7. Use the focus timer while working.
8. Click `Rest` whenever you want to start a break immediately.
9. Open `Weekly Summary` to review the current calendar week.

## Data And Migration

HydroPal stores user data locally:

```text
data/hydropal_state.json
```

To migrate to another computer, copy the project folder plus the `data` folder. The app does not currently require a server, account, or cloud sync.

## Project Docs

- `docs/requirements.md`
- `docs/plan.md`
