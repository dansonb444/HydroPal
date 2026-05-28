from __future__ import annotations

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


def now_iso() -> str:
    return datetime.now().replace(microsecond=0).isoformat()


def parse_dt(value: str) -> datetime:
    return datetime.fromisoformat(value)


def today_key(now: datetime | None = None) -> str:
    return (now or datetime.now()).date().isoformat()


def calculate_daily_goal(weight_kg: float, activity_level: str) -> int:
    base = int(round(weight_kg * 35))
    target = base + ACTIVITY_BONUS_ML.get(activity_level, 250)
    return max(1200, min(4000, target))


def default_state() -> dict:
    return {
        "version": 1,
        "profile": None,
        "settings": {
            "daily_goal_ml": 2000,
            "focus_minutes": 25,
            "rest_minutes": 5,
            "rest_reminder_minutes": 25,
            "weather_mode": "Auto",
        },
        "hydration_records": [],
        "fruit_inventory": [],
        "fruit_awarded_dates": [],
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
    next_state = maybe_award_goal_fruit(next_state, ts)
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
    if daily_total_ml(state, key) < goal:
        return state
    if key in state["fruit_awarded_dates"]:
        return state

    next_state = deepcopy(state)
    created = ts.replace(microsecond=0)
    expires = created + timedelta(hours=FRUIT_EXPIRY_HOURS)
    next_state["fruit_inventory"].append(
        {
            "id": uuid4().hex,
            "kind": "sunberry",
            "created_at": created.isoformat(),
            "expires_at": expires.isoformat(),
        }
    )
    next_state["fruit_awarded_dates"].append(key)
    next_state["pet"]["last_message"] = "A sunberry grew in the basket."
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
    if key in state["tips"]:
        return state, state["tips"][key]

    tips = [
        "The garden feels bright today. A few small sips count.",
        "Clouds or sun, your little plant likes steady care.",
        "A short stretch can make the next focus block kinder.",
        "Your pet checked the cup and found room for water.",
        "Tiny habits grow best when they are easy to repeat.",
    ]
    index = current.toordinal() % len(tips)
    next_state = deepcopy(state)
    next_state["tips"][key] = tips[index]
    next_state["pet"]["last_message"] = tips[index]
    return next_state, tips[index]


def weekly_summary(state: dict, now: datetime | None = None) -> str:
    current = now or datetime.now()
    start = current.date() - timedelta(days=6)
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
        f"Weekly garden note\n"
        f"Goal days: {completed}/7\n"
        f"Total water: {total} ml\n"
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
