from __future__ import annotations

import random
from copy import deepcopy
from dataclasses import dataclass
from datetime import datetime, timedelta
from uuid import uuid4


ACTIVITY_BONUS_ML = {
    "Low": 0,
    "Normal": 250,
    "Active": 500,
    "Very active": 750,
}

QUICK_AMOUNTS = [100, 150, 200, 250, 500]
FRUIT_EXPIRY_HOURS = 72
MIN_DAILY_GOAL_ML = 500
MAX_DAILY_GOAL_ML = 4000


def now_iso() -> str:
    return datetime.now().replace(microsecond=0).isoformat()


def parse_dt(value: str) -> datetime:
    return datetime.fromisoformat(value)


def today_key(now: datetime | None = None) -> str:
    return (now or datetime.now()).date().isoformat()


def calculate_daily_goal(weight_kg: float, activity_level: str) -> int:
    base = int(round(weight_kg * 35))
    target = base + ACTIVITY_BONUS_ML.get(activity_level, 250)
    return max(1200, min(MAX_DAILY_GOAL_ML, target))


def validate_daily_goal(amount_ml: int) -> int:
    if amount_ml < MIN_DAILY_GOAL_ML:
        raise ValueError(f"Daily goal should be at least {MIN_DAILY_GOAL_ML} ml.")
    if amount_ml > MAX_DAILY_GOAL_ML:
        raise ValueError(
            f"Daily goal should not be above {MAX_DAILY_GOAL_ML} ml without a specific reason."
        )
    return amount_ml


def reset_records_for_date(state: dict, date_key: str | None = None) -> dict:
    key = date_key or today_key()
    next_state = deepcopy(state)
    next_state["hydration_records"] = [
        record
        for record in next_state["hydration_records"]
        if parse_dt(record["timestamp"]).date().isoformat() != key
    ]
    next_state["fruit_inventory"] = [
        fruit
        for fruit in next_state["fruit_inventory"]
        if parse_dt(fruit["created_at"]).date().isoformat() != key
    ]
    next_state["fruit_awarded_dates"] = [
        awarded_key for awarded_key in next_state["fruit_awarded_dates"] if awarded_key != key
    ]
    next_state["fruit_awarded_milestones"].pop(key, None)
    next_state["pet"]["last_message"] = "Today's water records were reset."
    return next_state


def default_state() -> dict:
    return {
        "version": 1,
        "profile": None,
        "settings": {
            "daily_goal_ml": 2000,
            "quick_water_ml": 250,
            "focus_minutes": 25,
            "rest_minutes": 5,
            "rest_reminder_minutes": 25,
            "weather_mode": "Auto",
        },
        "hydration_records": [],
        "fruit_inventory": [],
        "fruit_awarded_dates": [],
        "fruit_awarded_milestones": {},
        "pet": {
            "kind": "dog",
            "name": "Pal",
            "level": 1,
            "xp": 0,
            "mood": "curious",
            "last_message": "Welcome to the garden.",
        },
        "garden": {
            "unlocks": ["starter_garden", "dog_house", "fruit_basket"],
        },
        "tips": {},
        "summaries": {},
    }


def ensure_state(raw: dict | None) -> dict:
    state = default_state()
    if isinstance(raw, dict):
        _deep_update(state, raw)
    return state


def _deep_update(base: dict, incoming: dict) -> None:
    for key, value in incoming.items():
        if isinstance(value, dict) and isinstance(base.get(key), dict):
            _deep_update(base[key], value)
        else:
            base[key] = value


def create_profile(
    nickname: str,
    age: int,
    height_cm: float,
    weight_kg: float,
    activity_level: str,
) -> dict:
    goal = calculate_daily_goal(weight_kg, activity_level)
    return {
        "nickname": nickname.strip() or "Friend",
        "age": age,
        "height_cm": height_cm,
        "weight_kg": weight_kg,
        "activity_level": activity_level,
        "created_at": now_iso(),
        "suggested_daily_goal_ml": goal,
    }


def complete_onboarding(state: dict, profile: dict) -> dict:
    next_state = deepcopy(state)
    next_state["profile"] = profile
    next_state["settings"]["daily_goal_ml"] = profile["suggested_daily_goal_ml"]
    nickname = profile["nickname"]
    next_state["pet"]["last_message"] = f"Hi {nickname}, I saved a sunny patch for you."
    return next_state


def add_water_record(state: dict, amount_ml: int, timestamp: datetime | None = None) -> dict:
    if amount_ml <= 0:
        raise ValueError("Water amount must be positive.")

    ts = (timestamp or datetime.now()).replace(microsecond=0)
    key = today_key(ts)
    goal = int(state["settings"]["daily_goal_ml"])
    current_total = daily_total_ml(state, key)
    if current_total + amount_ml > goal:
        remaining = max(0, goal - current_total)
        raise ValueError(
            f"This record would exceed today's goal of {goal} ml. You can add up to {remaining} ml today."
        )

    next_state = deepcopy(state)
    next_state["hydration_records"].append(
        {
            "id": uuid4().hex,
            "amount_ml": int(amount_ml),
            "timestamp": ts.isoformat(),
            "created_at": now_iso(),
        }
    )
    next_state = expire_fruits(next_state)
    fruit_count = len(next_state["fruit_inventory"])
    next_state = maybe_award_goal_fruit(next_state, ts)
    if len(next_state["fruit_inventory"]) == fruit_count:
        next_state["pet"]["last_message"] = hydration_message(next_state, ts)
    return next_state


def records_for_date(state: dict, date_key: str) -> list[dict]:
    return [
        record
        for record in state["hydration_records"]
        if parse_dt(record["timestamp"]).date().isoformat() == date_key
    ]


def daily_total_ml(state: dict, date_key: str | None = None) -> int:
    key = date_key or today_key()
    return sum(record["amount_ml"] for record in records_for_date(state, key))


def progress_ratio(state: dict, date_key: str | None = None) -> float:
    goal = max(1, int(state["settings"]["daily_goal_ml"]))
    return min(1.5, daily_total_ml(state, date_key) / goal)


def plant_stage(state: dict, date_key: str | None = None) -> str:
    ratio = progress_ratio(state, date_key)
    if ratio >= 1:
        return "fruit"
    if ratio >= 0.75:
        return "flower"
    if ratio >= 0.5:
        return "grow"
    if ratio >= 0.25:
        return "sprout"
    return "seed"


def maybe_award_goal_fruit(state: dict, timestamp: datetime | None = None) -> dict:
    ts = timestamp or datetime.now()
    key = today_key(ts)
    goal = int(state["settings"]["daily_goal_ml"])
    total = daily_total_ml(state, key)
    milestones = [25, 50, 75, 100]
    reached = [milestone for milestone in milestones if total >= goal * milestone / 100]
    if not reached:
        return state

    awarded = set(state.get("fruit_awarded_milestones", {}).get(key, []))
    if key in state.get("fruit_awarded_dates", []):
        awarded.add(100)
    new_milestones = [milestone for milestone in reached if milestone not in awarded]
    if not new_milestones:
        return state

    next_state = deepcopy(state)
    created = ts.replace(microsecond=0)
    expires = created + timedelta(hours=FRUIT_EXPIRY_HOURS)
    for milestone in new_milestones:
        next_state["fruit_inventory"].append(
            {
                "id": uuid4().hex,
                "kind": "sunberry",
                "milestone": milestone,
                "created_at": created.isoformat(),
                "expires_at": expires.isoformat(),
            }
        )
    day_awards = set(next_state["fruit_awarded_milestones"].get(key, []))
    day_awards.update(new_milestones)
    next_state["fruit_awarded_milestones"][key] = sorted(day_awards)
    if 100 in day_awards and key not in next_state["fruit_awarded_dates"]:
        next_state["fruit_awarded_dates"].append(key)
    fruit_word = "sunberries" if len(new_milestones) > 1 else "sunberry"
    next_state["pet"]["last_message"] = f"{len(new_milestones)} {fruit_word} grew in the basket."
    return next_state


def expire_fruits(state: dict, now: datetime | None = None) -> dict:
    current = now or datetime.now()
    next_state = deepcopy(state)
    next_state["fruit_inventory"] = [
        fruit
        for fruit in next_state["fruit_inventory"]
        if parse_dt(fruit["expires_at"]) > current
    ]
    return next_state


def feed_pet(state: dict, fruit_id: str | None = None) -> dict:
    next_state = expire_fruits(state)
    fruits = next_state["fruit_inventory"]
    if not fruits:
        next_state["pet"]["last_message"] = "The basket is empty, but I still like sitting with you."
        next_state["pet"]["mood"] = "patient"
        return next_state

    target_id = fruit_id or fruits[0]["id"]
    fruit = next((item for item in fruits if item["id"] == target_id), None)
    if fruit is None:
        return next_state

    next_state["fruit_inventory"] = [item for item in fruits if item["id"] != target_id]
    pet = next_state["pet"]
    pet["xp"] += 25
    while pet["xp"] >= pet["level"] * 100:
        pet["xp"] -= pet["level"] * 100
        pet["level"] += 1
    pet["mood"] = "happy"
    pet["last_message"] = "Crunch. That sunberry was perfect."
    return next_state


def hydration_message(state: dict, timestamp: datetime | None = None) -> str:
    profile = state.get("profile") or {}
    name = profile.get("nickname", "Friend")
    ratio = progress_ratio(state, today_key(timestamp))
    if ratio >= 1:
        return f"{name}, the plant is fruiting today."
    if ratio >= 0.75:
        return f"{name}, the garden is almost glowing."
    if ratio >= 0.5:
        return f"Nice sip, {name}. The leaves look stronger."
    if ratio >= 0.25:
        return f"{name}, the first sprout is awake."
    return f"Thanks, {name}. Tiny roots noticed that."


def daily_tip(state: dict, now: datetime | None = None) -> tuple[dict, str]:
    current = now or datetime.now()
    key = today_key(current)
    profile = state.get("profile") or {}
    name = profile.get("nickname", "Friend")
    openers = [
        f"{name},",
        "Psst,",
        "Tiny garden note:",
        "I checked the cup.",
        "One friendly reminder:",
    ]
    nudges = [
        "a few small sips count.",
        "your plant likes steady care.",
        "a short stretch can make the next focus block kinder.",
        "the garden feels brighter when you take care of yourself.",
        "you do not need a perfect day, just one gentle habit.",
        "your next sip can be small and still matter.",
    ]
    tip = f"{random.choice(openers)} {random.choice(nudges)}"
    next_state = deepcopy(state)
    next_state["tips"][key] = tip
    next_state["pet"]["last_message"] = tip
    return next_state, tip


def weekly_summary(state: dict, now: datetime | None = None) -> str:
    current = now or datetime.now()
    start = current.date() - timedelta(days=current.weekday())
    end = start + timedelta(days=6)
    goal = int(state["settings"]["daily_goal_ml"])
    lines = []
    completed = 0
    total = 0
    for offset in range(7):
        day = start + timedelta(days=offset)
        key = day.isoformat()
        amount = daily_total_ml(state, key)
        total += amount
        if amount >= goal:
            completed += 1
        lines.append(f"{key}: {amount} ml")
    return (
        f"Week: {start.isoformat()} to {end.isoformat()}\n"
        f"Goal days: {completed}/7\n"
        f"Total water: {total} ml\n\n"
        + "\n".join(lines)
    )


@dataclass(frozen=True)
class TimerPreset:
    mode: str
    minutes: int


def next_timer_preset(current_mode: str, state: dict) -> TimerPreset:
    if current_mode == "focus":
        return TimerPreset("rest", int(state["settings"]["rest_minutes"]))
    return TimerPreset("focus", int(state["settings"]["focus_minutes"]))
