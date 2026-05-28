# HydroPal Implementation Plan

## Completed Foundation

1. Python project setup.
   - Uses PySide6 for the desktop app.
   - Uses local JSON persistence.
   - Keeps core logic separate from UI.

2. Data model.
   - Profile.
   - Settings.
   - Hydration records.
   - Fruit inventory.
   - Fruit milestone awards.
   - Pet state.
   - Garden state.

3. Onboarding.
   - Nickname.
   - Age.
   - Height.
   - Weight.
   - Activity level.
   - Suggested daily water target.

4. Garden dashboard.
   - Pixel-art scene.
   - Animated dog.
   - Weather modes.
   - Plant, pot, basket, table, cup/kettle, dog house.
   - Dog dialogue bubble.

5. Hydration flow.
   - Manual amount input.
   - Click cup/kettle to log quick amount.
   - Configurable quick water amount.
   - Daily max cap.
   - Reset today's records.

6. Fruit and pet loop.
   - Fruit at 25%, 50%, 75%, and 100%.
   - Fruit expiry.
   - Click basket to feed dog.
   - Feed button remains available.
   - Pet XP and level.

7. Focus/rest loop.
   - Start, pause, reset.
   - Direct Rest button.
   - Dog dialogue reminder when focus/rest changes.

8. Weekly summary.
   - Calendar week, Monday through Sunday.
   - Pixel dog themed dialog.

## Phase 1: Stabilize The MVP

1. Add input polish.
   - Better validation messages.
   - Disable Add Record when input is invalid.
   - Add undo last record.

2. Improve data management.
   - Export data.
   - Import data.
   - Show data file location in Settings.
   - Add backup guidance.

3. Improve reports.
   - Add a simple history screen.
   - Add charts for daily totals.
   - Improve weekly summary layout.

## Phase 2: Reminder System

1. Hydration reminders.
   - Configurable reminder interval.
   - Dog dialogue reminder while window is open.
   - Optional macOS notification.
   - Snooze option.

2. Menu bar mode.
   - Add `QSystemTrayIcon`.
   - Use a dog-head icon.
   - Click to restore main window.
   - Menu actions: Add Water, Start Rest, Open, Quit.

3. Mini pet mode.
   - Optional floating dog head.
   - Click to restore app.
   - Bubble reminders while minimized.

## Phase 3: Visual Upgrade

1. Replace code-drawn objects with pixel sprites.
2. Add sprite animation frames.
3. Add eating animation when feeding fruit.
4. Add cup/kettle interaction animation.
5. Add plant growth transitions.
6. Add unlockable garden decorations.
7. Add day/night lighting.

## Phase 4: Weather And Context

1. Add real weather integration.
   - Suggested provider: Open-Meteo.
   - User-configured city/location.
   - Cache weather response locally.

2. Weather-driven scene.
   - Sunny, cloudy, rainy, stormy, hot, cold.
   - Weather-specific dialogue.
   - Rain, wind, cloud, and sunlight animation.

3. Time-aware scene.
   - Morning.
   - Afternoon.
   - Sunset.
   - Night.

## Phase 5: Gamification

1. Add achievements.
2. Add streaks.
3. Add unlock gallery.
4. Add pet friendship level.
5. Add garden level.
6. Add fruit varieties.
7. Add decorations earned from weekly goals.

## Phase 6: Packaging

1. Create macOS app bundle.
2. Add app icon.
3. Add release instructions.
4. Add simple installer or setup script.
5. Consider signing/notarization if distributed publicly.
