import unittest
from datetime import datetime, timedelta

from src.hydropal.core import (
    add_water_record,
    calculate_daily_goal,
    complete_onboarding,
    create_profile,
    daily_total_ml,
    default_state,
    ensure_state,
    expire_fruits,
    feed_pet,
    plant_stage,
    reset_records_for_date,
    validate_daily_goal,
    weekly_summary,
)


class CoreTests(unittest.TestCase):
    def test_calculate_daily_goal_uses_weight_and_activity(self):
        self.assertEqual(calculate_daily_goal(70, "Normal"), 2700)
        self.assertEqual(calculate_daily_goal(40, "Low"), 1400)
        self.assertEqual(calculate_daily_goal(140, "Very active"), 4000)

    def test_state_includes_quick_water_default_for_old_data(self):
        state = ensure_state({"settings": {"daily_goal_ml": 1800}})
        self.assertEqual(state["settings"]["daily_goal_ml"], 1800)
        self.assertEqual(state["settings"]["quick_water_ml"], 250)

    def test_water_records_update_total_and_stage(self):
        state = default_state()
        profile = create_profile("Danson", 25, 175, 70, "Low")
        state = complete_onboarding(state, profile)
        state["settings"]["daily_goal_ml"] = 1000

        when = datetime(2026, 5, 28, 9, 30)
        state = add_water_record(state, 250, when)
        state = add_water_record(state, 250, when + timedelta(hours=1))

        self.assertEqual(daily_total_ml(state, "2026-05-28"), 500)
        self.assertEqual(plant_stage(state, "2026-05-28"), "grow")

    def test_fruit_is_awarded_at_each_quarter_milestone(self):
        state = default_state()
        profile = create_profile("Danson", 25, 175, 70, "Low")
        state = complete_onboarding(state, profile)
        state["settings"]["daily_goal_ml"] = 1000

        when = datetime(2026, 5, 28, 9, 30)
        state = add_water_record(state, 250, when)
        state = add_water_record(state, 250, when + timedelta(hours=1))
        state = add_water_record(state, 500, when + timedelta(hours=2))

        self.assertEqual(len(state["fruit_inventory"]), 4)
        self.assertEqual(state["fruit_awarded_milestones"]["2026-05-28"], [25, 50, 75, 100])
        self.assertEqual(state["fruit_awarded_dates"], ["2026-05-28"])

    def test_water_records_cannot_exceed_daily_goal(self):
        state = default_state()
        profile = create_profile("Danson", 25, 175, 70, "Low")
        state = complete_onboarding(state, profile)
        state["settings"]["daily_goal_ml"] = 500

        when = datetime(2026, 5, 28, 9, 30)
        state = add_water_record(state, 300, when)

        with self.assertRaises(ValueError):
            add_water_record(state, 250, when + timedelta(hours=1))

        self.assertEqual(daily_total_ml(state, "2026-05-28"), 300)

    def test_expired_fruits_are_removed_and_pet_can_feed(self):
        state = default_state()
        profile = create_profile("Danson", 25, 175, 70, "Low")
        state = complete_onboarding(state, profile)
        state["settings"]["daily_goal_ml"] = 500

        when = datetime(2026, 5, 28, 9, 30)
        state = add_water_record(state, 500, when)
        self.assertEqual(len(state["fruit_inventory"]), 4)

        state = expire_fruits(state, when + timedelta(hours=73))
        self.assertEqual(len(state["fruit_inventory"]), 0)

        state = add_water_record(state, 500, when + timedelta(days=1))
        state = feed_pet(state)
        self.assertEqual(len(state["fruit_inventory"]), 3)
        self.assertEqual(state["pet"]["xp"], 25)
        self.assertEqual(state["pet"]["mood"], "happy")

    def test_daily_goal_validation_rejects_unrealistic_values(self):
        self.assertEqual(validate_daily_goal(3000), 3000)
        with self.assertRaises(ValueError):
            validate_daily_goal(499)
        with self.assertRaises(ValueError):
            validate_daily_goal(4001)

    def test_reset_records_for_date_clears_today_records_and_fruit(self):
        state = default_state()
        profile = create_profile("Danson", 25, 175, 70, "Low")
        state = complete_onboarding(state, profile)
        state["settings"]["daily_goal_ml"] = 500

        today = datetime(2026, 5, 28, 9, 30)
        yesterday = today - timedelta(days=1)
        state = add_water_record(state, 500, yesterday)
        state = add_water_record(state, 500, today)

        state = reset_records_for_date(state, "2026-05-28")

        self.assertEqual(daily_total_ml(state, "2026-05-28"), 0)
        self.assertEqual(daily_total_ml(state, "2026-05-27"), 500)
        self.assertEqual(len(state["fruit_inventory"]), 4)
        self.assertEqual(state["fruit_awarded_dates"], ["2026-05-27"])

    def test_weekly_summary_uses_calendar_week_monday_to_sunday(self):
        state = default_state()
        state["settings"]["daily_goal_ml"] = 1000

        summary = weekly_summary(state, datetime(2026, 5, 28, 12, 0))

        self.assertNotIn("Weekly garden note", summary)
        self.assertIn("Week: 2026-05-25 to 2026-05-31", summary)
        self.assertIn("Total water: 0 ml\n\n", summary)
        self.assertIn("2026-05-25: 0 ml", summary)
        self.assertIn("2026-05-31: 0 ml", summary)
        self.assertNotIn("2026-05-22", summary)


if __name__ == "__main__":
    unittest.main()
