import unittest
from datetime import datetime, timedelta

from src.hydropal.core import (
    add_water_record,
    calculate_daily_goal,
    complete_onboarding,
    create_profile,
    daily_total_ml,
    default_state,
    expire_fruits,
    feed_pet,
    plant_stage,
)


class CoreTests(unittest.TestCase):
    def test_calculate_daily_goal_uses_weight_and_activity(self):
        self.assertEqual(calculate_daily_goal(70, "Normal"), 2700)
        self.assertEqual(calculate_daily_goal(40, "Low"), 1400)
        self.assertEqual(calculate_daily_goal(140, "Very active"), 4000)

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

    def test_goal_awards_one_fruit_per_day(self):
        state = default_state()
        profile = create_profile("Danson", 25, 175, 70, "Low")
        state = complete_onboarding(state, profile)
        state["settings"]["daily_goal_ml"] = 500

        when = datetime(2026, 5, 28, 9, 30)
        state = add_water_record(state, 500, when)
        state = add_water_record(state, 200, when + timedelta(hours=2))

        self.assertEqual(len(state["fruit_inventory"]), 1)
        self.assertEqual(state["fruit_awarded_dates"], ["2026-05-28"])

    def test_expired_fruits_are_removed_and_pet_can_feed(self):
        state = default_state()
        profile = create_profile("Danson", 25, 175, 70, "Low")
        state = complete_onboarding(state, profile)
        state["settings"]["daily_goal_ml"] = 500

        when = datetime(2026, 5, 28, 9, 30)
        state = add_water_record(state, 500, when)
        self.assertEqual(len(state["fruit_inventory"]), 1)

        state = expire_fruits(state, when + timedelta(hours=73))
        self.assertEqual(len(state["fruit_inventory"]), 0)

        state = add_water_record(state, 500, when + timedelta(days=1))
        state = feed_pet(state)
        self.assertEqual(len(state["fruit_inventory"]), 0)
        self.assertEqual(state["pet"]["xp"], 25)
        self.assertEqual(state["pet"]["mood"], "happy")


if __name__ == "__main__":
    unittest.main()
