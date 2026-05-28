from __future__ import annotations

import tkinter as tk
from datetime import datetime
from tkinter import messagebox, ttk

from .core import (
    ACTIVITY_BONUS_ML,
    QUICK_AMOUNTS,
    add_water_record,
    complete_onboarding,
    create_profile,
    daily_tip,
    daily_total_ml,
    expire_fruits,
    feed_pet,
    next_timer_preset,
    plant_stage,
    progress_ratio,
    today_key,
    weekly_summary,
)
from .storage import data_location, load_state, save_state


THEME = {
    "sky": "#9fd8ff",
    "sun": "#ffd76a",
    "cloud": "#f2fbff",
    "grass": "#61b85a",
    "grass_dark": "#3e8f45",
    "soil": "#8b5a35",
    "wood": "#9b6a3c",
    "water": "#3e9bff",
    "leaf": "#2e9f4f",
    "leaf_light": "#6edb73",
    "flower": "#ff7ab6",
    "fruit": "#ffcf4d",
    "pet": "#d28b54",
    "pet_dark": "#8a5736",
    "outline": "#263238",
    "panel": "#f5f0dc",
    "panel_dark": "#ded0a0",
    "ink": "#25313b",
}


class HydroPalApp(tk.Tk):
    def __init__(self) -> None:
        super().__init__()
        self.title("HydroPal")
        self.geometry("1040x720")
        self.minsize(980, 660)
        self.configure(bg=THEME["panel"])

        self.state_data = expire_fruits(load_state())
        save_state(self.state_data)

        self.timer_running = False
        self.timer_mode = "focus"
        self.timer_seconds = int(self.state_data["settings"]["focus_minutes"]) * 60

        self.style = ttk.Style()
        self.style.theme_use("clam")
        self._configure_style()

        self.container = tk.Frame(self, bg=THEME["panel"])
        self.container.pack(fill="both", expand=True)

        if self.state_data.get("profile"):
            self.show_dashboard()
        else:
            self.show_onboarding()
        self.after(50, self._first_paint)

    def _configure_style(self) -> None:
        self.style.configure("App.TFrame", background=THEME["panel"])
        self.style.configure("Panel.TFrame", background=THEME["panel"])
        self.style.configure("Title.TLabel", background=THEME["panel"], foreground=THEME["ink"], font=("Monaco", 22, "bold"))
        self.style.configure("Body.TLabel", background=THEME["panel"], foreground=THEME["ink"], font=("Monaco", 12))
        self.style.configure("Small.TLabel", background=THEME["panel"], foreground=THEME["ink"], font=("Monaco", 10))
        self.style.configure("Pixel.TButton", font=("Monaco", 11, "bold"), padding=(10, 7))
        self.style.configure("Small.TButton", font=("Monaco", 9, "bold"), padding=(7, 5))
        self.style.configure("TEntry", font=("Monaco", 11), padding=5)
        self.style.configure("TCombobox", font=("Monaco", 11), padding=5)

    def clear(self) -> None:
        for child in self.container.winfo_children():
            child.destroy()

    def _first_paint(self) -> None:
        self.update_idletasks()
        if self.state_data.get("profile"):
            self.refresh_dashboard()

    def show_onboarding(self) -> None:
        self.clear()
        frame = tk.Frame(self.container, padx=36, pady=36, bg=THEME["panel"])
        frame.pack(fill="both", expand=True)

        tk.Label(
            frame,
            text="HydroPal Setup",
            bg=THEME["panel"],
            fg=THEME["ink"],
            font=("Monaco", 22, "bold"),
        ).pack(anchor="w")
        tk.Label(
            frame,
            text="Tell your garden companion how to care for you.",
            bg=THEME["panel"],
            fg=THEME["ink"],
            font=("Monaco", 12),
        ).pack(anchor="w", pady=(4, 28))

        form = tk.Frame(frame, bg=THEME["panel"])
        form.pack(anchor="w", fill="x")

        self.onboarding_vars = {
            "nickname": tk.StringVar(value="Danson"),
            "age": tk.StringVar(value="25"),
            "height": tk.StringVar(value="175"),
            "weight": tk.StringVar(value="70"),
            "activity": tk.StringVar(value="Normal"),
        }

        fields = [
            ("Nickname", "nickname"),
            ("Age", "age"),
            ("Height (cm)", "height"),
            ("Weight (kg)", "weight"),
        ]
        for row, (label, key) in enumerate(fields):
            tk.Label(
                form,
                text=label,
                bg=THEME["panel"],
                fg=THEME["ink"],
                font=("Monaco", 12),
            ).grid(row=row, column=0, sticky="w", pady=8, padx=(0, 12))
            ttk.Entry(form, textvariable=self.onboarding_vars[key], width=24).grid(row=row, column=1, sticky="w", pady=8)

        tk.Label(
            form,
            text="Activity",
            bg=THEME["panel"],
            fg=THEME["ink"],
            font=("Monaco", 12),
        ).grid(row=4, column=0, sticky="w", pady=8, padx=(0, 12))
        activity = ttk.Combobox(
            form,
            textvariable=self.onboarding_vars["activity"],
            values=list(ACTIVITY_BONUS_ML.keys()),
            width=22,
            state="readonly",
        )
        activity.grid(row=4, column=1, sticky="w", pady=8)

        tk.Button(
            frame,
            text="Create Garden",
            command=self.finish_onboarding,
            bg=THEME["panel_dark"],
            fg=THEME["ink"],
            activebackground=THEME["fruit"],
            font=("Monaco", 12, "bold"),
            padx=12,
            pady=8,
            relief="ridge",
            bd=3,
        ).pack(anchor="w", pady=28)

        note = (
            "Your suggested daily goal is estimated from weight and activity. "
            "You can edit it later in Settings."
        )
        tk.Label(
            frame,
            text=note,
            wraplength=620,
            justify="left",
            bg=THEME["panel"],
            fg=THEME["ink"],
            font=("Monaco", 10),
        ).pack(anchor="w")

    def finish_onboarding(self) -> None:
        try:
            profile = create_profile(
                nickname=self.onboarding_vars["nickname"].get(),
                age=int(self.onboarding_vars["age"].get()),
                height_cm=float(self.onboarding_vars["height"].get()),
                weight_kg=float(self.onboarding_vars["weight"].get()),
                activity_level=self.onboarding_vars["activity"].get(),
            )
        except ValueError:
            messagebox.showerror("HydroPal", "Please enter valid numbers for age, height, and weight.")
            return

        self.state_data = complete_onboarding(self.state_data, profile)
        self.state_data, _ = daily_tip(self.state_data)
        save_state(self.state_data)
        self.show_dashboard()

    def show_dashboard(self) -> None:
        self.clear()
        self.state_data = expire_fruits(self.state_data)
        save_state(self.state_data)

        root = ttk.Frame(self.container, padding=16, style="App.TFrame")
        root.pack(fill="both", expand=True)
        root.columnconfigure(0, weight=1)
        root.columnconfigure(1, weight=0)
        root.rowconfigure(0, weight=1)

        left = ttk.Frame(root, style="App.TFrame")
        left.grid(row=0, column=0, sticky="nsew", padx=(0, 14))
        left.rowconfigure(1, weight=1)
        left.columnconfigure(0, weight=1)

        header = ttk.Frame(left, style="App.TFrame")
        header.grid(row=0, column=0, sticky="ew", pady=(0, 10))
        ttk.Label(header, text="HydroPal Garden", style="Title.TLabel").pack(side="left")
        self.status_label = ttk.Label(header, text="", style="Body.TLabel")
        self.status_label.pack(side="right")

        self.canvas = tk.Canvas(left, width=660, height=520, bg=THEME["sky"], highlightthickness=0)
        self.canvas.grid(row=1, column=0, sticky="nsew")
        self.canvas.bind("<Button-1>", self.handle_canvas_click)

        right = ttk.Frame(root, width=310, padding=14, style="Panel.TFrame")
        right.grid(row=0, column=1, sticky="ns")
        right.grid_propagate(False)

        self.message_label = ttk.Label(right, text="", wraplength=276, style="Body.TLabel")
        self.message_label.pack(anchor="w", pady=(0, 14))

        self.progress_label = ttk.Label(right, text="", style="Body.TLabel")
        self.progress_label.pack(anchor="w", pady=(0, 8))

        self.progress = ttk.Progressbar(right, length=276, maximum=100)
        self.progress.pack(anchor="w", pady=(0, 16))

        ttk.Label(right, text="Quick Water", style="Body.TLabel").pack(anchor="w")
        quick = ttk.Frame(right, style="Panel.TFrame")
        quick.pack(anchor="w", fill="x", pady=(6, 12))
        for index, amount in enumerate(QUICK_AMOUNTS):
            ttk.Button(
                quick,
                text=f"+{amount}",
                style="Small.TButton",
                command=lambda value=amount: self.log_water(value),
            ).grid(row=index // 3, column=index % 3, padx=3, pady=3, sticky="ew")

        manual = ttk.Frame(right, style="Panel.TFrame")
        manual.pack(fill="x", pady=(0, 16))
        self.manual_amount = tk.StringVar(value="250")
        self.manual_when = tk.StringVar(value=datetime.now().strftime("%Y-%m-%d %H:%M"))
        ttk.Label(manual, text="Amount ml", style="Small.TLabel").grid(row=0, column=0, sticky="w")
        ttk.Entry(manual, textvariable=self.manual_amount, width=11).grid(row=1, column=0, padx=(0, 8), pady=(3, 8))
        ttk.Label(manual, text="Time", style="Small.TLabel").grid(row=0, column=1, sticky="w")
        ttk.Entry(manual, textvariable=self.manual_when, width=18).grid(row=1, column=1, pady=(3, 8))
        ttk.Button(manual, text="Add Record", style="Pixel.TButton", command=self.log_manual_water).grid(row=2, column=0, columnspan=2, sticky="ew")

        ttk.Label(right, text="Pet & Garden", style="Body.TLabel").pack(anchor="w")
        ttk.Button(right, text="Feed Pet From Basket", style="Pixel.TButton", command=self.feed_pet_action).pack(fill="x", pady=(6, 6))
        ttk.Button(right, text="Daily Tip", style="Pixel.TButton", command=self.show_daily_tip).pack(fill="x", pady=6)
        ttk.Button(right, text="Weekly Summary", style="Pixel.TButton", command=self.show_weekly_summary).pack(fill="x", pady=6)
        ttk.Button(right, text="Settings", style="Pixel.TButton", command=self.show_settings).pack(fill="x", pady=6)

        ttk.Label(right, text="Focus Timer", style="Body.TLabel").pack(anchor="w", pady=(18, 6))
        self.timer_label = ttk.Label(right, text="", style="Title.TLabel")
        self.timer_label.pack(anchor="w")
        timer_buttons = ttk.Frame(right, style="Panel.TFrame")
        timer_buttons.pack(fill="x", pady=(8, 0))
        ttk.Button(timer_buttons, text="Start", style="Small.TButton", command=self.start_timer).grid(row=0, column=0, padx=3)
        ttk.Button(timer_buttons, text="Pause", style="Small.TButton", command=self.pause_timer).grid(row=0, column=1, padx=3)
        ttk.Button(timer_buttons, text="Reset", style="Small.TButton", command=self.reset_timer).grid(row=0, column=2, padx=3)

        self.refresh_dashboard()
        self.tick_timer()

    def refresh_dashboard(self) -> None:
        if not hasattr(self, "canvas"):
            return
        total = daily_total_ml(self.state_data)
        goal = int(self.state_data["settings"]["daily_goal_ml"])
        ratio = progress_ratio(self.state_data)
        self.status_label.configure(text=f"{today_key()}  {total}/{goal} ml")
        self.progress_label.configure(text=f"Hydration: {total} / {goal} ml")
        self.progress.configure(value=min(100, ratio * 100))
        self.message_label.configure(text=self.state_data["pet"]["last_message"])
        self.draw_garden()

    def draw_garden(self) -> None:
        c = self.canvas
        c.delete("all")
        width = max(c.winfo_width(), 660)
        height = max(c.winfo_height(), 520)
        ground_y = int(height * 0.67)

        c.create_rectangle(0, 0, width, ground_y, fill=THEME["sky"], outline="")
        c.create_rectangle(0, ground_y, width, height, fill=THEME["grass"], outline="")

        self.pixel_rect(46, 40, 96, 90, THEME["sun"])
        self.pixel_rect(60, 28, 82, 104, THEME["sun"])
        self.pixel_rect(32, 54, 110, 76, THEME["sun"])
        self.draw_cloud(width - 220, 58)
        self.draw_cloud(width - 365, 108)

        for x in range(0, width, 32):
            color = THEME["grass_dark"] if (x // 32) % 2 else THEME["grass"]
            c.create_rectangle(x, ground_y, x + 18, ground_y + 12, fill=color, outline="")

        self.draw_table(80, ground_y - 92)
        self.draw_pet_house(width - 220, ground_y - 90)
        self.draw_ball(width - 120, ground_y + 48)
        self.draw_basket(width - 330, ground_y + 36)
        self.draw_plant(width // 2 - 40, ground_y - 20)
        self.draw_pet(width - 220, ground_y + 58)

        hint = "Click the cup or kettle to add water"
        c.create_text(24, height - 22, anchor="w", text=hint, fill=THEME["outline"], font=("Monaco", 12, "bold"))

    def pixel_rect(self, x1: int, y1: int, x2: int, y2: int, fill: str, outline: str | None = None) -> None:
        self.canvas.create_rectangle(x1, y1, x2, y2, fill=fill, outline=outline or fill)

    def draw_cloud(self, x: int, y: int) -> None:
        for dx, dy, w, h in [(0, 18, 62, 24), (28, 0, 52, 42), (70, 16, 64, 26)]:
            self.pixel_rect(x + dx, y + dy, x + dx + w, y + dy + h, THEME["cloud"])

    def draw_table(self, x: int, y: int) -> None:
        self.pixel_rect(x, y + 44, x + 132, y + 62, THEME["wood"], THEME["outline"])
        self.pixel_rect(x + 16, y + 62, x + 32, y + 124, THEME["wood"], THEME["outline"])
        self.pixel_rect(x + 100, y + 62, x + 116, y + 124, THEME["wood"], THEME["outline"])
        self.pixel_rect(x + 22, y + 12, x + 48, y + 42, THEME["water"], THEME["outline"])
        self.pixel_rect(x + 28, y + 4, x + 42, y + 12, THEME["cloud"], THEME["outline"])
        self.pixel_rect(x + 74, y + 6, x + 114, y + 42, "#c9d2d6", THEME["outline"])
        self.pixel_rect(x + 104, y + 18, x + 128, y + 34, "#c9d2d6", THEME["outline"])

    def draw_pet_house(self, x: int, y: int) -> None:
        self.pixel_rect(x, y + 42, x + 118, y + 118, "#c06d43", THEME["outline"])
        self.pixel_rect(x + 18, y + 70, x + 58, y + 118, "#4a2f28", THEME["outline"])
        self.canvas.create_polygon(
            x - 12,
            y + 44,
            x + 58,
            y,
            x + 130,
            y + 44,
            fill="#8e3f35",
            outline=THEME["outline"],
        )

    def draw_ball(self, x: int, y: int) -> None:
        self.pixel_rect(x, y, x + 32, y + 32, "#ef5350", THEME["outline"])
        self.pixel_rect(x + 10, y, x + 20, y + 32, "#fdd835")

    def draw_basket(self, x: int, y: int) -> None:
        count = len(self.state_data["fruit_inventory"])
        self.pixel_rect(x, y, x + 92, y + 52, "#b77a42", THEME["outline"])
        self.pixel_rect(x + 10, y - 14, x + 82, y + 6, "#d39b5a", THEME["outline"])
        for index in range(min(count, 6)):
            fx = x + 14 + (index % 3) * 22
            fy = y + 12 + (index // 3) * 18
            self.pixel_rect(fx, fy, fx + 14, fy + 14, THEME["fruit"], THEME["outline"])
        self.canvas.create_text(x + 46, y + 70, text=f"{count} fruit", fill=THEME["outline"], font=("Monaco", 10, "bold"))

    def draw_plant(self, x: int, y: int) -> None:
        stage = plant_stage(self.state_data)
        self.pixel_rect(x - 30, y + 58, x + 70, y + 82, THEME["soil"], THEME["outline"])
        self.pixel_rect(x - 18, y + 82, x + 58, y + 104, "#7a4a2c", THEME["outline"])
        if stage == "seed":
            self.pixel_rect(x + 12, y + 46, x + 28, y + 58, "#6d4c41", THEME["outline"])
            return
        self.pixel_rect(x + 16, y + 6, x + 26, y + 58, THEME["leaf"], THEME["outline"])
        self.pixel_rect(x - 8, y + 24, x + 18, y + 40, THEME["leaf_light"], THEME["outline"])
        self.pixel_rect(x + 24, y + 14, x + 54, y + 30, THEME["leaf_light"], THEME["outline"])
        if stage in {"grow", "flower", "fruit"}:
            self.pixel_rect(x + 10, y - 24, x + 32, y + 8, THEME["leaf"], THEME["outline"])
            self.pixel_rect(x - 20, y - 4, x + 8, y + 14, THEME["leaf_light"], THEME["outline"])
            self.pixel_rect(x + 32, y - 10, x + 64, y + 8, THEME["leaf_light"], THEME["outline"])
        if stage in {"flower", "fruit"}:
            self.pixel_rect(x + 6, y - 44, x + 36, y - 16, THEME["flower"], THEME["outline"])
            self.pixel_rect(x + 16, y - 34, x + 26, y - 24, THEME["fruit"], THEME["outline"])
        if stage == "fruit":
            self.pixel_rect(x - 8, y - 2, x + 8, y + 14, THEME["fruit"], THEME["outline"])
            self.pixel_rect(x + 44, y - 2, x + 60, y + 14, THEME["fruit"], THEME["outline"])

    def draw_pet(self, x: int, y: int) -> None:
        level = int(self.state_data["pet"]["level"])
        size = min(14 + level * 2, 30)
        self.pixel_rect(x, y - size, x + 74, y + 26, THEME["pet"], THEME["outline"])
        self.pixel_rect(x + 48, y - size - 38, x + 104, y + 10, THEME["pet"], THEME["outline"])
        self.pixel_rect(x + 56, y - size - 54, x + 72, y - size - 34, THEME["pet_dark"], THEME["outline"])
        self.pixel_rect(x + 88, y - size - 54, x + 104, y - size - 34, THEME["pet_dark"], THEME["outline"])
        self.pixel_rect(x + 86, y - size - 18, x + 94, y - size - 10, THEME["outline"])
        self.pixel_rect(x + 18, y + 26, x + 32, y + 48, THEME["pet_dark"], THEME["outline"])
        self.pixel_rect(x + 56, y + 26, x + 70, y + 48, THEME["pet_dark"], THEME["outline"])
        self.pixel_rect(x - 22, y - size - 4, x, y + 10, THEME["pet_dark"], THEME["outline"])
        self.canvas.create_text(x + 50, y + 68, text=f"Lv {level}", fill=THEME["outline"], font=("Monaco", 10, "bold"))

    def handle_canvas_click(self, event: tk.Event) -> None:
        if 90 <= event.x <= 210 and 235 <= event.y <= 365:
            self.log_water(250)

    def log_water(self, amount: int) -> None:
        self.state_data = add_water_record(self.state_data, amount)
        save_state(self.state_data)
        self.refresh_dashboard()

    def log_manual_water(self) -> None:
        try:
            amount = int(self.manual_amount.get())
            when = datetime.strptime(self.manual_when.get(), "%Y-%m-%d %H:%M")
            self.state_data = add_water_record(self.state_data, amount, when)
        except ValueError:
            messagebox.showerror("HydroPal", "Use a positive amount and time like 2026-05-28 15:30.")
            return
        save_state(self.state_data)
        self.refresh_dashboard()

    def feed_pet_action(self) -> None:
        before = len(self.state_data["fruit_inventory"])
        self.state_data = feed_pet(self.state_data)
        after = len(self.state_data["fruit_inventory"])
        save_state(self.state_data)
        self.refresh_dashboard()
        if before == after:
            messagebox.showinfo("HydroPal", self.state_data["pet"]["last_message"])

    def show_daily_tip(self) -> None:
        self.state_data, tip = daily_tip(self.state_data)
        save_state(self.state_data)
        self.refresh_dashboard()
        messagebox.showinfo("Daily Tip", tip)

    def show_weekly_summary(self) -> None:
        messagebox.showinfo("Weekly Summary", weekly_summary(self.state_data))

    def show_settings(self) -> None:
        win = tk.Toplevel(self)
        win.title("HydroPal Settings")
        win.configure(bg=THEME["panel"])
        win.resizable(False, False)
        frame = ttk.Frame(win, padding=18, style="Panel.TFrame")
        frame.pack(fill="both", expand=True)

        goal_var = tk.StringVar(value=str(self.state_data["settings"]["daily_goal_ml"]))
        focus_var = tk.StringVar(value=str(self.state_data["settings"]["focus_minutes"]))
        rest_var = tk.StringVar(value=str(self.state_data["settings"]["rest_minutes"]))
        pet_name_var = tk.StringVar(value=str(self.state_data["pet"]["name"]))

        fields = [
            ("Daily goal ml", goal_var),
            ("Focus minutes", focus_var),
            ("Rest minutes", rest_var),
            ("Pet name", pet_name_var),
        ]
        for row, (label, var) in enumerate(fields):
            ttk.Label(frame, text=label, style="Body.TLabel").grid(row=row, column=0, sticky="w", pady=7, padx=(0, 12))
            ttk.Entry(frame, textvariable=var, width=18).grid(row=row, column=1, sticky="w", pady=7)

        ttk.Label(frame, text=f"Data: {data_location()}", wraplength=360, style="Small.TLabel").grid(row=4, column=0, columnspan=2, sticky="w", pady=(12, 8))

        def save_settings() -> None:
            try:
                self.state_data["settings"]["daily_goal_ml"] = int(goal_var.get())
                self.state_data["settings"]["focus_minutes"] = int(focus_var.get())
                self.state_data["settings"]["rest_minutes"] = int(rest_var.get())
                self.state_data["pet"]["name"] = pet_name_var.get().strip() or "Pal"
            except ValueError:
                messagebox.showerror("HydroPal", "Goal and timer values must be numbers.")
                return
            save_state(self.state_data)
            self.reset_timer()
            self.refresh_dashboard()
            win.destroy()

        ttk.Button(frame, text="Save", style="Pixel.TButton", command=save_settings).grid(row=5, column=0, columnspan=2, sticky="ew", pady=(8, 0))

    def start_timer(self) -> None:
        self.timer_running = True

    def pause_timer(self) -> None:
        self.timer_running = False

    def reset_timer(self) -> None:
        self.timer_running = False
        self.timer_mode = "focus"
        self.timer_seconds = int(self.state_data["settings"]["focus_minutes"]) * 60
        self.update_timer_label()

    def tick_timer(self) -> None:
        if hasattr(self, "timer_label"):
            if self.timer_running:
                self.timer_seconds -= 1
                if self.timer_seconds <= 0:
                    preset = next_timer_preset(self.timer_mode, self.state_data)
                    self.timer_mode = preset.mode
                    self.timer_seconds = preset.minutes * 60
                    self.state_data["pet"]["mood"] = "playful" if preset.mode == "rest" else "focused"
                    self.state_data["pet"]["last_message"] = (
                        "Time to stand up and rest." if preset.mode == "rest" else "Ready for another calm focus block."
                    )
                    save_state(self.state_data)
                    self.refresh_dashboard()
                    messagebox.showinfo("HydroPal Timer", self.state_data["pet"]["last_message"])
            self.update_timer_label()
            self.after(1000, self.tick_timer)

    def update_timer_label(self) -> None:
        minutes, seconds = divmod(max(0, self.timer_seconds), 60)
        self.timer_label.configure(text=f"{self.timer_mode.upper()} {minutes:02d}:{seconds:02d}")


def main() -> None:
    app = HydroPalApp()
    app.mainloop()
