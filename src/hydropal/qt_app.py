from __future__ import annotations

import math
import random
import sys

from PySide6.QtCore import QPoint, QRect, QTimer, Qt
from PySide6.QtGui import QColor, QFont, QPainter, QPen
from PySide6.QtWidgets import (
    QApplication,
    QComboBox,
    QDialog,
    QFormLayout,
    QFrame,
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
    reset_records_for_date,
    today_key,
    validate_daily_goal,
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
    margin-top: 8px;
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
        self.frame = 0
        self.animation = QTimer(self)
        self.animation.timeout.connect(self.animate)
        self.animation.start(80)

    def animate(self) -> None:
        self.frame = (self.frame + 1) % 10_000
        self.update()

    def mousePressEvent(self, event) -> None:
        point = event.position().toPoint()
        if event.button() == Qt.LeftButton and getattr(self, "pet_hitbox", QRect()).contains(point):
            self.app.pet_interaction()
        elif event.button() == Qt.LeftButton and getattr(self, "basket_hitbox", QRect()).contains(point):
            self.app.feed_pet_action()
        elif event.button() == Qt.LeftButton and QRect(80, 260, 150, 120).contains(point):
            self.app.log_water(self.app.quick_water_amount())

    def paintEvent(self, event) -> None:
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing, False)
        w = self.width()
        h = self.height()
        ground_y = int(h * 0.67)

        weather = self.current_weather()
        self.sky(painter, w, ground_y, weather)
        self.ground(painter, w, h, ground_y)
        self.fence(painter, 0, ground_y - 54, w)
        self.flower_patch(painter, 30, ground_y + 18, w - 60)
        self.scattered_stones(painter, w, ground_y)

        self.table(painter, 72, ground_y - 104)
        self.pet_house(painter, w - 238, ground_y - 104)
        self.ball(painter, w - 118 + int(math.sin(self.frame / 18) * 6), ground_y + 52)
        basket_x = 104
        basket_y = ground_y + 38
        self.basket_hitbox = QRect(basket_x - 8, basket_y - 28, 132, 126)
        self.basket(painter, basket_x, basket_y)
        self.plant(painter, w // 2 + 18, ground_y - 20)
        pet_x = w - 248 + int(math.sin(self.frame / 20) * 28)
        pet_y = ground_y + 58 + int(math.sin(self.frame / 5) * 2)
        self.pet_hitbox = QRect(pet_x - 30, pet_y - 96, 148, 154)
        self.pet(painter, pet_x, pet_y)
        if self.app.speech_text:
            self.speech_bubble(painter, pet_x - 122, pet_y - 140, 230, self.app.speech_text)

        painter.setPen(color("outline"))
        painter.setFont(QFont("Monaco", 14, QFont.Bold))
        quick_amount = self.app.quick_water_amount()
        painter.drawText(24, h - 24, f"{weather} garden - click the cup or kettle to add {quick_amount} ml")

    def current_weather(self) -> str:
        mode = self.app.state_data.get("settings", {}).get("weather_mode", "Auto")
        return "Sunny" if mode == "Auto" else mode

    def rect_px(self, painter: QPainter, x1: int, y1: int, x2: int, y2: int, fill: str, outline: bool = False) -> None:
        painter.fillRect(QRect(x1, y1, x2 - x1, y2 - y1), color(fill))
        if outline:
            painter.setPen(QPen(color("outline"), 2))
            painter.drawRect(QRect(x1, y1, x2 - x1, y2 - y1))

    def rect_color(self, painter: QPainter, x: int, y: int, w: int, h: int, fill: str, outline: bool = False) -> None:
        painter.fillRect(QRect(x, y, w, h), QColor(fill))
        if outline:
            painter.setPen(QPen(color("outline"), 2))
            painter.drawRect(QRect(x, y, w, h))

    def sky(self, painter: QPainter, w: int, ground_y: int, weather: str) -> None:
        bands = ["#8fd0ff", "#9fd8ff", "#b9e5ff", "#d7f1ff"]
        for index, band in enumerate(bands):
            painter.fillRect(0, index * ground_y // len(bands), w, ground_y // len(bands) + 1, QColor(band))
        for x in range(0, w, 18):
            if (x // 18 + self.frame // 12) % 9 == 0:
                painter.fillRect(x, 34 + (x % 54), 6, 6, QColor("#eaf8ff"))

        self.sun(painter, 60, 56)
        if weather == "Sunny":
            offset = (self.frame * 2) % (w + 260)
            self.cloud(painter, w - offset, 58, scale=1)
            self.cloud(painter, w - ((offset + 260) % (w + 260)), 112, scale=2)
            self.cloud(painter, w - ((offset + 520) % (w + 260)), 86, scale=1)
        elif weather == "Cloudy":
            offset = self.frame % (w + 320)
            self.cloud(painter, w - offset, 54, scale=2)
            self.cloud(painter, w - ((offset + 220) % (w + 320)), 102, scale=2)
            self.cloud(painter, w - ((offset + 430) % (w + 320)), 72, scale=1)
        elif weather == "Rainy":
            painter.fillRect(0, 0, w, ground_y, QColor(120, 160, 190, 75))
            for x in range(-20, w + 20, 28):
                y = (self.frame * 8 + x * 3) % ground_y
                painter.fillRect(x, y, 4, 14, QColor("#3e9bff"))

    def sun(self, painter: QPainter, x: int, y: int) -> None:
        self.rect_color(painter, x + 18, y - 18, 66, 66, "#ffd76a")
        self.rect_color(painter, x + 30, y - 30, 42, 90, "#ffd76a")
        self.rect_color(painter, x, y, 102, 42, "#ffd76a")
        self.rect_color(painter, x + 28, y - 8, 46, 46, "#ffe89b")
        for dx, dy in [(10, -28), (86, -18), (4, 52), (82, 48)]:
            self.rect_color(painter, x + dx, y + dy, 16, 16, "#ffe89b")

    def cloud(self, painter: QPainter, x: int, y: int, scale: int = 1) -> None:
        blocks = [
            (0, 18, 62, 24, "#f2fbff"),
            (28, 0, 52, 42, "#ffffff"),
            (70, 16, 64, 26, "#f2fbff"),
            (18, 34, 86, 12, "#cfeaff"),
            (54, 10, 18, 10, "#ffffff"),
        ]
        for dx, dy, rw, rh, fill in blocks:
            self.rect_color(painter, x + dx * scale, y + dy * scale, rw * scale, rh * scale, fill)

    def ground(self, painter: QPainter, w: int, h: int, ground_y: int) -> None:
        painter.fillRect(0, ground_y, w, h - ground_y, color("grass"))
        for y in range(ground_y, h, 18):
            for x in range(0, w, 18):
                shade = "#54a94e" if (x // 18 + y // 18) % 2 else "#68bf60"
                painter.fillRect(x, y, 18, 18, QColor(shade))
        for x in range(0, w, 24):
            blade = "#3e8f45" if (x // 24) % 2 else "#7ad36c"
            painter.fillRect(x + 6, ground_y + 8 + (x % 4), 5, 16, QColor(blade))
            painter.fillRect(x + 14, ground_y + 14, 5, 10, QColor("#3e8f45"))

    def fence(self, painter: QPainter, x: int, y: int, w: int) -> None:
        rail = QColor("#d7ad72")
        shadow = QColor("#a87543")
        painter.fillRect(x, y + 20, w, 12, rail)
        painter.fillRect(x, y + 44, w, 12, rail)
        for post_x in range(x + 8, w, 42):
            painter.fillRect(post_x, y, 18, 70, rail)
            painter.fillRect(post_x, y + 56, 18, 14, shadow)
            painter.setPen(QPen(color("outline"), 1))
            painter.drawRect(post_x, y, 18, 70)

    def flower_patch(self, painter: QPainter, x: int, y: int, w: int) -> None:
        flowers = ["#ff7ab6", "#ffd76a", "#ffffff", "#8ed1ff"]
        for index, fx in enumerate(range(x, x + w, 46)):
            fy = y + (index % 4) * 10
            painter.fillRect(fx + 8, fy + 12, 4, 18, color("leaf"))
            painter.fillRect(fx, fy + 4, 12, 12, QColor(flowers[index % len(flowers)]))
            painter.fillRect(fx + 12, fy, 12, 12, QColor(flowers[(index + 1) % len(flowers)]))
            painter.fillRect(fx + 10, fy + 10, 8, 8, color("fruit"))

    def path(self, painter: QPainter, x: int, y: int) -> None:
        stones = [
            (x + 4, y + 20, 72, 30),
            (x + 84, y + 50, 86, 34),
            (x - 22, y + 78, 88, 36),
            (x + 66, y + 112, 100, 38),
        ]
        for sx, sy, sw, sh in stones:
            self.rect_color(painter, sx, sy, sw, sh, "#d8d0bd", True)
            painter.fillRect(sx + 8, sy + 6, sw - 18, 6, QColor("#f0eadc"))

    def stone_pad(self, painter: QPainter, x: int, y: int) -> None:
        stones = [
            (x + 0, y + 18, 76, 30),
            (x + 66, y + 8, 84, 34),
            (x + 32, y + 40, 94, 36),
        ]
        for sx, sy, sw, sh in stones:
            self.rect_color(painter, sx, sy, sw, sh, "#d8d0bd", True)
            painter.fillRect(sx + 8, sy + 6, sw - 18, 6, QColor("#f7f1e5"))

    def scattered_stones(self, painter: QPainter, w: int, ground_y: int) -> None:
        stones = [
            (42, ground_y + 102, 62, 24),
            (190, ground_y + 82, 72, 28),
            (310, ground_y + 132, 58, 24),
            (w // 2 - 76, ground_y + 82, 68, 26),
            (w // 2 + 90, ground_y + 126, 76, 30),
            (w - 330, ground_y + 92, 64, 26),
        ]
        for sx, sy, sw, sh in stones:
            self.rect_color(painter, sx, sy, sw, sh, "#d8d0bd", True)
            painter.fillRect(sx + 8, sy + 6, sw - 16, 6, QColor("#f7f1e5"))

    def table(self, painter: QPainter, x: int, y: int) -> None:
        self.rect_color(painter, x + 10, y + 122, 130, 16, "#6b452b")
        self.rect_color(painter, x, y + 44, 152, 22, "#b97a45", True)
        self.rect_color(painter, x + 8, y + 46, 136, 7, "#d1975f")
        for leg_x in [x + 18, x + 112]:
            self.rect_color(painter, leg_x, y + 66, 18, 74, "#8d5a34", True)
            self.rect_color(painter, leg_x + 10, y + 70, 6, 62, "#6b452b")

        self.rect_color(painter, x + 22, y + 14, 28, 30, "#8ed1ff", True)
        self.rect_color(painter, x + 28, y + 4, 16, 10, "#ffffff", True)
        self.rect_color(painter, x + 28, y + 18, 16, 18, "#d8f1ff")
        self.rect_color(painter, x + 58, y + 28, 16, 16, "#ffcf4d", True)

        self.rect_color(painter, x + 88, y + 4, 44, 40, "#c9d2d6", True)
        self.rect_color(painter, x + 96, y + 0, 22, 8, "#ecf2f4", True)
        self.rect_color(painter, x + 128, y + 16, 24, 18, "#c9d2d6", True)
        self.rect_color(painter, x + 96, y + 12, 28, 8, "#ecf2f4")

    def pet_house(self, painter: QPainter, x: int, y: int) -> None:
        self.rect_color(painter, x + 8, y + 118, 116, 14, "#6b452b")
        self.rect_color(painter, x, y + 42, 118, 76, "#c77748", True)
        for stripe in range(14, 110, 24):
            self.rect_color(painter, x + stripe, y + 48, 8, 64, "#a95c39")
        self.rect_color(painter, x + 18, y + 70, 42, 48, "#4a2f28", True)
        self.rect_color(painter, x + 32, y + 82, 14, 20, "#2d1d18")
        painter.setBrush(QColor("#8e3f35"))
        painter.setPen(QPen(color("outline"), 2))
        painter.drawPolygon([QPoint(x - 12, y + 44), QPoint(x + 58, y), QPoint(x + 130, y + 44)])
        self.rect_color(painter, x + 32, y + 28, 54, 10, "#b94f42")

    def ball(self, painter: QPainter, x: int, y: int) -> None:
        painter.fillRect(x, y, 34, 34, QColor("#ef5350"))
        painter.fillRect(x + 10, y, 10, 34, QColor("#fdd835"))
        painter.fillRect(x + 4, y + 4, 8, 8, QColor("#ff8a80"))
        painter.setPen(QPen(color("outline"), 2))
        painter.drawRect(x, y, 34, 34)

    def basket(self, painter: QPainter, x: int, y: int) -> None:
        count = len(self.app.state_data["fruit_inventory"])
        painter.fillRect(x + 6, y + 52, 104, 12, QColor("#8c623a"))
        painter.fillRect(x, y, 112, 58, QColor("#dca96a"))
        painter.fillRect(x + 10, y - 18, 92, 22, QColor("#f0c27c"))
        painter.setPen(QPen(color("outline"), 2))
        painter.drawRect(x, y, 112, 58)
        painter.drawRect(x + 10, y - 18, 92, 22)
        for stripe_x in range(x + 8, x + 104, 18):
            painter.fillRect(stripe_x, y + 4, 7, 50, QColor("#b67d48"))
            painter.fillRect(stripe_x + 3, y + 5, 3, 48, QColor("#f0c27c"))
        for stripe_y in [y + 16, y + 34]:
            painter.fillRect(x + 6, stripe_y, 100, 7, QColor("#f0c27c"))
            painter.fillRect(x + 6, stripe_y + 5, 100, 3, QColor("#b67d48"))
        for index in range(min(count, 8)):
            fx = x + 16 + (index % 4) * 22
            fy = y + 10 + (index // 4) * 18
            self.rect_color(painter, fx, fy, 15, 15, "#ffcf4d", True)
            self.rect_color(painter, fx + 4, fy + 3, 5, 4, "#fff2a6")
        painter.setPen(color("outline"))
        painter.setFont(QFont("Monaco", 13, QFont.Bold))
        painter.drawText(QRect(x, y + 66, 118, 28), Qt.AlignCenter, f"{count} fruit")

    def plant(self, painter: QPainter, x: int, y: int) -> None:
        stage = plant_stage(self.app.state_data)
        self.rect_color(painter, x - 38, y + 54, 116, 16, "#f0a675", True)
        self.rect_color(painter, x - 30, y + 68, 100, 38, "#d97858", True)
        self.rect_color(painter, x - 22, y + 78, 84, 10, "#8ad0db")
        self.rect_color(painter, x - 14, y + 92, 68, 8, "#b95744")
        self.rect_color(painter, x - 26, y + 60, 92, 6, "#f0aa78")
        if stage == "seed":
            self.rect_color(painter, x + 10, y + 44, 20, 14, "#6d4c41", True)
            self.rect_color(painter, x + 18, y + 38, 8, 8, "#8d6e63")
            return
        sway = int(math.sin(self.frame / 10) * 2)
        self.rect_color(painter, x + 16 + sway, y + 4, 12, 56, "#2f9b5d", True)
        self.rect_color(painter, x - 14 + sway, y + 23, 34, 20, "#70d982", True)
        self.rect_color(painter, x + 24 + sway, y + 13, 38, 20, "#70d982", True)
        self.rect_color(painter, x - 5 + sway, y + 28, 13, 6, "#a8f09f")
        self.rect_color(painter, x + 36 + sway, y + 17, 13, 6, "#a8f09f")
        if stage in {"grow", "flower", "fruit"}:
            self.rect_color(painter, x + 9 + sway, y - 28, 26, 38, "#2f9b5d", True)
            self.rect_color(painter, x - 26 + sway, y - 6, 36, 22, "#70d982", True)
            self.rect_color(painter, x + 32 + sway, y - 13, 40, 23, "#70d982", True)
            self.rect_color(painter, x + 43 + sway, y - 8, 12, 6, "#a8f09f")
        if stage in {"flower", "fruit"}:
            self.rect_color(painter, x + 4 + sway, y - 46, 34, 30, "#ff7ab6", True)
            self.rect_color(painter, x + 14 + sway, y - 36, 14, 12, "#ffcf4d", True)
            self.rect_color(painter, x + 9 + sway, y - 42, 8, 8, "#ffc1dc")
        if stage == "fruit":
            self.rect_color(painter, x - 10 + sway, y - 2, 18, 18, "#ffcf4d", True)
            self.rect_color(painter, x + 44 + sway, y - 2, 18, 18, "#ffcf4d", True)
            self.rect_color(painter, x - 5 + sway, y + 1, 6, 5, "#fff2a6")
            self.rect_color(painter, x + 49 + sway, y + 1, 6, 5, "#fff2a6")

    def pet(self, painter: QPainter, x: int, y: int) -> None:
        level = int(self.app.state_data["pet"]["level"])
        size = min(14 + level * 2, 30)
        step = (self.frame // 5) % 4
        leg_a = 4 if step in {0, 3} else -2
        leg_b = -2 if step in {0, 3} else 4
        tail = int(math.sin(self.frame / 4) * 6)

        self.rect_color(painter, x + 4, y + 42, 104, 12, "#356238")
        self.rect_color(painter, x, y - size, 76, 42 + size, "#d99a68", True)
        self.rect_color(painter, x + 10, y - size + 8, 54, 12, "#ffd09a")
        self.rect_color(painter, x + 12, y + 6, 34, 16, "#f6bf85")
        self.rect_color(painter, x + 48, y - size - 38, 58, 50, "#d99a68", True)
        self.rect_color(painter, x + 56, y - size - 26, 18, 12, "#ffd09a")
        self.rect_color(painter, x + 60, y - size - 50, 18, 24, "#6f4a32", True)
        self.rect_color(painter, x + 90, y - size - 50, 18, 24, "#6f4a32", True)
        self.rect_color(painter, x + 68, y - size - 20, 8, 8, "#263238")
        self.rect_color(painter, x + 94, y - size - 18, 10, 8, "#4a2f28")
        self.rect_color(painter, x + 84, y - size - 5, 16, 8, "#f2d4bd")
        self.rect_color(painter, x + 18, y + 22 + leg_a, 14, 28, "#6f4a32", True)
        self.rect_color(painter, x + 56, y + 22 + leg_b, 14, 28, "#6f4a32", True)
        self.rect_color(painter, x + 20, y + 44 + leg_a, 18, 8, "#4a2f28")
        self.rect_color(painter, x + 58, y + 44 + leg_b, 18, 8, "#4a2f28")
        self.rect_color(painter, x - 24, y - size - 2 + tail, 28, 12, "#6f4a32", True)
        self.rect_color(painter, x - 28, y - size - 8 + tail, 12, 12, "#6f4a32", True)
        if step in {1, 2}:
            self.rect_color(painter, x + 76, y - size + 2, 8, 8, "#ff7ab6")
        painter.setPen(color("outline"))
        painter.setFont(QFont("Monaco", 13, QFont.Bold))
        painter.drawText(QRect(x, y + 52, 112, 30), Qt.AlignCenter, f"Lv {level}")

    def speech_bubble(self, painter: QPainter, x: int, y: int, width: int, text: str) -> None:
        clean_text = text.strip() or "I am here with you."
        lines = self.wrap_text(clean_text, 25)
        height = max(58, 26 + len(lines) * 17)
        x = max(16, min(x, self.width() - width - 16))
        y = max(18, y)

        painter.fillRect(x + 6, y + 6, width, height, QColor(20, 24, 24, 55))
        painter.fillRect(x, y, width, height, QColor("#ffffff"))
        painter.setBrush(QColor("#ffffff"))
        painter.setPen(QPen(color("outline"), 2))
        painter.drawRect(QRect(x, y, width, height))
        painter.drawPolygon(
            [
                QPoint(x + width - 44, y + height),
                QPoint(x + width - 18, y + height),
                QPoint(x + width - 26, y + height + 20),
            ]
        )
        painter.setPen(color("outline"))
        painter.setFont(QFont("Monaco", 11, QFont.Bold))
        painter.drawText(
            QRect(x + 14, y + 18, width - 28, height - 24),
            Qt.AlignLeft | Qt.AlignTop | Qt.TextWordWrap,
            "\n".join(lines),
        )

    def wrap_text(self, text: str, limit: int) -> list[str]:
        words = text.split()
        lines: list[str] = []
        current = ""
        for word in words:
            candidate = f"{current} {word}".strip()
            if len(candidate) <= limit:
                current = candidate
            else:
                if current:
                    lines.append(current)
                current = word
        if current:
            lines.append(current)
        return lines[:4]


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
        self.speech_text = ""

        self.stack = QStackedWidget()
        self.setCentralWidget(self.stack)
        self.show_onboarding() if not self.state_data.get("profile") else self.show_dashboard()

        self.clock = QTimer(self)
        self.clock.timeout.connect(self.tick_timer)
        self.clock.start(1000)

        self.speech_timer = QTimer(self)
        self.speech_timer.setSingleShot(True)
        self.speech_timer.timeout.connect(self.clear_speech)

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

        self.progress = QProgressBar()
        self.progress.setRange(0, 100)
        panel.addWidget(self.progress)

        panel.addWidget(self.section_label("How much water did you drink?"))
        amount_row = QHBoxLayout()
        self.manual_amount = QLineEdit("250")
        amount_row.addWidget(self.manual_amount)
        amount_unit = QLabel("ml")
        amount_unit.setObjectName("SectionTitle")
        amount_row.addWidget(amount_unit)
        panel.addLayout(amount_row)
        add_button = QPushButton("Add Record")
        add_button.clicked.connect(self.log_manual_water)
        panel.addWidget(add_button)
        reset_button = QPushButton("Reset Today's Records")
        reset_button.clicked.connect(self.reset_today_records)
        panel.addWidget(reset_button)
        panel.addSpacing(18)

        panel.addWidget(self.section_label("Pet & Garden"))
        feed_button = QPushButton("Feed Pet From Basket")
        feed_button.clicked.connect(self.feed_pet_action)
        panel.addWidget(feed_button)
        tip_button = QPushButton("Dog Says")
        tip_button.clicked.connect(self.show_daily_tip)
        panel.addWidget(tip_button)
        summary_button = QPushButton("Weekly Summary")
        summary_button.clicked.connect(self.show_weekly_summary)
        panel.addWidget(summary_button)
        settings_button = QPushButton("Settings")
        settings_button.clicked.connect(self.show_settings)
        panel.addWidget(settings_button)
        panel.addSpacing(18)

        panel.addWidget(self.section_label("Focus Timer"))
        self.timer_label = QLabel("")
        self.timer_label.setObjectName("Title")
        panel.addWidget(self.timer_label)
        timer_buttons = QHBoxLayout()
        for text, slot in [("Start", self.start_timer), ("Pause", self.pause_timer), ("Rest", self.start_rest), ("Reset", self.reset_timer)]:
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
        self.progress.setValue(min(100, int(ratio * 100)))
        self.canvas.update()

    def show_pet_speech(self, text: str, duration_ms: int = 5000) -> None:
        self.speech_text = text
        if hasattr(self, "canvas"):
            self.canvas.update()
        self.speech_timer.start(duration_ms)

    def clear_speech(self) -> None:
        self.speech_text = ""
        if hasattr(self, "canvas"):
            self.canvas.update()

    def log_water(self, amount: int) -> None:
        try:
            self.state_data = add_water_record(self.state_data, amount)
        except ValueError as exc:
            self.show_pet_speech(str(exc))
            return
        save_state(self.state_data)
        self.show_pet_speech(self.state_data["pet"]["last_message"])
        self.refresh_dashboard()

    def quick_water_amount(self) -> int:
        return int(self.state_data.get("settings", {}).get("quick_water_ml", 250))

    def reset_today_records(self) -> None:
        answer = QMessageBox.question(
            self,
            "Reset Today",
            "Reset all water records for today?",
            QMessageBox.Yes | QMessageBox.No,
        )
        if answer != QMessageBox.Yes:
            return
        self.state_data = reset_records_for_date(self.state_data)
        save_state(self.state_data)
        self.show_pet_speech(self.state_data["pet"]["last_message"])
        self.refresh_dashboard()

    def log_manual_water(self) -> None:
        try:
            amount = int(self.manual_amount.text())
            self.state_data = add_water_record(self.state_data, amount)
        except ValueError as exc:
            QMessageBox.warning(self, "HydroPal", str(exc) or "Please enter a water amount, such as 250.")
            return
        save_state(self.state_data)
        self.show_pet_speech(self.state_data["pet"]["last_message"])
        self.refresh_dashboard()

    def feed_pet_action(self) -> None:
        self.state_data = feed_pet(self.state_data)
        save_state(self.state_data)
        self.show_pet_speech(self.state_data["pet"]["last_message"])
        self.refresh_dashboard()

    def pet_interaction(self) -> None:
        profile = self.state_data.get("profile") or {}
        name = profile.get("nickname", "Friend")
        phrases = [
            "Woof woof!",
            "汪汪!",
            f"{name}, I am right here.",
            "I found a sunny spot.",
            "Can we check the cup?",
            "Small sip, big garden.",
            "Tail wag mode: on.",
        ]
        self.state_data["pet"]["mood"] = "playful"
        self.state_data["pet"]["last_message"] = random.choice(phrases)
        save_state(self.state_data)
        self.show_pet_speech(self.state_data["pet"]["last_message"])
        self.refresh_dashboard()

    def show_daily_tip(self) -> None:
        self.state_data, tip = daily_tip(self.state_data)
        save_state(self.state_data)
        self.show_pet_speech(tip)
        self.refresh_dashboard()

    def show_weekly_summary(self) -> None:
        dialog = WeeklySummaryDialog(self, weekly_summary(self.state_data))
        dialog.exec()

    def show_settings(self) -> None:
        dialog = SettingsDialog(self, self.state_data)
        if dialog.exec() == QDialog.Accepted:
            try:
                dialog.apply_to(self.state_data)
            except ValueError as exc:
                QMessageBox.warning(self, "HydroPal Settings", str(exc))
                return
            save_state(self.state_data)
            self.reset_timer()
            self.refresh_dashboard()

    def start_timer(self) -> None:
        self.timer_running = True

    def pause_timer(self) -> None:
        self.timer_running = False

    def start_rest(self) -> None:
        self.timer_mode = "rest"
        self.timer_seconds = int(self.state_data["settings"]["rest_minutes"]) * 60
        self.timer_running = True
        self.state_data["pet"]["mood"] = "playful"
        self.state_data["pet"]["last_message"] = "Rest time. Stretch a little and breathe."
        save_state(self.state_data)
        self.show_pet_speech(self.state_data["pet"]["last_message"], duration_ms=7000)
        self.refresh_dashboard()
        self.update_timer_label()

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
                self.show_pet_speech(self.state_data["pet"]["last_message"], duration_ms=7000)
                self.refresh_dashboard()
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

        self.nickname = QLineEdit(str((state.get("profile") or {}).get("nickname", "Friend")))
        self.pet_name = QLineEdit(str(state["pet"]["name"]))
        self.weather = QComboBox()
        self.weather.addItems(["Auto", "Sunny", "Cloudy", "Rainy"])
        self.weather.setCurrentText(str(state["settings"].get("weather_mode", "Auto")))
        self.goal = QLineEdit(str(state["settings"]["daily_goal_ml"]))
        self.quick_water = QLineEdit(str(state["settings"].get("quick_water_ml", 250)))
        self.focus = QLineEdit(str(state["settings"]["focus_minutes"]))
        self.rest = QLineEdit(str(state["settings"]["rest_minutes"]))

        form.addRow("What should your pet call you?", self.nickname)
        form.addRow("Pet name", self.pet_name)
        form.addRow("Weather display", self.weather)

        goal_row = QHBoxLayout()
        goal_row.addWidget(self.goal)
        goal_row.addWidget(QLabel("ml"))
        form.addRow("Daily goal", goal_row)

        quick_row = QHBoxLayout()
        quick_row.addWidget(self.quick_water)
        quick_row.addWidget(QLabel("ml"))
        form.addRow("Quick water amount", quick_row)

        form.addRow("Focus minutes", self.focus)
        form.addRow("Rest minutes", self.rest)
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
        state["settings"]["daily_goal_ml"] = validate_daily_goal(int(self.goal.text()))
        quick_water = int(self.quick_water.text())
        if quick_water <= 0 or quick_water > 2000:
            raise ValueError("Quick water amount should be between 1 ml and 2000 ml.")
        state["settings"]["quick_water_ml"] = quick_water
        state["settings"]["focus_minutes"] = int(self.focus.text())
        state["settings"]["rest_minutes"] = int(self.rest.text())
        if state.get("profile"):
            state["profile"]["nickname"] = self.nickname.text().strip() or "Friend"
        state["pet"]["name"] = self.pet_name.text().strip() or "Pal"
        state["settings"]["weather_mode"] = self.weather.currentText()


class PixelDogIcon(QWidget):
    def __init__(self) -> None:
        super().__init__()
        self.setFixedSize(92, 92)

    def paintEvent(self, event) -> None:
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing, False)
        outline = QColor(THEME["outline"])
        fur = QColor("#d99a68")
        light = QColor("#ffd09a")
        ear = QColor("#6f4a32")

        painter.fillRect(18, 22, 56, 46, fur)
        painter.fillRect(10, 18, 20, 28, ear)
        painter.fillRect(62, 18, 20, 28, ear)
        painter.fillRect(28, 42, 36, 22, light)
        painter.fillRect(30, 34, 8, 8, outline)
        painter.fillRect(54, 34, 8, 8, outline)
        painter.fillRect(42, 48, 10, 8, QColor("#4a2f28"))
        painter.fillRect(34, 58, 24, 6, QColor("#f2d4bd"))
        painter.setPen(QPen(outline, 3))
        painter.drawRect(18, 22, 56, 46)
        painter.drawRect(10, 18, 20, 28)
        painter.drawRect(62, 18, 20, 28)


class WeeklySummaryDialog(QDialog):
    def __init__(self, parent: QWidget, summary: str) -> None:
        super().__init__(parent)
        self.setWindowTitle("Weekly Summary")
        self.setMinimumWidth(430)

        layout = QHBoxLayout(self)
        layout.setContentsMargins(18, 18, 18, 18)
        layout.setSpacing(14)
        layout.addWidget(PixelDogIcon(), alignment=Qt.AlignTop)

        content = QVBoxLayout()
        title = QLabel("Weekly Garden Note")
        title.setObjectName("SectionTitle")
        content.addWidget(title)

        text = QLabel(summary)
        text.setTextInteractionFlags(Qt.TextSelectableByMouse)
        text.setWordWrap(True)
        text.setFont(QFont("Monaco", 12))
        content.addWidget(text)

        close = QPushButton("Close")
        close.clicked.connect(self.accept)
        content.addWidget(close, alignment=Qt.AlignRight)
        layout.addLayout(content)


def main() -> None:
    app = QApplication(sys.argv)
    app.setStyleSheet(APP_STYLE)
    window = HydroPalWindow()
    window.show()
    sys.exit(app.exec())
