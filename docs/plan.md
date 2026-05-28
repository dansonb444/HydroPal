# HydroPal Implementation Plan

## Phase 1: Local-First MVP

1. Set up the Python project.
   - Use only Python standard library for the first prototype.
   - Use `tkinter` for the desktop UI.
   - Store all data in JSON.

2. Build the data model.
   - Profile.
   - Settings.
   - Hydration records.
   - Fruit inventory.
   - Pet state.
   - Garden state.

3. Build onboarding.
   - Ask for nickname, age, height, weight, and activity level.
   - Calculate daily water target.
   - Save profile and settings locally.

4. Build the garden dashboard.
   - Pixel-style canvas scene.
   - Hydration progress.
   - Plant growth state.
   - Pet state and message.
   - Basket count.

5. Build water logging.
   - Quick amount buttons.
   - Manual amount entry.
   - Backdated date/time entry.
   - Daily total recalculation.

6. Build fruit and pet loop.
   - Produce fruit once the daily goal is reached.
   - Expire fruit after 72 hours.
   - Feed pet with fruit.
   - Grow pet and update mood.

7. Build focus/rest reminder loop.
   - Start/pause/reset timer.
   - Configurable focus and rest minutes.
   - Pet message when it is time to rest or return to focus.

8. Add light summary features.
   - Daily pet tip.
   - Weekly local summary text.

## Phase 2: Better Desktop App

1. Add macOS notifications.
2. Add import/export UI.
3. Add richer pixel art assets.
4. Add achievement and unlock systems.
5. Add weather provider integration.

## Phase 3: Polish And Packaging

1. Improve animation.
2. Add sound and mute controls.
3. Package as a macOS `.app`.
4. Add app icon and release workflow.
