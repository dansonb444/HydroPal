# HydroPal Requirements

## Product Vision

HydroPal is a local-first desktop companion app for hydration and rest. It combines a pixel-art garden, plant growth, and a pet companion so that daily self-care feels like tending a small living world instead of obeying a reminder tool.

The first target platform is macOS on a Mac mini. The app should be simple to run during development, preserve all user data locally, and make future migration easy by keeping the user profile, hydration records, garden progress, pet state, fruit inventory, and settings in portable files.

## Core Experience

The user opens HydroPal and sees a pixel-style garden scene with weather, sunlight, plants, a pet, a pet house, a play area, a fruit basket, and a small drink-recording table. The user records water by clicking drink controls, then sees the plant grow. As hydration milestones are reached, the plant produces fruit. Fruits can be stored for a limited time and used to feed the pet, helping the pet grow and change mood.

The app should feel encouraging and gentle. It should reward progress, allow missed records to be added later, and avoid harsh failure states.

## User Profile And Goal Setting

On first launch, the user enters:

- Nickname, meaning what the pet should call the user.
- Age.
- Height.
- Weight.
- Activity level.

HydroPal calculates a suggested daily water target and stores it as the default goal. The user can later edit the goal manually in settings.

Suggested calculation for MVP:

- Base water: `weight_kg * 35 ml`.
- Activity adjustment:
  - Low: `+0 ml`.
  - Normal: `+250 ml`.
  - Active: `+500 ml`.
  - Very active: `+750 ml`.
- Clamp suggested target to a practical range of `1200 ml` to `4000 ml`.

This is a wellness estimate, not medical advice.

## Hydration Records

The user can record drinking water at any time.

Required input modes:

- Quick add buttons: `100 ml`, `150 ml`, `200 ml`, `250 ml`, `500 ml`.
- Manual amount input.
- Backdated entry by choosing a date and time.

Each record stores:

- Unique ID.
- Amount in ml.
- Timestamp.
- Created timestamp.

The daily total is calculated from records for the selected local date.

## Plant Growth And Fruit

Plant growth depends on daily hydration progress.

MVP growth states:

- Seed: `0-24%` of daily goal.
- Sprout: `25-49%`.
- Growing plant: `50-74%`.
- Flowering plant: `75-99%`.
- Fruit plant: `100%+`.

Fruit generation:

- When the user reaches a daily hydration milestone, HydroPal can produce fruit.
- MVP milestone: one fruit when the daily goal is reached.
- Future milestones may add fruit at `50%`, streak bonuses, and weekly bonuses.

Fruit storage:

- Fruits are stored in a basket.
- Each fruit has a creation time and expiry time.
- MVP expiry duration: 72 hours.
- Expired fruits are removed automatically when the app opens or the basket updates.

## Pet Companion

The pet is initially a dog or dog-like companion. The design should allow replacing or adding cat skins later.

Pet features:

- Has a name or species label.
- Calls the user by nickname.
- Has mood states such as relaxed, happy, hungry, sleepy, and playful.
- Can be fed with fruit from the basket.
- Grows as it is fed.
- Can show short mood messages on a timer.
- Can remind the user to rest according to the configured interval.

Pet environment:

- Pet house.
- Play area.
- Ball or toy.
- Basket for fruit storage.

## Reminders And Summaries

Daily light tip:

- Once per day, the pet generates a short message, such as "The garden feels bright today. Remember to sip some water."
- MVP stores whether today already received a tip.

Rest reminders:

- User can configure a rest interval.
- MVP defaults to 25 minutes of focus and 5 minutes of rest.
- The pet can display a reminder message when the timer completes.

Weekly summary:

- Once per week, HydroPal should summarize hydration totals, goal completion days, streaks, and pet/garden progress.
- MVP can generate a local text summary in-app.

## Garden Scene

The default scene is a pixel-art garden.

Required elements:

- Sky, sun, and weather variation.
- Ground or grass.
- Plant area.
- Pet and pet house.
- Fruit basket.
- Small table with cup/kettle as drink logging affordances.
- Optional chair and back-facing person can be added later if it improves the composition.

Weather:

- Ideal: use real local weather to alter the scene.
- MVP: use time-of-day and a local selectable weather mode.
- Future: integrate a weather API after user chooses location and API provider.

Unlockable elements:

- Extra plants.
- Backgrounds.
- Pet toys.
- Garden decorations.
- Pet skins.

Unlocks should be driven by hydration goal completion, streaks, and pet growth.

## Local Data And Migration

All important data must be stored locally and survive app restarts.

MVP storage:

- JSON file under `data/hydropal_state.json`.
- Human-readable and easy to back up.

Migration:

- User can copy the entire `data` folder to a new computer and continue.
- Future version can add explicit export/import commands.

Data should include:

- User profile.
- Settings.
- Hydration records.
- Fruit inventory.
- Garden state.
- Pet state.
- Daily tips and weekly summaries.

## MVP Scope

The first functional version should include:

- First-run onboarding.
- Automatic daily goal calculation.
- Editable settings.
- Pixel garden main screen.
- Quick water logging.
- Manual/backdated water logging.
- Daily progress display.
- Plant growth states.
- Goal-reached fruit creation.
- Expiring fruit basket.
- Feed pet from fruit basket.
- Pet mood messages.
- Focus/rest timer.
- Local JSON persistence.

## Later Enhancements

- Real weather integration.
- macOS native notifications.
- Menu bar mini mode.
- More detailed pixel animations.
- Multiple pet types.
- Weekly report screen with charts.
- Achievement system and unlock gallery.
- Data export/import UI.
- Packaging as a macOS app.
