# HydroPal Requirements

## Product Vision

HydroPal is a local-first desktop companion app for hydration and rest. It combines a pixel-art garden, plant growth, fruit rewards, and a dog companion so daily self-care feels like tending a small living world instead of obeying a plain reminder.

The project was created because the user often sits at a desk for long periods and forgets to drink water or rest. HydroPal should help with two primary needs:

- Remind the user to drink water.
- Remind the user to rest after focused work.

Secondary benefits:

- Make habit tracking more motivating through visual feedback.
- Reduce harsh notification fatigue by using a companion character.
- Keep data local and easy to migrate.
- Encourage small, sustainable breaks and hydration habits.

## Target Platform

- Primary: macOS on a Mac mini.
- Runtime: Python with PySide6.
- Storage: local JSON.
- No account or cloud service required for MVP.

## Core Experience

The user opens HydroPal and sees a pixel-art garden with:

- Animated sky/weather.
- Grass and scattered stones.
- A drink-recording table with cup/kettle.
- A plant in a pot.
- A fruit basket.
- A dog companion.
- A dog house and play elements.

The user records water. The plant grows. At hydration milestones, fruit appears in the basket. The user can click the basket or use a button to feed fruit to the dog. The dog grows, changes mood, and speaks through temporary dialogue bubbles.

The app should feel gentle and encouraging. It should reward progress without shaming the user.

## User Profile And Goal Setting

On first launch, the user enters:

- Nickname, meaning what the pet should call the user.
- Age.
- Height.
- Weight.
- Activity level.

HydroPal calculates a suggested daily water target and stores it as the default goal.

Current calculation:

- Base water: `weight_kg * 35 ml`.
- Activity adjustment:
  - Low: `+0 ml`.
  - Normal: `+250 ml`.
  - Active: `+500 ml`.
  - Very active: `+750 ml`.
- Suggested target is clamped to `1200 ml` through `4000 ml`.

The user can edit the goal in Settings. Manual daily goals must stay between `500 ml` and `4000 ml`.

Rationale: general adult total water intake recommendations are commonly around `2.7 L` to `3.7 L` per day from food and fluids combined. HydroPal records drinking water only, so `4000 ml` is used as a practical maximum for normal use.

## Settings

Settings should include, in this order:

1. What should your pet call you?
2. Pet name.
3. Weather display.
4. Daily goal in ml.
5. Quick water amount in ml.
6. Focus minutes.
7. Rest minutes.

The quick water amount controls how much is logged when the user clicks the cup/kettle in the garden.

## Hydration Records

The user can record water with:

- Manual amount input in ml.
- Garden quick logging by clicking the cup/kettle.

The app intentionally keeps the current flow simple:

- No date picker in the main UI.
- Records use the current timestamp.
- The user can reset today's records if a mistake was made.

Each record stores:

- Unique ID.
- Amount in ml.
- Timestamp.
- Created timestamp.

Rules:

- Amount must be positive.
- Daily total cannot exceed the daily goal.
- Resetting today removes today's water records, today's fruit, and today's fruit milestone awards.

## Plant Growth And Fruit

Plant growth depends on daily hydration progress.

Growth states:

- Seed: `0-24%`.
- Sprout: `25-49%`.
- Growing plant: `50-74%`.
- Flowering plant: `75-99%`.
- Fruit plant: `100%`.

Fruit generation:

- A fruit is produced at `25%`, `50%`, `75%`, and `100%` of the daily goal.
- If one record crosses multiple milestones, multiple fruits may be produced.
- Fruits are stored in the basket.
- Fruits expire after 72 hours.

## Pet Companion

The pet is currently a dog companion.

Current interactions:

- The dog moves around the garden.
- Clicking the dog triggers a playful response.
- The dog speaks through temporary dialogue bubbles.
- Clicking the basket feeds fruit to the dog.
- A button can also feed the dog.
- Feeding fruit increases dog XP and can increase its level.

Dialogue bubble behavior:

- Bubbles should not stay visible forever.
- Bubbles appear after interactions, water logging, focus/rest transitions, and dog tips.
- Bubbles disappear automatically after a few seconds.

Future pet support should allow:

- Alternate dog sprites.
- Cat or other pet options.
- More animation states, such as eating, sleeping, walking, jumping, and idle.

## Reminders And Timers

Focus/rest timer:

- Start focus.
- Pause.
- Reset.
- Start rest directly without waiting for focus to finish.
- When focus ends, the dog reminds the user to rest.
- When rest ends, the dog can invite the user back to focus.

Hydration reminders:

- Future versions should add configurable reminder intervals.
- Reminders should appear through dog dialogue, menu bar status, or native notification.

## Weekly Summary

Weekly Summary should use calendar weeks:

- Monday through Sunday.
- Example: if today is Thursday, May 28, 2026, the week is May 25, 2026 through May 31, 2026.

The summary should include:

- Week date range.
- Goal days.
- Total water.
- Daily totals for each day in the calendar week.

The dialog should be themed, with a pixel dog icon instead of a generic system warning icon.

## Garden Scene

Current visual design:

- Pixel-art inspired garden drawn with PySide6 painting.
- Animated clouds and weather effects.
- Animated dog movement.
- Scattered stones.
- Fruit basket near the drinking table.
- Plant and pot with growth-state changes.
- Temporary dog dialogue bubble.

Weather:

- Current implementation supports local visual modes: Auto, Sunny, Cloudy, Rainy.
- Current Auto behaves like Sunny.
- Real system/weather API integration is not implemented yet.

## Local Data And Migration

All important data is stored locally and should survive restarts.

Current storage:

```text
data/hydropal_state.json
```

To migrate:

- Copy the project folder and the `data` folder.

Future data features:

- Export/import UI.
- Backup reminder.
- Optional cloud sync, if explicitly desired.

## Current MVP Scope

The current app includes:

- First-run onboarding.
- Automatic water goal calculation.
- Editable settings.
- Pixel garden main screen.
- Manual water logging.
- Quick cup/kettle water logging.
- Daily water cap.
- Reset today's records.
- Plant growth states.
- Fruit generation at hydration milestones.
- Expiring fruit basket.
- Feeding pet via basket click or button.
- Pet dialogue bubbles.
- Pet click interaction.
- Focus/rest timer with direct rest control.
- Calendar-week summary.
- Local JSON persistence.

## Future Improvements

### Visual Style

- Replace code-drawn shapes with real pixel sprite assets.
- Add 2-4 frame dog animations: idle, walk, wag, eat, sleep.
- Make plant stages more visually distinct.
- Add cup/kettle water splash animation.
- Add water droplets moving from cup to plant after logging.
- Add fruit eating animation when the dog is fed.
- Add richer seasonal garden backgrounds.
- Add day/night lighting.
- Add unlockable decorations: lights, flowers, fences, toys, paths, and pot styles.

### Weather And Time

- Add real weather API integration, such as Open-Meteo.
- Let the user set city/location in Settings.
- Change scene based on real weather: sunny, cloudy, rainy, stormy, hot, cold.
- Add weather-specific dog dialogue.
- Add sunrise, daytime, sunset, and night modes based on local time.
- Add rain effects that make plants look more lively.

### Reminders

- Add configurable hydration reminder interval.
- Add "remind me later."
- Add macOS native notifications.
- Add menu bar dog icon with status.
- Add mini floating dog head mode.
- Let minimized mode still remind the user to drink or rest.

### Menu Bar / Mini Mode

- Add a macOS menu bar dog icon using `QSystemTrayIcon`.
- Clicking the dog icon should reopen the main window.
- The menu should include Add Water, Start Rest, Open, and Quit.
- The dog icon could change expression based on hydration progress.
- Later, add a small floating dog-head window.

### Tracking And Reports

- Add history page.
- Add daily and weekly charts.
- Add calendar view.
- Add undo last record.
- Add editable record list.
- Add streaks and weekly completion badges.
- Improve weekly summary visual design.

### Gamification

- Add achievements.
- Add unlock gallery.
- Add pet friendship level.
- Add garden level.
- Add different fruit types.
- Add special rewards for streaks.
- Add gentle recovery mechanics for missed days.

### Packaging

- Package as a macOS `.app`.
- Add app icon.
- Add signed release workflow if needed.
- Add one-command setup script for new users.
