"""Matplotlib ile 2D park simulasyonu ve fuzzy grafik yardimcilari."""

from __future__ import annotations

from typing import Dict, List, Optional

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.patches import Polygon, Rectangle


RISK_COLORS = {
    "Güvenli": "#22c55e",
    "Riskli": "#facc15",
    "Kritik": "#ef4444",
}


def _style_axis(ax, title: str) -> None:
    ax.set_title(title, fontsize=13, fontweight="bold", pad=10)
    ax.grid(True, alpha=0.22, linestyle="--")
    ax.set_facecolor("#f8fafc")
    for spine in ax.spines.values():
        spine.set_color("#cbd5e1")


def draw_parking_simulation(rear_cm: float, side_cm: float, space_m: float, result: Dict[str, object]):
    """Ustten gorunum 2D park simulasyonu cizer."""

    fig, ax = plt.subplots(figsize=(10, 5.2), dpi=130)
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 6)
    ax.set_aspect("equal")
    ax.axis("off")
    fig.patch.set_facecolor("#ffffff")
    ax.set_facecolor("#e5e7eb")

    # Yol zemini ve serit cizgileri
    ax.add_patch(Rectangle((0, 0), 10, 6, facecolor="#d1d5db", edgecolor="none"))
    for x in np.linspace(0.7, 9.4, 8):
        ax.plot([x, x + 0.48], [3.05, 3.05], color="#f8fafc", linewidth=3, solid_capstyle="round")

    # Park alani, uzunluga gore gorsel olarak genisler.
    slot_width = np.interp(space_m, [3, 7], [2.8, 4.9])
    slot_x = 5.0
    slot_y = 0.55
    slot_h = 2.0
    ax.add_patch(
        Rectangle(
            (slot_x, slot_y),
            slot_width,
            slot_h,
            facecolor="#f8fafc",
            edgecolor="#2563eb",
            linewidth=2.4,
            linestyle="-",
        )
    )
    ax.plot([slot_x, slot_x + slot_width], [slot_y + slot_h, slot_y + slot_h], color="#2563eb", linewidth=2.4)
    ax.text(slot_x + slot_width / 2, slot_y - 0.18, f"Park Alanı: {space_m:.1f} m", ha="center", fontsize=10, color="#1e3a8a")

    # Referans araclar
    ax.add_patch(Rectangle((1.0, 0.7), 1.65, 1.25, facecolor="#94a3b8", edgecolor="#475569", linewidth=1.5))
    ax.add_patch(Rectangle((8.1, 0.7), 1.4, 1.25, facecolor="#94a3b8", edgecolor="#475569", linewidth=1.5))

    # Slider degerlerine gore arac once yoldan gelir, sonra park cebinin icine girer.
    raw_progress = 1 - np.clip((rear_cm - 55) / 245, 0, 1)
    progress = raw_progress * raw_progress * (3 - 2 * raw_progress)
    side_alignment = np.clip(1 - abs(side_cm - 90) / 110, 0, 1)
    side_error = np.interp(side_cm, [0, 200], [-0.42, 0.42])
    car_w = 1.75
    car_h = 0.95
    start_x, start_y = 0.85, 3.9
    target_x = slot_x + max(0.35, (slot_width - car_w) / 2)
    target_y = slot_y + (slot_h - car_h) / 2
    car_x = np.interp(progress, [0, 1], [start_x, target_x])
    car_y = np.interp(progress, [0, 1], [start_y, target_y]) + side_error * (1 - side_alignment * progress)
    angle = np.deg2rad(np.interp(progress, [0, 0.55, 1], [-10, -4, 0]))
    color = RISK_COLORS.get(str(result.get("risk")), "#22c55e")

    # Dondurulmus arac govdesi icin basit polygon.
    cx, cy = car_x + car_w / 2, car_y + car_h / 2
    corners = np.array(
        [
            [-car_w / 2, -car_h / 2],
            [car_w / 2, -car_h / 2],
            [car_w / 2, car_h / 2],
            [-car_w / 2, car_h / 2],
        ]
    )
    rot = np.array([[np.cos(angle), -np.sin(angle)], [np.sin(angle), np.cos(angle)]])
    rotated = corners @ rot.T + np.array([cx, cy])
    ax.add_patch(Polygon(rotated, closed=True, facecolor=color, edgecolor="#111827", linewidth=2.0, alpha=0.95))
    if progress > 0.96 and side_alignment > 0.7:
        ax.text(slot_x + slot_width / 2, slot_y + slot_h + 0.2, "Park tamamlandı", ha="center", fontsize=11, fontweight="bold", color="#166534")

    # Cam ve tekerlek imleri
    ax.add_patch(Rectangle((car_x + 0.55, car_y + 0.2), 0.55, 0.55, facecolor="#dbeafe", edgecolor="#1f2937", linewidth=0.8, alpha=0.9))
    for wheel_x in [car_x + 0.22, car_x + 1.28]:
        ax.add_patch(Rectangle((wheel_x, car_y - 0.06), 0.26, 0.08, facecolor="#111827", edgecolor="none"))
        ax.add_patch(Rectangle((wheel_x, car_y + car_h - 0.02), 0.26, 0.08, facecolor="#111827", edgecolor="none"))

    # Sensor mesafe cizgileri
    rear_line = np.interp(rear_cm, [0, 300], [0.25, 2.2])
    side_line = np.interp(side_cm, [0, 200], [0.2, 1.6])
    ax.annotate("", xy=(car_x - rear_line, car_y + car_h / 2), xytext=(car_x, car_y + car_h / 2), arrowprops=dict(arrowstyle="<->", color="#7c3aed", linewidth=2))
    ax.text(car_x - rear_line / 2, car_y + car_h / 2 + 0.16, f"{rear_cm:.0f} cm", ha="center", color="#5b21b6", fontsize=9)
    ax.annotate("", xy=(car_x + car_w / 2, car_y - side_line), xytext=(car_x + car_w / 2, car_y), arrowprops=dict(arrowstyle="<->", color="#0369a1", linewidth=2))
    ax.text(car_x + car_w / 2 + 0.16, car_y - side_line / 2, f"{side_cm:.0f} cm", va="center", color="#075985", fontsize=9)

    ax.text(0.35, 5.55, f"Risk: {result.get('risk')} | Komut: {result.get('label')} ({result.get('value', 0):.1f})", fontsize=12, fontweight="bold", color="#111827")
    return fig


def plot_membership_functions(controller, current_values: Optional[Dict[str, float]] = None):
    """Tum giris ve cikis uyelik fonksiyonlarini 2x2 panel olarak cizer."""

    fig, axes = plt.subplots(2, 2, figsize=(12, 8), dpi=130)
    axes = axes.flatten()
    palette = ["#2563eb", "#f97316", "#16a34a", "#9333ea"]
    current_values = current_values or {}

    for ax, spec in zip(axes, controller.variable_specs()):
        universe = spec["universe"]
        variable = spec["variable"]
        for idx, label in enumerate(variable.terms):
            ax.plot(universe, variable[label].mf, linewidth=2.4, color=palette[idx % len(palette)], label=label)
        marker = current_values.get(spec["title"])
        if marker is not None:
            ax.axvline(marker, color="#111827", linestyle="--", linewidth=1.6, alpha=0.75)
        ax.set_xlabel(spec["unit"])
        ax.set_ylabel("Üyelik Derecesi")
        ax.legend(loc="upper right", frameon=True)
        _style_axis(ax, str(spec["title"]))

    fig.tight_layout()
    return fig


def plot_defuzzification(controller, result: Dict[str, object]):
    """Centroid sonucunu aggregate cikis uzerinde gosterir."""

    active_rules: List[Dict[str, object]] = result.get("active_rules", [])
    aggregated = controller.output_activation_curve(active_rules)
    centroid = float(result.get("centroid", 0))

    fig, ax = plt.subplots(figsize=(9, 3.8), dpi=130)
    universe = controller.command_universe
    ax.fill_between(universe, aggregated, color="#38bdf8", alpha=0.35, label="Aggregated Output")
    ax.plot(universe, controller.maneuver["Sert Fren"].mf, color="#ef4444", linewidth=1.8, label="Sert Fren")
    ax.plot(universe, controller.maneuver["Yavaş Manevra"].mf, color="#f97316", linewidth=1.8, label="Yavaş Manevra")
    ax.plot(universe, controller.maneuver["Normal İlerleme"].mf, color="#22c55e", linewidth=1.8, label="Normal İlerleme")
    ax.axvline(centroid, color="#111827", linewidth=2.2, linestyle="--", label=f"Centroid: {centroid:.2f}")
    _style_axis(ax, "Durulaştırma - Centroid")
    ax.set_xlabel("Manevra Komutu")
    ax.set_ylabel("Üyelik")
    ax.legend(loc="upper right", fontsize=8)
    fig.tight_layout()
    return fig
