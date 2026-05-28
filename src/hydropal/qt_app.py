from __future__ import annotations

import sys
from datetime import datetime

from PySide6.QtCore import QPoint, QRect, QTimer, Qt
from PySide6.QtGui import QColor, QFont, QPainter, QPen
from PySide6.QtWidgets import (
    QApplication,
    QComboBox,
    QDialog,
    QFormLayout,
    QFrame,
    QGridLayout,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QMainWindow,
    QMessageBox,
    QPushButton,
    QProgressBar,
    QStackedWidget,
    QVBoxLayout,
    QWidget,
)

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
    "danger": "#b84b4b",
}


APP_STYLE = f"""
QMainWindow, QWidget {{
    background: {THEME["panel"]};
    color: {THEME["ink"]};
    font-family: Monaco, Menlo, monospace;
}}
QLabel#Title {{
    font-size: 26px;
    font-weight: 700;
}}
QLabel#SectionTitle {{
    font-size: 15px;
    font-weight: 700;
}}
QLabel#Message {{
    font-size: 14px;
    line-height: 1.35;
}}
QLineEdit, QComboBox {{
    background: #fffaf0;
    border: 2px solid {THEME["outline"]};
    border-radius: 4px;
    padding: 7px;
    font-size: 13px;
}}
QPushButton {{
    background: {THEME["panel_dark"]};
    border: 2px solid {THEME["outline"]};
    border-radius: 4px;
    padding: 8px 10px;
    font-weight: 700;
}}
QPushButton:hover {{
    background: {THEME["fruit"]};
}}
QPushButton:pressed {{
    background: {THEME["sun"]};
}}
QProgressBar {{
    background: #fffaf0;
    border: 2px solid {THEME["outline"]};
    border-radius: 4px;
    height: 20px;
    text-align: center;
}}
QProgressBar::chunk {{
    background: {THEME["water"]};
}}
QFrame#SidePanel {{
    background: {THEME["panel"]};
    border-left: 3px solid {THEME["outline"]};
}}
"""


def color(name: str) -> QColor:
    return QColor(THEME[name])


class GardenCanvas(QWidget):
    def __init__(self, app: "HydroPalWindow") -> None:
        super().__init__()
        self.app = app
        self.setMinimumSize(640, 500)
        self.setMouseTracking(True)

    def mousePressEvent(self, event) -> None:
        if event.button() == Qt.LeftButton and QRect(80, 260, 150, 120).contains(event.position().toPoint()):
            self.app.log_water(250)

    def paintEvent(self, event) -> None:
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing, False)
        w = self.width()
        h = self.height()
        ground_y = int(h * 0.67)

        painter.fillRect(self.rect(), color("sky"))
        painter.fillRect(0, ground_y, w, h - ground_y, color("grass"))

        self.rect_px(painter, 46, 40, 96, 90, "sun")
        self.rect_px(painter, 60, 28, 82, 104, "sun")
        self.rect_px(painter, 32, 54, 110, 76, "sun")
        self.cloud(painter, w - 220, 58)
        self.cloud(painter, w - 365, 108)

        for x in range(0, w, 32):
            painter.fillRect(x, ground_y, 18, 12, color("grass_dark" if (x // 32) % 2 else "grass"))

        self.table(painter, 80, ground_y - 92)
        self.pet_house(painter, w - 220, ground_y - 90)
        self.ball(painter, w - 120, ground_y + 48)
        self.basket(painter, w - 330, ground_y + 36)
        self.plant(painter, w // 2 - 40, ground_y - 20)
        self.pet(painter, w - 220, ground_y + 58)

        painter.setPen(color("outline"))
        painter.setFont(QFont("Monaco", 12, QFont.Bold))
        painter.drawText(24, h - 24, "Click the cup or kettle to add 250 ml")

    def rect_px(self, painter: QPainter, x1: int, y1: int, x2: int, y2: int, fill: str, outline: bool = False) -> None:
        painter.fillRect(QRect(x1, y1, x2 - x1, y2 - y1), color(fill))
        if outline:
            painter.setPen(QPen(color("outline"), 2))
            painter.drawRect(QRect(x1, y1, x2 - x1, y2 - y1))

    def cloud(self, painter: QPainter, x: int, y: int) -> None:
        for dx, dy, rw, rh in [(0, 18, 62, 24), (28, 0, 52, 42), (70, 16, 64, 26)]:
            painter.fillRect(x + dx, y + dy, rw, rh, color("cloud"))

    def table(self, painter: QPainter, x: int, y: int) -> None:
        self.rect_px(painter, x, y + 44, x + 132, y + 62, "wood", True)
        self.rect_px(painter, x + 16, y + 62, x + 32, y + 124, "wood", True)
        self.rect_px(painter, x + 100, y + 62, x + 116, y + 124, "wood", True)
        self.rect_px(painter, x + 22, y + 12, x + 48, y + 42, "water", True)
        self.rect_px(painter, x + 28, y + 4, x + 42, y + 12, "cloud", True)
        painter.fillRect(x + 74, y + 6, 40, 36, QColor("#c9d2d6"))
        painter.fillRect(x + 104, y + 18, 24, 16, QColor("#c9d2d6"))
        painter.setPen(QPen(color("outline"), 2))
        painter.drawRect(QRect(x + 74, y + 6, 40, 36))
        painter.drawRect(QRect(x + 104, y + 18, 24, 16))

    def pet_house(self, painter: QPainter, x: int, y: int) -> None:
        self.rect_px(painter, x, y + 42, x + 118, y + 118, "wood", True)
        self.rect_px(painter, x + 18, y + 70, x + 58, y + 118, "outline")
        painter.setBrush(QColor("#8e3f35"))
        painter.setPen(QPen(color("outline"), 2))
        painter.drawPolygon([QPoint(x - 12, y + 44), QPoint(x + 58, y), QPoint(x + 130, y + 44)])

    def ball(self, painter: QPainter, x: int, y: int) -> None:
        painter.fillRect(x, y, 32, 32, QColor("#ef5350"))
        painter.fillRect(x + 10, y, 10, 32, QColor("#fdd835"))
        painter.setPen(QPen(color("outline"), 2))
        painter.drawRect(x, y, 32, 32)

    def basket(self, painter: QPainter, x: int, y: int) -> None:
        count = len(self.app.state_data["fruit_inventory"])
        painter.fillRect(x, y, 92, 52, QColor("#b77a42"))
        painter.fillRect(x + 10, y - 14, 72, 20, QColor("#d39b5a"))
        painter.setPen(QPen(color("outline"), 2))
        painter.drawRect(x, y, 92, 52)
        painter.drawRect(x + 10, y - 14, 72, 20)
        for index in range(min(count, 6)):
            fx = x + 14 + (index % 3) * 22
            fy = y + 12 + (index // 3) * 18
            self.rect_px(painter, fx, fy, fx + 14, fy + 14, "fruit", True)
        painter.setFont(QFont("Monaco", 10, QFont.Bold))
        painter.drawText(QRect(x, y + 58, 92, 22), Qt.AlignCenter, f"{count} fruit")

    def plant(self, painter: QPainter, x: int, y: int) -> None:
        stage = plant_stage(self.app.state_data)
        self.rect_px(painter, x - 30, y + 58, x + 70, y + 82, "soil", True)
        painter.fillRect(x - 18, y + 82, 76, 22, QColor("#7a4a2c"))
        if stage == "seed":
            self.rect_px(painter, x + 12, y + 46, x + 28, y + 58, "soil", True)
            return
        self.rect_px(painter, x + 16, y + 6, x + 26, y + 58, "leaf", True)
        self.rect_px(painter, x - 8, y + 24, x + 18, y + 40, "leaf_light", True)
        self.rect_px(painter, x + 24, y + 14, x + 54, y + 30, "leaf_light", True)
        if stage in {"grow", "flower", "fruit"}:
            self.rect_px(painter, x + 10, y - 24, x + 32, y + 8, "leaf", True)
            self.rect_px(painter, x - 20, y - 4, x + 8, y + 14, "leaf_light", True)
            self.rect_px(painter, x + 32, y - 10, x + 64, y + 8, "leaf_light", True)
        if stage in {"flower", "fruit"}:
            self.rect_px(painter, x + 6, y - 44, x + 36, y - 16, "flower", True)
            self.rect_px(painter, x + 16, y - 34, x + 26, y - 24, "fruit", True)
        if stage == "fruit":
            self.rect_px(painter, x - 8, y - 2, x + 8, y + 14, "fruit", True)
            self.rect_px(painter, x + 44, y - 2, x + 60, y + 14, "fruit", True)

    def pet(self, painter: QPainter, x: int, y: int) -> None:
        level = int(self.app.state_data["pet"]["level"])
        size = min(14 + level * 2, 30)
        self.rect_px(painter, x, y - size, x + 74, y + 26, "pet", True)
        self.rect_px(painter, x + 48, y - size - 38, x + 104, y + 10, "pet", True)
        self.rect_px(painter, x + 56, y - size - 54, x + 72, y - size - 34, "pet_dark", True)
        self.rect_px(painter, x + 88, y - size - 54, x + 104, y - size - 34, "pet_dark", True)
        self.rect_px(painter, x + 86, y - size - 18, x + 94, y - size - 10, "outline")
        self.rect_px(painter, x + 18, y + 26, x + 32, y + 48, "pet_dark", True)
        self.rect_px(painter, x + 56, y + 26, x + 70, y + 48, "pet_dark", True)
        self.rect_px(painter, x - 22, y - size - 4, x, y + 10, "pet_dark", True)
        painter.setPen(color("outline"))
        painter.setFont(QFont("Monaco", 10, QFont.Bold))
        painter.drawText(QRect(x, y + 54, 104, 24), Qt.AlignCenter, f"Lv {level}")


class HydroPalWindow(QMainWindow):
    def __init__(self) -> None:
        super().__init__()
        self.setWindowTitle("HydroPal")
        self.resize(1080, 720)
        self.setMinimumSize(980, 660)

        self.state_data = expire_fruits(load_state())
        save_state(self.state_data)

        self.timer_running = False
        self.timer_mode = "focus"
        self.timer_seconds = int(self.state_data["settings"]["focus_minutes"]) * 60

        self.stack = QStackedWidget()
        self.setCentralWidget(self.stack)
        self.show_onboarding() if not self.state_data.get("profile") else self.show_dashboard()

        self.clock = QTimer(self)
        self.clock.timeout.connect(self.tick_timer)
        self.clock.start(1000)

    def show_onboarding(self) -> None:
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setContentsMargins(42, 42, 42, 42)
        layout.setSpacing(16)

        title = QLabel("HydroPal Setup")
        title.setObjectName("Title")
        layout.addWidget(title)
        layout.addWidget(QLabel("Tell your garden companion how to care for you."))

        form = QFormLayout()
        form.setLabelAlignment(Qt.AlignLeft)
        self.nickname_input = QLineEdit("Danson")
        self.age_input = QLineEdit("25")
        self.height_input = QLineEdit("175")
        self.weight_input = QLineEdit("70")
        self.activity_input = QComboBox()
        self.activity_input.addItems(list(ACTIVITY_BONUS_ML.keys()))
        self.activity_input.setCurrentText("Normal")
        form.addRow("Nickname", self.nickname_input)
        form.addRow("Age", self.age_input)
        form.addRow("Height (cm)", self.height_input)
        form.addRow("Weight (kg)", self.weight_input)
        form.addRow("Activity", self.activity_input)
        layout.addLayout(form)

        create_button = QPushButton("Create Garden")
        create_button.clicked.connect(self.finish_onboarding)
        layout.addWidget(create_button, alignment=Qt.AlignLeft)
        layout.addWidget(QLabel("Your daily goal is estimated from weight and activity. You can edit it later in Settings."))
        layout.addStretch()

        self.stack.addWidget(page)
        self.stack.setCurrentWidget(page)

    def finish_onboarding(self) -> None:
        try:
            profile = create_profile(
                nickname=self.nickname_input.text(),
                age=int(self.age_input.text()),
                height_cm=float(self.height_input.text()),
                weight_kg=float(self.weight_input.text()),
                activity_level=self.activity_input.currentText(),
            )
        except ValueError:
            QMessageBox.warning(self, "HydroPal", "Please enter valid numbers for age, height, and weight.")
            return
        self.state_data = complete_onboarding(self.state_data, profile)
        self.state_data, _ = daily_tip(self.state_data)
        save_state(self.state_data)
        self.show_dashboard()

    def show_dashboard(self) -> None:
        page = QWidget()
        root = QHBoxLayout(page)
        root.setContentsMargins(16, 16, 16, 16)
        root.setSpacing(14)

        left = QVBoxLayout()
        header = QHBoxLayout()
        title = QLabel("HydroPal Garden")
        title.setObjectName("Title")
        self.status_label = QLabel("")
        header.addWidget(title)
        header.addStretch()
        header.addWidget(self.status_label)
        left.addLayout(header)
        self.canvas = GardenCanvas(self)
        left.addWidget(self.canvas, stretch=1)
        root.addLayout(left, stretch=1)

        side = QFrame()
        side.setObjectName("SidePanel")
        side.setFixedWidth(330)
        panel = QVBoxLayout(side)
        panel.setContentsMargins(18, 12, 12, 12)
        panel.setSpacing(10)

        self.message_label = QLabel("")
        self.message_label.setObjectName("Message")
        self.message_label.setWordWrap(True)
        panel.addWidget(self.message_label)

        self.progress_label = QLabel("")
        panel.addWidget(self.progress_label)
        self.progress = QProgressBar()
        self.progress.setRange(0, 100)
        panel.addWidget(self.progress)

        panel.addWidget(self.section_label("Quick Water"))
        quick = QGridLayout()
        for index, amount in enumerate(QUICK_AMOUNTS):
            button = QPushButton(f"+{amount} ml")
            button.clicked.connect(lambda checked=False, value=amount: self.log_water(value))
            quick.addWidget(button, index // 3, index % 3)
        panel.addLayout(quick)

        panel.addWidget(self.section_label("Manual / Backdate"))
        self.manual_amount = QLineEdit("250")
        self.manual_when = QLineEdit(datetime.now().strftime("%Y-%m-%d %H:%M"))
        panel.addWidget(self.manual_amount)
        panel.addWidget(self.manual_when)
        add_button = QPushButton("Add Record")
        add_button.clicked.connect(self.log_manual_water)
        panel.addWidget(add_button)

        panel.addWidget(self.section_label("Pet & Garden"))
        feed_button = QPushButton("Feed Pet From Basket")
        feed_button.clicked.connect(self.feed_pet_action)
        panel.addWidget(feed_button)
        tip_button = QPushButton("Daily Tip")
        tip_button.clicked.connect(self.show_daily_tip)
        panel.addWidget(tip_button)
        summary_button = QPushButton("Weekly Summary")
        summary_button.clicked.connect(self.show_weekly_summary)
        panel.addWidget(summary_button)
        settings_button = QPushButton("Settings")
        settings_button.clicked.connect(self.show_settings)
        panel.addWidget(settings_button)

        panel.addWidget(self.section_label("Focus Timer"))
        self.timer_label = QLabel("")
        self.timer_label.setObjectName("Title")
        panel.addWidget(self.timer_label)
        timer_buttons = QHBoxLayout()
        for text, slot in [("Start", self.start_timer), ("Pause", self.pause_timer), ("Reset", self.reset_timer)]:
            button = QPushButton(text)
            button.clicked.connect(slot)
            timer_buttons.addWidget(button)
        panel.addLayout(timer_buttons)
        panel.addStretch()

        root.addWidget(side)
        self.stack.addWidget(page)
        self.stack.setCurrentWidget(page)
        self.refresh_dashboard()
        self.update_timer_label()

    def section_label(self, text: str) -> QLabel:
        label = QLabel(text)
        label.setObjectName("SectionTitle")
        return label

    def refresh_dashboard(self) -> None:
        if not hasattr(self, "progress"):
            return
        self.state_data = expire_fruits(self.state_data)
        total = daily_total_ml(self.state_data)
        goal = int(self.state_data["settings"]["daily_goal_ml"])
        ratio = progress_ratio(self.state_data)
        self.status_label.setText(f"{today_key()}  {total}/{goal} ml")
        self.progress_label.setText(f"Hydration: {total} / {goal} ml")
        self.progress.setValue(min(100, int(ratio * 100)))
        self.message_label.setText(self.state_data["pet"]["last_message"])
        self.canvas.update()

    def log_water(self, amount: int) -> None:
        self.state_data = add_water_record(self.state_data, amount)
        save_state(self.state_data)
        self.refresh_dashboard()

    def log_manual_water(self) -> None:
        try:
            amount = int(self.manual_amount.text())
            when = datetime.strptime(self.manual_when.text(), "%Y-%m-%d %H:%M")
            self.state_data = add_water_record(self.state_data, amount, when)
        except ValueError:
            QMessageBox.warning(self, "HydroPal", "Use a positive amount and time like 2026-05-28 15:30.")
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
            QMessageBox.information(self, "HydroPal", self.state_data["pet"]["last_message"])

    def show_daily_tip(self) -> None:
        self.state_data, tip = daily_tip(self.state_data)
        save_state(self.state_data)
        self.refresh_dashboard()
        QMessageBox.information(self, "Daily Tip", tip)

    def show_weekly_summary(self) -> None:
        QMessageBox.information(self, "Weekly Summary", weekly_summary(self.state_data))

    def show_settings(self) -> None:
        dialog = SettingsDialog(self, self.state_data)
        if dialog.exec() == QDialog.Accepted:
            dialog.apply_to(self.state_data)
            save_state(self.state_data)
            self.reset_timer()
            self.refresh_dashboard()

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
        if not hasattr(self, "timer_label"):
            return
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
                QMessageBox.information(self, "HydroPal Timer", self.state_data["pet"]["last_message"])
        self.update_timer_label()

    def update_timer_label(self) -> None:
        if not hasattr(self, "timer_label"):
            return
        minutes, seconds = divmod(max(0, self.timer_seconds), 60)
        self.timer_label.setText(f"{self.timer_mode.upper()} {minutes:02d}:{seconds:02d}")


class SettingsDialog(QDialog):
    def __init__(self, parent: QWidget, state: dict) -> None:
        super().__init__(parent)
        self.setWindowTitle("HydroPal Settings")
        layout = QVBoxLayout(self)
        form = QFormLayout()

        self.goal = QLineEdit(str(state["settings"]["daily_goal_ml"]))
        self.focus = QLineEdit(str(state["settings"]["focus_minutes"]))
        self.rest = QLineEdit(str(state["settings"]["rest_minutes"]))
        self.pet_name = QLineEdit(str(state["pet"]["name"]))
        form.addRow("Daily goal ml", self.goal)
        form.addRow("Focus minutes", self.focus)
        form.addRow("Rest minutes", self.rest)
        form.addRow("Pet name", self.pet_name)
        layout.addLayout(form)

        location = QLabel(f"Data: {data_location()}")
        location.setWordWrap(True)
        layout.addWidget(location)

        buttons = QHBoxLayout()
        save = QPushButton("Save")
        cancel = QPushButton("Cancel")
        save.clicked.connect(self.accept)
        cancel.clicked.connect(self.reject)
        buttons.addWidget(save)
        buttons.addWidget(cancel)
        layout.addLayout(buttons)

    def apply_to(self, state: dict) -> None:
        state["settings"]["daily_goal_ml"] = int(self.goal.text())
        state["settings"]["focus_minutes"] = int(self.focus.text())
        state["settings"]["rest_minutes"] = int(self.rest.text())
        state["pet"]["name"] = self.pet_name.text().strip() or "Pal"


def main() -> None:
    app = QApplication(sys.argv)
    app.setStyleSheet(APP_STYLE)
    window = HydroPalWindow()
    window.show()
    sys.exit(app.exec())
