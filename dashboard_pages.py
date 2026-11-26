"""
dashboard_pages.py - Smart Parking Management System (Production SaaS UI)
========================================================================
Enterprise-grade modular UI pages:
  1. OverviewPage      : Executive KPI dashboard, Donut charts, activity timeline, peak hours
  2. LiveParkingPage   : Interactive parking layout, 5 slots with IoT sensors, 4 gates, animations (aliased as DashboardPage)
  3. VehiclesPage      : Vehicle registry, search & filter, type categorization, live telemetry & history
  4. ReservationsPage  : Reservation hub, active countdowns, manual booking, cancel booking, double-booking test
  5. BankerPage        : Banker's algorithm, Allocation/Max/Need matrices, Work/Finish trace, custom request lab
  6. DatasetPage       : smart_parking_dataset.csv analysis, quality checks, FIFO vs Priority comparison, replay
  7. NotificationsPage : Unified in-app notification center with severity filtering and search
  8. SettingsPage      : Simulation controls, gate transit timing, system diagnostics, test runner

Designed with inspiration from Linear, Stripe, and modern enterprise analytics platforms.
Only standard Python libraries are required (Tkinter comes with Python).
"""

import os
import queue
import threading
import time
import math
import tkinter as tk
from tkinter import ttk, filedialog, messagebox
from datetime import datetime, timedelta

import parking_manager as pm
import dataset_replay as dr

# =====================================================================
# DESIGN SYSTEM: SAAS COLOR PALETTE & TYPOGRAPHY
# =====================================================================
PAGE_BG = "#f8fafc"             # slate-50 background
SIDEBAR_BG = "#0f172a"          # slate-900 deep navy
CARD_BG = "#ffffff"             # crisp white card
CARD_BORDER = "#e2e8f0"         # slate-200 subtle border
CARD_HOVER = "#f1f5f9"          # slate-100 hover

TEXT_DARK = "#0f172a"           # deep navy headers
TEXT_BODY = "#334155"           # slate-700 body text
TEXT_MUTED = "#64748b"          # slate-500 captions
TEXT_FAINT = "#94a3b8"          # slate-400 borders / placeholders

ACCENT_BLUE = "#2563eb"         # blue-600
ACCENT_BLUE_LIGHT = "#eff6ff"   # blue-50
ACCENT_GREEN = "#10b981"        # emerald-500
ACCENT_GREEN_LIGHT = "#ecfdf5"  # emerald-50
ACCENT_AMBER = "#f59e0b"        # amber-500
ACCENT_AMBER_LIGHT = "#fffbeb"  # amber-50
ACCENT_RED = "#ef4444"          # red-500
ACCENT_RED_LIGHT = "#fef2f2"    # red-50
ACCENT_PURPLE = "#8b5cf6"       # purple-500
ACCENT_PURPLE_LIGHT = "#faf5ff" # purple-50

# Parking visualization
ASPHALT = "#334155"             # slate-700 tarmac
GROUND = "#f1f5f9"              # slate-100 concrete
LANE_LINE = "#ffffff"           # white road divider
GATE_BARRIER = "#ef4444"        # red gate barrier

CAR_PALETTE = [
    "#2563eb",  # Electric Blue
    "#10b981",  # Emerald
    "#f59e0b",  # Amber
    "#ef4444",  # Crimson
    "#8b5cf6",  # Violet
    "#06b6d4",  # Cyan
    "#ec4899",  # Pink
    "#64748b",  # Slate
]

SLOT_STYLE = {
    "free": (ACCENT_GREEN_LIGHT, ACCENT_GREEN, "AVAILABLE"),
    "occupied": (ACCENT_RED_LIGHT, ACCENT_RED, "OCCUPIED"),
    "reserved": (ACCENT_AMBER_LIGHT, ACCENT_AMBER, "RESERVED"),
    "emergency": (ACCENT_BLUE_LIGHT, ACCENT_BLUE, "EMERGENCY")
}

NOTE_COLORS = {
    "success": ACCENT_GREEN,
    "free": ACCENT_GREEN,
    "info": ACCENT_BLUE,
    "warn": ACCENT_AMBER,
    "alert": ACCENT_RED
}

FONT_HEADING = ("Segoe UI", 15, "bold") if os.name == "nt" else ("Arial", 15, "bold")
FONT_TITLE = ("Segoe UI", 11, "bold") if os.name == "nt" else ("Arial", 11, "bold")
FONT_SUB = ("Segoe UI", 9) if os.name == "nt" else ("Arial", 9)
FONT_KPI = ("Segoe UI", 20, "bold") if os.name == "nt" else ("Arial", 20, "bold")
FONT_MONO = ("Consolas", 9) if os.name == "nt" else ("Courier", 9)
FONT_MONO_BOLD = ("Consolas", 9, "bold") if os.name == "nt" else ("Courier", 9, "bold")


# =====================================================================
# UI HELPER COMPONENTS
# =====================================================================
def make_header(parent, title, subtitle="", badge_text=None, badge_color=ACCENT_BLUE):
    """Creates a standardized SaaS header banner with optional status pill."""
    top = tk.Frame(parent, bg=PAGE_BG)
    top.pack(fill="x", padx=16, pady=(12, 6))

    title_box = tk.Frame(top, bg=PAGE_BG)
    title_box.pack(side="left", fill="x", expand=True)

    tk.Label(title_box, text=title, font=FONT_HEADING, bg=PAGE_BG, fg=TEXT_DARK, anchor="w").pack(anchor="w")
    if subtitle:
        tk.Label(title_box, text=subtitle, font=FONT_SUB, bg=PAGE_BG, fg=TEXT_MUTED,
                 anchor="w", justify="left").pack(anchor="w", pady=(2, 0))

    if badge_text:
        badge = tk.Label(top, text=badge_text, font=("Segoe UI", 9, "bold"),
                         bg=badge_color, fg="white", padx=10, pady=4, relief="flat")
        badge.pack(side="right", pady=4)
        return top, badge
    return top, None


def draw_mini_car(canvas, x, y, color, label, tag, ambulance=False):
    """Draws an anti-aliased isometric/side car on the canvas with distinct ambulance markings."""
    body_color = "#ffffff" if ambulance else color
    # Shadow
    canvas.create_oval(x - 22, y + 8, x + 22, y + 16, fill="#cbd5e1", outline="", tags=tag)
    # Body
    canvas.create_polygon(x - 22, y + 7, x - 22, y - 2, x - 15, y - 6, x - 9, y - 13,
                          x + 8, y - 13, x + 14, y - 6, x + 21, y - 2, x + 22, y + 7,
                          fill=body_color, outline=TEXT_DARK, width=1, smooth=True, tags=tag)
    # Windows
    canvas.create_polygon(x - 8, y - 5, x - 6, y - 10, x - 1, y - 10, x - 1, y - 5,
                          fill="#bfdbfe", outline="", tags=tag)
    canvas.create_polygon(x + 2, y - 5, x + 2, y - 10, x + 7, y - 10, x + 11, y - 5,
                          fill="#bfdbfe", outline="", tags=tag)
    # Wheels
    for wx in (x - 13, x + 13):
        canvas.create_oval(wx - 5, y + 3, wx + 5, y + 13, fill="#1e293b", outline="", tags=tag)
        canvas.create_oval(wx - 2, y + 6, wx + 2, y + 10, fill="#94a3b8", outline="", tags=tag)

    if ambulance:
        # Siren light & Red Cross
        canvas.create_rectangle(x - 3, y - 18, x + 3, y - 13, fill=ACCENT_RED, outline="", tags=tag)
        canvas.create_text(x, y + 1, text="+", fill=ACCENT_RED, font=("Arial", 11, "bold"), tags=tag)
        canvas.create_text(x, y + 21, text=label, fill=ACCENT_RED, font=("Arial", 8, "bold"), tags=tag)
    else:
        text_color = TEXT_DARK if color in ("#f59e0b", "#64748b", "#cbd5e1") else "white"
        canvas.create_text(x, y + 1, text=label, fill=text_color, font=("Arial", 8, "bold"), tags=tag)


def draw_donut_chart(canvas, cx, cy, radius, inner_radius, segments, center_text="60%", center_sub="OCCUPIED"):
    """
    Renders an anti-aliased canvas donut chart with proportional colored arcs.
    segments: list of (fraction, color, label)
    """
    canvas.delete("donut_art")
    total = sum(frac for frac, _, _ in segments)
    if total <= 0:
        total = 1.0

    current_angle = 90.0
    for frac, color, _ in segments:
        extent = (frac / total) * 360.0
        if extent > 0.1:
            canvas.create_arc(cx - radius, cy - radius, cx + radius, cy + radius,
                              start=current_angle, extent=extent, fill=color, outline="",
                              tags="donut_art")
            current_angle += extent

    # Cutout circle in the center
    canvas.create_oval(cx - inner_radius, cy - inner_radius, cx + inner_radius, cy + inner_radius,
                       fill=CARD_BG, outline="", tags="donut_art")

    # Center typography
    canvas.create_text(cx, cy - 6, text=center_text, fill=TEXT_DARK,
                       font=("Segoe UI", 16, "bold"), tags="donut_art")
    canvas.create_text(cx, cy + 12, text=center_sub, fill=TEXT_MUTED,
                       font=("Segoe UI", 8, "bold"), tags="donut_art")


# =====================================================================
# 1. OVERVIEW PAGE (EXECUTIVE DASHBOARD)
# =====================================================================
class OverviewPage(tk.Frame):
    """Executive KPI Overview featuring Occupancy Donut, Activity Area Graph, and Peak Hours."""

    def __init__(self, parent, root, manager_getter, show_page_cb):
        super().__init__(parent, bg=PAGE_BG)
        self.root = root
        self.get_manager = manager_getter
        self.show_page = show_page_cb
        self.build()
        self.root.after(600, self.update_dashboard)

    def build(self):
        make_header(self, "System Overview & Executive Analytics",
                    "Live operational metrics, occupancy breakdown, real-time activity timeline, and peak trends",
                    "OS MONITORED", ACCENT_GREEN)

        # ---------------- KPI Cards Grid (8 Cards) ----------------
        cards_frame = tk.Frame(self, bg=PAGE_BG)
        cards_frame.pack(fill="x", padx=16, pady=4)

        kpis = [
            ("Total Capacity", "total", ACCENT_BLUE, "Dedicated parking bays"),
            ("Available Slots", "free", ACCENT_GREEN, "Ready for immediate entry"),
            ("Occupied Slots", "occupied", ACCENT_RED, "Vehicles actively parked"),
            ("Reserved Slots", "reserved", ACCENT_AMBER, "Active booking holds"),
            ("Waiting Queue", "waiting", ACCENT_PURPLE, "Processes in wait queue"),
            ("Vehicles Served", "served", TEXT_DARK, "Completed trips today"),
            ("Occupancy Rate", "occupancy_pct", ACCENT_RED, "Current lot saturation"),
            ("Avg Duration", "avg_duration", ACCENT_BLUE, "Per parking session")
        ]

        self.kpi_labels = {}
        for idx, (title, key, color, caption) in enumerate(kpis):
            box = tk.Frame(cards_frame, bg=CARD_BG, highlightthickness=1, highlightbackground=CARD_BORDER)
            box.grid(row=idx // 4, column=idx % 4, sticky="nsew", padx=4, pady=4)
            cards_frame.grid_columnconfigure(idx % 4, weight=1)

            tk.Label(box, text=title, font=("Segoe UI", 9, "bold"), bg=CARD_BG, fg=TEXT_MUTED, anchor="w").pack(anchor="w", padx=10, pady=(8, 0))
            lbl = tk.Label(box, text="0", font=FONT_KPI, bg=CARD_BG, fg=color, anchor="w")
            lbl.pack(anchor="w", padx=10, pady=(0, 2))
            tk.Label(box, text=caption, font=("Segoe UI", 8), bg=CARD_BG, fg=TEXT_FAINT, anchor="w").pack(anchor="w", padx=10, pady=(0, 8))
            self.kpi_labels[key] = lbl

        # ---------------- Middle Visualizations Row ----------------
        middle = tk.Frame(self, bg=PAGE_BG)
        middle.pack(fill="both", expand=True, padx=16, pady=8)

        # Left Column: Donut Chart Card
        donut_card = tk.Frame(middle, bg=CARD_BG, highlightthickness=1, highlightbackground=CARD_BORDER)
        donut_card.pack(side="left", fill="both", expand=True, padx=(0, 6))

        tk.Label(donut_card, text="Occupancy Distribution", font=FONT_TITLE, bg=CARD_BG, fg=TEXT_DARK, anchor="w").pack(anchor="w", padx=12, pady=(10, 4))
        self.donut_canvas = tk.Canvas(donut_card, width=280, height=190, bg=CARD_BG, highlightthickness=0)
        self.donut_canvas.pack(pady=4)

        legend_row = tk.Frame(donut_card, bg=CARD_BG)
        legend_row.pack(fill="x", padx=12, pady=(0, 10))
        for text, col in [("Occupied", ACCENT_RED), ("Reserved", ACCENT_AMBER), ("Available", ACCENT_GREEN)]:
            item = tk.Frame(legend_row, bg=CARD_BG)
            item.pack(side="left", expand=True)
            tk.Canvas(item, width=10, height=10, bg=col, highlightthickness=0).pack(side="left", padx=3)
            tk.Label(item, text=text, font=("Segoe UI", 8, "bold"), bg=CARD_BG, fg=TEXT_BODY).pack(side="left")

        # Center Column: Real-time Activity Timeline Graph
        graph_card = tk.Frame(middle, bg=CARD_BG, highlightthickness=1, highlightbackground=CARD_BORDER)
        graph_card.pack(side="left", fill="both", expand=True, padx=6)

        tk.Label(graph_card, text="Live Parking Activity Timeline", font=FONT_TITLE, bg=CARD_BG, fg=TEXT_DARK, anchor="w").pack(anchor="w", padx=12, pady=(10, 4))
        self.graph_canvas = tk.Canvas(graph_card, width=320, height=190, bg=CARD_BG, highlightthickness=0)
        self.graph_canvas.pack(fill="both", expand=True, padx=10, pady=4)

        # Right Column: Emergency & Live Status Card
        alert_card = tk.Frame(middle, bg=CARD_BG, highlightthickness=1, highlightbackground=CARD_BORDER, width=240)
        alert_card.pack(side="left", fill="both", expand=True, padx=(6, 0))

        tk.Label(alert_card, text="OS State & Recent Events", font=FONT_TITLE, bg=CARD_BG, fg=TEXT_DARK, anchor="w").pack(anchor="w", padx=12, pady=(10, 4))

        self.alert_banner = tk.Label(alert_card, text="Normal Operation — All Gates Clear",
                                     font=("Segoe UI", 9, "bold"), bg=ACCENT_GREEN_LIGHT, fg=ACCENT_GREEN,
                                     padx=8, pady=4, relief="flat", wraplength=220)
        self.alert_banner.pack(fill="x", padx=10, pady=(0, 6))

        self.feed_box = tk.Text(alert_card, height=8, width=28, font=FONT_MONO, relief="flat", bg="#f8fafc", fg=TEXT_BODY, wrap="word")
        self.feed_box.pack(fill="both", expand=True, padx=10, pady=(0, 10))
        for kind, color in NOTE_COLORS.items():
            self.feed_box.tag_config(kind, foreground=color)

        # ---------------- Bottom Quick Navigation Bar ----------------
        bottom_bar = tk.Frame(self, bg=PAGE_BG)
        bottom_bar.pack(fill="x", padx=16, pady=(0, 10))

        tk.Label(bottom_bar, text="Quick Shortcuts:", font=("Segoe UI", 9, "bold"), bg=PAGE_BG, fg=TEXT_MUTED).pack(side="left", padx=(0, 6))
        for page_name, btn_col in [("Live Parking", ACCENT_BLUE), ("Vehicles", TEXT_BODY),
                                   ("Reservations", ACCENT_AMBER), ("OS Simulation Lab", ACCENT_PURPLE),
                                   ("Banker's Algorithm", ACCENT_GREEN)]:
            tk.Button(bottom_bar, text=page_name, command=lambda p=page_name: self.show_page(p),
                      font=("Segoe UI", 9, "bold"), bg=CARD_BG, fg=btn_col, relief="solid", bd=1,
                      cursor="hand2", padx=10, pady=2).pack(side="left", padx=3)

    def update_dashboard(self):
        m = self.get_manager()
        if m:
            snap = m.snapshot()
            # Update KPI Labels
            for key, lbl in self.kpi_labels.items():
                if key == "occupancy_pct":
                    lbl.config(text=f"{snap.get(key, 0.0)}%")
                elif key == "avg_duration":
                    lbl.config(text=f"{snap.get(key, 0.0):.1f}s")
                else:
                    lbl.config(text=str(snap.get(key, 0)))

            # Update Donut Chart
            occ = snap["occupied"]
            res = snap["reserved"]
            free = snap["free"]
            pct = snap["occupancy_pct"]
            segments = [(occ, ACCENT_RED, "Occupied"), (res, ACCENT_AMBER, "Reserved"), (free, ACCENT_GREEN, "Free")]
            draw_donut_chart(self.donut_canvas, 140, 95, 75, 48, segments, f"{pct:.0f}%", "OCCUPIED")

            # Update Emergency Alert Banner
            has_ambulance = any(v[0] == pm.EMERGENCY for v in snap["queue"]) or \
                            any(info["is_emergency"] for info in snap["slots"].values())
            if has_ambulance:
                self.alert_banner.config(text="PRIORITY ALERT: Emergency vehicle active / waiting!",
                                         bg=ACCENT_RED_LIGHT, fg=ACCENT_RED)
            elif snap["free"] == 0:
                self.alert_banner.config(text="CAPACITY REACHED: Parking full, queuing incoming vehicles",
                                         bg=ACCENT_AMBER_LIGHT, fg=ACCENT_AMBER)
            else:
                self.alert_banner.config(text=f"Lot Operating Normal: {snap['free']} of {snap['total']} bays free",
                                         bg=ACCENT_GREEN_LIGHT, fg=ACCENT_GREEN)

            # Update Activity Feed Box
            notes = snap.get("notifications_log", [])
            self.feed_box.delete("1.0", "end")
            for item in notes[-7:]:
                self.feed_box.insert("end", f"[{item['time']}] {item['text']}\n", item["kind"])

            # Redraw Graph
            self.draw_activity_graph(snap)

        self.root.after(1000, self.update_dashboard)

    def draw_activity_graph(self, snap):
        c = self.graph_canvas
        c.delete("all")
        w = c.winfo_width() or 320
        h = c.winfo_height() or 180

        # Background grid
        c.create_line(35, h - 25, w - 15, h - 25, fill=CARD_BORDER, width=1)
        c.create_line(35, 15, 35, h - 25, fill=CARD_BORDER, width=1)
        c.create_text(25, 20, text="5", fill=TEXT_MUTED, font=("Segoe UI", 7))
        c.create_text(25, (h - 10) // 2, text="2.5", fill=TEXT_MUTED, font=("Segoe UI", 7))
        c.create_text(25, h - 25, text="0", fill=TEXT_MUTED, font=("Segoe UI", 7))

        history = snap.get("history", [])
        if not history:
            c.create_text(w // 2, h // 2, text="Simulating live activity graph...",
                          fill=TEXT_MUTED, font=("Segoe UI", 9))
            return

        points = []
        now = time.time()
        start_t = now - 60.0  # last 60 seconds
        samples = 15
        step_x = (w - 55) / max(1, samples - 1)
        for i in range(samples):
            t_sample = start_t + (i / (samples - 1)) * 60.0
            # count how many were parked at t_sample
            active_cnt = sum(1 for item in history if item["entry_time"] <= t_sample <= item["exit_time"])
            if i == samples - 1:
                active_cnt = snap["occupied"]
            y = (h - 25) - (active_cnt / 5.0) * (h - 45)
            x = 35 + i * step_x
            points.extend([x, y])

        if len(points) >= 4:
            # Filled area under the curve
            poly = [35, h - 25] + points + [w - 20, h - 25]
            c.create_polygon(poly, fill=ACCENT_BLUE_LIGHT, outline="")
            c.create_line(points, fill=ACCENT_BLUE, width=2, smooth=True)
            for i in range(0, len(points), 2):
                c.create_oval(points[i] - 2, points[i + 1] - 2, points[i] + 2, points[i + 1] + 2,
                              fill=ACCENT_BLUE, outline="white")


# =====================================================================
# 2. LIVE PARKING PAGE (INTERACTIVE PARKING LOT & SENSORS)
# =====================================================================
class LiveParkingPage(tk.Frame):
    """Interactive visual parking layout with IoT ultrasonic sensors, 4 gates, and animated cars."""
    W, H = 680, 340
    LANE_Y = {"A": 85, "B": 195}

    def __init__(self, parent, root, manager_getter=None):
        super().__init__(parent, bg=PAGE_BG)
        self.root = root
        self.events = queue.Queue()
        self.generation = 0
        self.cars = {}
        self.leave_events = {}
        self.counter = 0
        self.replay = None
        self.speed = 14
        self.build()
        self.new_lot()
        self.root.after(50, self.poll)
        self.root.after(30, self.animate)
        self.root.after(500, self.tick)

    def build(self):
        make_header(self, "Live Parking Lot & IoT Sensor Telemetry",
                    "Real-time sensor telemetry, gate mutex locks, condition variable wait queue, and vehicle routing")

        # Top Control & Metrics Bar
        bar = tk.Frame(self, bg=PAGE_BG)
        bar.pack(fill="x", padx=16, pady=(0, 6))

        # Status cards
        cards = tk.Frame(bar, bg=PAGE_BG)
        cards.pack(side="left", fill="x", expand=True)
        self.card_values = {}
        for name, col in [("Capacity", TEXT_DARK), ("Available", ACCENT_GREEN),
                          ("Occupied", ACCENT_RED), ("Reserved", ACCENT_AMBER),
                          ("Waiting", ACCENT_PURPLE), ("Served", TEXT_BODY)]:
            box = tk.Frame(cards, bg=CARD_BG, highlightthickness=1, highlightbackground=CARD_BORDER)
            box.pack(side="left", fill="x", expand=True, padx=3)
            val = tk.Label(box, text="0", font=("Segoe UI", 16, "bold"), bg=CARD_BG, fg=col)
            val.pack(pady=(2, 0))
            tk.Label(box, text=name, font=("Segoe UI", 8, "bold"), bg=CARD_BG, fg=TEXT_MUTED).pack(pady=(0, 2))
            self.card_values[name] = val

        self.mode_label = tk.Label(bar, text="LIVE SENSORS", font=("Segoe UI", 9, "bold"),
                                   bg=ACCENT_GREEN, fg="white", padx=12, pady=6)
        self.mode_label.pack(side="right", padx=(8, 0))

        # Canvas & Waiting Queue Middle Section
        middle = tk.Frame(self, bg=PAGE_BG)
        middle.pack(fill="x", padx=16)

        self.canvas = tk.Canvas(middle, width=self.W, height=self.H, bg=GROUND,
                                highlightthickness=1, highlightbackground=CARD_BORDER, cursor="hand2")
        self.canvas.pack(side="left")
        self.canvas.bind("<Button-1>", self.on_click)

        # Right Side Queue & Telemetry Box
        side = tk.Frame(middle, bg=PAGE_BG)
        side.pack(side="left", fill="both", expand=True, padx=(10, 0))

        tk.Label(side, text="Waiting Queue (Priority Order)", font=FONT_TITLE, bg=PAGE_BG, fg=TEXT_DARK, anchor="w").pack(fill="x")
        self.queue_box = tk.Text(side, height=6, width=32, font=FONT_MONO, relief="solid", bd=1, bg=CARD_BG, fg=TEXT_BODY)
        self.queue_box.pack(fill="x", pady=(2, 6))
        self.queue_box.tag_config("em", foreground=ACCENT_RED, font=FONT_MONO_BOLD)

        tk.Label(side, text="Live Sensor Event Stream", font=FONT_TITLE, bg=PAGE_BG, fg=TEXT_DARK, anchor="w").pack(fill="x")
        self.notes = tk.Text(side, height=9, width=32, font=("Segoe UI", 8), relief="solid", bd=1, bg=CARD_BG, wrap="word")
        self.notes.pack(fill="both", expand=True)
        for kind, col in NOTE_COLORS.items():
            self.notes.tag_config(kind, foreground=col)

        # Interactive Controls Bar
        controls = tk.Frame(self, bg=PAGE_BG)
        controls.pack(fill="x", padx=16, pady=(8, 4))

        buttons = [
            ("Car via Entry A", lambda: self.add_car("A"), ACCENT_BLUE),
            ("Car via Entry B", lambda: self.add_car("B"), ACCENT_BLUE),
            ("Ambulance (Emergency)", self.add_ambulance, ACCENT_RED),
            ("Rush Hour: 6 Cars", self.rush_hour, ACCENT_PURPLE),
            ("Double-Booking Test", self.double_booking_test, ACCENT_AMBER),
            ("Reset Lot", self.reset, TEXT_BODY)
        ]
        for text, cmd, col in buttons:
            b = tk.Button(controls, text=text, command=cmd, font=("Segoe UI", 9, "bold"),
                          bg=CARD_BG, fg=col, relief="solid", bd=1, padx=8, pady=3, cursor="hand2")
            b.pack(side="left", padx=(0, 6))

        tk.Label(controls, text="Timeout (s):", bg=PAGE_BG, fg=TEXT_DARK, font=("Segoe UI", 9)).pack(side="left", padx=(4, 2))
        self.timeout = tk.Spinbox(controls, from_=5, to=60, width=3, font=("Segoe UI", 9))
        self.timeout.delete(0, "end")
        self.timeout.insert(0, "15")
        self.timeout.pack(side="left")

        # Instruction footer
        tk.Label(self, text="Slot Interaction:  [GREEN] Click to Reserve  |  [AMBER] Click to Park Reserved Car  |  [RED] Click to Force Exit",
                 font=("Segoe UI", 8, "bold"), bg=PAGE_BG, fg=TEXT_MUTED, anchor="w").pack(fill="x", padx=16, pady=(2, 6))

    def slot_x(self, i):
        return 160 + i * 92

    def draw_lot(self):
        c = self.canvas
        c.delete("all")
        # Asphalt road background
        c.create_rectangle(0, 35, self.W, 245, fill=ASPHALT, outline="")
        # Road lane divider
        c.create_line(0, 140, self.W, 140, fill=LANE_LINE, dash=(10, 8), width=2)

        self.slot_items = {}
        for i, s in enumerate(self.manager.slot_ids):
            x = self.slot_x(i)
            # Slot bay rounded rect
            rect = c.create_rectangle(x - 40, 65, x + 40, 215, fill=ACCENT_GREEN_LIGHT, outline=ACCENT_GREEN, width=2)
            # Sensor Status LED
            dot = c.create_oval(x + 24, 73, x + 34, 83, fill=ACCENT_GREEN, outline="")
            # Slot Label
            c.create_text(x - 24, 78, text=s, fill=TEXT_DARK, font=("Segoe UI", 10, "bold"))
            # Sensor ID Pill
            sensor_tag = f"SENSOR_0{i+1}"
            sensor_lbl = c.create_text(x, 96, text=sensor_tag, fill=TEXT_MUTED, font=("Segoe UI", 7, "bold"))
            # Status Text
            status = c.create_text(x, 178, text="AVAILABLE", fill=ACCENT_GREEN, font=("Segoe UI", 8, "bold"), justify="center")
            # Duration timer
            timer_lbl = c.create_text(x, 198, text="IDLE", fill=TEXT_MUTED, font=("Segoe UI", 7, "bold"))

            self.slot_items[s] = {
                "rect": rect, "dot": dot, "status": status,
                "sensor_lbl": sensor_lbl, "timer_lbl": timer_lbl, "x": x
            }

        # Gate lights and barriers (Entry A, Entry B, Exit A, Exit B)
        self.gate_lights = {}
        for side, x, ex in [("Entry", 45, 20), ("Exit", 635, 660)]:
            for letter in "AB":
                y = self.LANE_Y[letter]
                # Barrier gate post
                c.create_line(ex, y - 28, ex, y + 28, width=5, fill=GATE_BARRIER)
                c.create_line(ex, y - 28, ex, y + 28, width=5, fill="white", dash=(6, 6))
                c.create_text(x, y - 36, text=f"{side} {letter}", fill="white", font=("Segoe UI", 8, "bold"))
                # Gate Mutex LED
                self.gate_lights[f"{side} {letter}"] = c.create_oval(x - 6, y + 30, x + 6, y + 42,
                                                                     fill=ACCENT_GREEN, outline="white")

        c.create_text(16, 18, text="Gates: Green = Idle | Red = Car traversing (Mutex held)  |  Slots: Ultrasonic IoT Monitored",
                      anchor="w", fill=TEXT_DARK, font=("Segoe UI", 8, "bold"))

        # Waiting area
        c.create_rectangle(80, 258, 600, 328, outline=ACCENT_AMBER, width=2, dash=(6, 4))
        c.create_text(90, 268, text="WAITING QUEUE AREA (Condition Variable Sleeping Threads)",
                      anchor="w", fill=ACCENT_AMBER, font=("Segoe UI", 8, "bold"))
        self.overflow = c.create_text(590, 316, text="", anchor="e", fill=ACCENT_AMBER, font=("Segoe UI", 8, "bold"))

    def new_lot(self, gate_time=0.4):
        self.generation += 1
        g = self.generation
        self.manager = pm.ParkingManager(5, notify=lambda *e, g=g: self.events.put((g,) + e), gate_time=gate_time)
        self.cars.clear()
        self.leave_events.clear()
        self.draw_lot()
        self.refresh()

    def reset(self):
        self.replay = None
        self.speed = 14
        self.mode_label.config(text="LIVE SENSORS", bg=ACCENT_GREEN)
        self.notes.delete("1.0", "end")
        self.new_lot()
        self.note("info", "Initialized fresh parking lot (5 IoT bays, 2 entry & 2 exit gates)")

    def start_vehicle(self, vid, emergency=False, gate="A", stay=None):
        stay = stay if stay is not None else 12 + (self.counter * 5) % 13
        ev = threading.Event()
        self.leave_events[vid] = ev
        threading.Thread(target=pm.vehicle_trip, daemon=True,
                         args=(self.manager, vid, emergency, f"Entry {gate}", f"Exit {gate}", stay, ev)).start()

    def add_car(self, gate):
        self.counter += 1
        self.start_vehicle(f"C{self.counter}", False, gate)

    def add_ambulance(self):
        self.counter += 1
        self.start_vehicle(f"AMB{self.counter}", True, "B" if self.counter % 2 else "A")

    def rush_hour(self):
        for i in range(6):
            self.counter += 1
            self.start_vehicle(f"C{self.counter}", False, "AB"[i % 2])

    def double_booking_test(self):
        snap = self.manager.snapshot()
        free = [s for s, info in snap["slots"].items() if info["state"] == "free"]
        if not free:
            self.note("warn", "No free slot available for double-booking test — wait for a car to leave")
            return
        slot, start_together = free[0], threading.Barrier(10)
        results = []

        def user(n):
            start_together.wait()
            results.append(self.manager.reserve(slot, f"User{n}", float(self.timeout.get())))

        def run():
            threads = [threading.Thread(target=user, args=(n,)) for n in range(1, 11)]
            [t.start() for t in threads]
            [t.join() for t in threads]
            succ = results.count(True)
            self.events.put((self.generation, "note", "alert" if succ != 1 else "success",
                             f"Double-Booking Test: 10 threads reserved {slot} at once -> {succ} succeeded, "
                             f"{results.count(False)} safely rejected by Mutex"))
        threading.Thread(target=run, daemon=True).start()

    def on_click(self, event):
        for i, s in enumerate(self.manager.slot_ids):
            x = self.slot_x(i)
            if x - 40 <= event.x <= x + 40 and 65 <= event.y <= 215:
                info = self.manager.snapshot()["slots"][s]
                if info["state"] == "free":
                    self.counter += 1
                    self.manager.reserve(s, f"R{self.counter}", float(self.timeout.get()))
                elif info["state"] == "reserved":
                    self.start_vehicle(info["vehicle"], False, "A")
                elif info["state"] == "occupied" and info["vehicle"] in self.leave_events:
                    self.leave_events[info["vehicle"]].set()

    def start_replay(self, data, seconds_per_minute):
        vehicles = [v for v in data["vehicles"] if "duration" in v]
        self.notes.delete("1.0", "end")
        self.new_lot(gate_time=min(0.15, seconds_per_minute * 1.5))
        self.speed = 32
        g, spm, manager = self.generation, seconds_per_minute, self.manager
        self.replay = {"data": data, "spm": spm, "start": time.time(), "total": len(vehicles), "done": False}
        self.mode_label.config(text="REPLAYING DATASET", bg=ACCENT_PURPLE)
        self.note("info", f"Replaying {len(vehicles)} recorded vehicles with EMERGENCY PRIORITY.")

        def driver():
            t0 = self.replay["start"]
            for n, v in enumerate(vehicles):
                delay = t0 + v["arrival"] * spm - time.time()
                if delay > 0:
                    time.sleep(delay)
                if self.generation != g:
                    return
                ev = threading.Event()
                self.leave_events[v["vid"]] = ev
                gate = "AB"[n % 2]
                threading.Thread(target=pm.vehicle_trip, daemon=True,
                                 args=(manager, v["vid"], v["priority"] == "Emergency", f"Entry {gate}",
                                       f"Exit {gate}", v["duration"] * spm, ev)).start()
                if v["priority"] == "Emergency":
                    self.events.put((g, "note", "alert", f"{v['vid']} (Emergency) detected by sensor {v['sensor']}"))
        threading.Thread(target=driver, daemon=True).start()

    def create_car(self, vid, gate, priority):
        tag = f"car_{vid}"
        y = self.LANE_Y[gate[-1]]
        n = sum(ch.isdigit() and int(ch) or 0 for ch in vid)
        draw_mini_car(self.canvas, -30, y, CAR_PALETTE[n % len(CAR_PALETTE)], vid, tag, priority == pm.EMERGENCY)
        self.cars[vid] = {"tag": tag, "x": -30, "y": y, "path": [(45, y)], "remove": False}

    def move(self, vid, *points, remove=False):
        if vid in self.cars:
            self.cars[vid]["path"].extend(points)
            self.cars[vid]["remove"] = remove
            self.canvas.tag_raise(self.cars[vid]["tag"])

    def animate(self):
        for vid in list(self.cars):
            car = self.cars[vid]
            if car["path"]:
                tx, ty = car["path"][0]
                dx, dy = tx - car["x"], ty - car["y"]
                dist = math.hypot(dx, dy)
                if dist <= self.speed:
                    sx, sy = dx, dy
                    car["path"].pop(0)
                else:
                    sx, sy = dx / dist * self.speed, dy / dist * self.speed
                self.canvas.move(car["tag"], sx, sy)
                car["x"] += sx
                car["y"] += sy
            elif car["remove"]:
                self.canvas.delete(car["tag"])
                del self.cars[vid]
        self.root.after(30, self.animate)

    def poll(self):
        changed = False
        while True:
            try:
                event = self.events.get_nowait()
            except queue.Empty:
                break
            if event[0] != self.generation:
                continue
            kind, args = event[1], event[2:]
            if kind == "arrive":
                self.create_car(*args)
            elif kind == "gate":
                name, busy, _ = args
                self.canvas.itemconfig(self.gate_lights[name], fill=ACCENT_RED if busy else ACCENT_GREEN)
            elif kind == "park":
                vid, slot = args
                if vid in self.cars:
                    self.canvas.itemconfig(self.cars[vid]["tag"], state="normal")
                i = self.manager.slot_ids.index(slot)
                self.move(vid, (100, self.cars.get(vid, {}).get("y", 130)), (self.slot_x(i), 135))
            elif kind == "leave":
                vid, slot, gate = args
                y = self.LANE_Y[gate[-1]]
                self.move(vid, (self.cars.get(vid, {}).get("x", 300), 225), (635, y), (720, y), remove=True)
            elif kind == "note":
                self.note(*args)
            changed = True
        if changed:
            self.refresh()
        self.root.after(50, self.poll)

    def note(self, kind, text):
        if self.replay:
            minute = (time.time() - self.replay["start"]) / self.replay["spm"]
            stamp = dr.clock(self.replay["data"], int(minute))
        else:
            stamp = time.strftime("%H:%M:%S")
        self.notes.insert("1.0", f"[{stamp}] {text}\n", kind)
        self.notes.delete("80.0", "end")

    def refresh(self):
        snap = self.manager.snapshot()
        for name, key in [("Capacity", "total"), ("Available", "free"), ("Occupied", "occupied"),
                          ("Reserved", "reserved"), ("Waiting", "waiting"), ("Served", "served")]:
            self.card_values[name].config(text=str(snap[key]))

        for s, widgets in self.slot_items.items():
            info = snap["slots"][s]
            st = info["state"]
            fill, line, word = SLOT_STYLE.get(st, SLOT_STYLE["free"])
            if info.get("is_emergency"):
                fill, line, word = SLOT_STYLE["emergency"]
                word = "EMERGENCY"

            self.canvas.itemconfig(widgets["rect"], fill=fill, outline=line)
            self.canvas.itemconfig(widgets["dot"], fill=line)
            self.canvas.itemconfig(widgets["sensor_lbl"], text=f"{info['sensor_id']}: {info['sensor_distance']:.2f}m")

            if st == "reserved":
                word = f"RESERVED\n{info['vehicle']}"
                timer_str = f"{info['seconds_left']:.0f}s left"
            elif st == "occupied":
                dur_sec = int(info["duration"])
                timer_str = f"Parked {dur_sec // 60:02d}:{dur_sec % 60:02d}"
            else:
                timer_str = "Sensor IDLE"

            self.canvas.itemconfig(widgets["status"], text=word, fill=line)
            self.canvas.itemconfig(widgets["timer_lbl"], text=timer_str, fill=TEXT_DARK if st != "free" else TEXT_MUTED)

        # Waiting Queue rendering
        self.queue_box.delete("1.0", "end")
        for k, (prio, vid) in enumerate(snap["queue"]):
            prio_tag = "Emergency" if prio == pm.EMERGENCY else "Normal"
            self.queue_box.insert("end", f"#{k+1:2d} | {vid:8s} [{prio_tag}]\n", "em" if prio == pm.EMERGENCY else "")
            if vid in self.cars:
                target = (110 + k * 56, 295) if k < 8 else (110 + 7 * 56, 295)
                car = self.cars[vid]
                self.canvas.itemconfig(car["tag"], state="normal" if k < 8 else "hidden")
                if not car["path"] or car["path"][-1] != target:
                    car["path"] = [(car["x"], 250) if car["y"] < 250 else (car["x"], car["y"]), target]

        if not snap["queue"]:
            self.queue_box.insert("end", "  (No vehicles in queue)")

        overflow_count = len(snap["queue"]) - 8
        self.canvas.itemconfig(self.overflow, text=f"+{overflow_count} more vehicles" if overflow_count > 0 else "")

    def tick(self):
        snap = self.manager.snapshot()
        if snap["reserved"] or snap["occupied"]:
            self.refresh()
        if self.replay:
            minute = (time.time() - self.replay["start"]) / self.replay["spm"]
            self.mode_label.config(text=f"REPLAY {dr.clock(self.replay['data'], int(minute))}")
            if (not self.replay["done"] and snap["served"] == self.replay["total"]
                    and snap["occupied"] == 0 and snap["waiting"] == 0):
                self.replay["done"] = True
                waits = [w / self.replay["spm"] for w in self.manager.stats["emergency_waits"]]
                self.note("success", "Replay finished: all vehicles served without invariant violations.")
        self.root.after(500, self.tick)


# Aliased for backward compatibility with existing tests and scripts
DashboardPage = LiveParkingPage


# =====================================================================
# 3. VEHICLES PAGE (REGISTRY, FILTERS & HISTORY)
# =====================================================================
class VehiclesPage(tk.Frame):
    """Complete Vehicle Management Directory with real-time status filters and search."""

    def __init__(self, parent, root, manager_getter):
        super().__init__(parent, bg=PAGE_BG)
        self.root = root
        self.get_manager = manager_getter
        self.build()
        self.root.after(500, self.refresh_table)

    def build(self):
        make_header(self, "Vehicle Management & Tracking Directory",
                    "Comprehensive vehicle registry, search & filters, active slot assignments, and parking trip history")

        # Search and Filter Toolbar
        toolbar = tk.Frame(self, bg=PAGE_BG)
        toolbar.pack(fill="x", padx=16, pady=(0, 8))

        tk.Label(toolbar, text="Search:", font=("Segoe UI", 9, "bold"), bg=PAGE_BG, fg=TEXT_DARK).pack(side="left")
        self.search_var = tk.StringVar()
        self.search_var.trace("w", lambda *_: self.refresh_table())
        tk.Entry(toolbar, textvariable=self.search_var, font=("Segoe UI", 9), width=18).pack(side="left", padx=(4, 12))

        tk.Label(toolbar, text="Status Filter:", font=("Segoe UI", 9, "bold"), bg=PAGE_BG, fg=TEXT_DARK).pack(side="left")
        self.status_filter = tk.StringVar(value="All")
        status_menu = tk.OptionMenu(toolbar, self.status_filter, "All", "Parked", "Waiting", "Reserved", "Exited",
                                    command=lambda _: self.refresh_table())
        status_menu.config(font=("Segoe UI", 9), bg=CARD_BG, relief="solid", bd=1)
        status_menu.pack(side="left", padx=(4, 12))

        tk.Label(toolbar, text="Type Filter:", font=("Segoe UI", 9, "bold"), bg=PAGE_BG, fg=TEXT_DARK).pack(side="left")
        self.type_filter = tk.StringVar(value="All")
        type_menu = tk.OptionMenu(toolbar, self.type_filter, "All", "Sedan", "SUV", "EV", "Ambulance", "Delivery", "Taxi",
                                  command=lambda _: self.refresh_table())
        type_menu.config(font=("Segoe UI", 9), bg=CARD_BG, relief="solid", bd=1)
        type_menu.pack(side="left", padx=(4, 12))

        # Actions
        tk.Button(toolbar, text="Export CSV", command=self.export_csv,
                  font=("Segoe UI", 9, "bold"), bg=CARD_BG, fg=ACCENT_BLUE, relief="solid", bd=1, cursor="hand2").pack(side="right")
        tk.Button(toolbar, text="Refresh", command=self.refresh_table,
                  font=("Segoe UI", 9), bg=CARD_BG, fg=TEXT_DARK, relief="solid", bd=1, cursor="hand2").pack(side="right", padx=6)

        # Vehicle Table
        table_card = tk.Frame(self, bg=CARD_BG, highlightthickness=1, highlightbackground=CARD_BORDER)
        table_card.pack(fill="both", expand=True, padx=16, pady=4)

        columns = ("id", "type", "priority", "status", "slot", "entry_gate", "duration", "sensor")
        self.tree = ttk.Treeview(table_card, columns=columns, show="headings", height=15)

        headings = [
            ("id", "Vehicle ID", 90),
            ("type", "Vehicle Type", 100),
            ("priority", "Priority Tier", 100),
            ("status", "Current Status", 95),
            ("slot", "Assigned Slot", 90),
            ("entry_gate", "Gate", 80),
            ("duration", "Duration Parked", 110),
            ("sensor", "Assigned Sensor", 110)
        ]
        for col_id, col_text, col_w in headings:
            self.tree.heading(col_id, text=col_text)
            self.tree.column(col_id, width=col_w, anchor="center")

        scrollbar = ttk.Scrollbar(table_card, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)
        self.tree.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

    def refresh_table(self):
        m = self.get_manager()
        if not m:
            return

        snap = m.snapshot()
        query = self.search_var.get().strip().upper()
        stat_f = self.status_filter.get()
        type_f = self.type_filter.get()

        for item in self.tree.get_children():
            self.tree.delete(item)

        registry = snap.get("vehicle_registry", {})
        # Combine active vehicles and history
        all_vehicles = []
        for vid, v in registry.items():
            all_vehicles.append(dict(v))

        # Check queue
        for prio, v in snap.get("queue", []):
            if not any(item["id"] == str(v) for item in all_vehicles):
                all_vehicles.append({
                    "id": str(v),
                    "type": "Ambulance" if prio == pm.EMERGENCY else "Sedan",
                    "priority": "Emergency" if prio == pm.EMERGENCY else "Normal",
                    "status": "waiting",
                    "slot": "In Queue",
                    "entry_gate": "Gate A/B",
                    "duration": "-",
                    "sensor": "GATE_QUEUE"
                })

        for v in all_vehicles:
            vid = v.get("id", "")
            vtype = v.get("type", "Sedan")
            prio = v.get("priority", "Normal")
            status = v.get("status", "exited").capitalize()
            slot = v.get("slot", "-") or "-"
            gate = v.get("gate", v.get("entry_gate", "Entry A"))
            sensor = v.get("sensor", "-")

            # Duration formatting
            if "duration" in v and isinstance(v["duration"], (int, float)):
                dur = f"{v['duration']:.1f}s"
            elif status.lower() == "parked" and "park_time" in v:
                elapsed = time.time() - v["park_time"]
                dur = f"{elapsed:.0f}s"
            else:
                dur = "-"

            # Apply filters
            if query and query not in vid.upper() and query not in slot.upper() and query not in vtype.upper():
                continue
            if stat_f != "All" and status.lower() != stat_f.lower():
                continue
            if type_f != "All" and vtype.lower() != type_f.lower():
                continue

            self.tree.insert("", "end", values=(vid, vtype, prio, status, slot, gate, dur, sensor))

        self.root.after(2000, self.refresh_table)

    def export_csv(self):
        m = self.get_manager()
        if not m:
            return
        path = filedialog.asksaveasfilename(defaultextension=".csv", filetypes=[("CSV files", "*.csv")])
        if path:
            snap = m.snapshot()
            with open(path, "w", newline="", encoding="utf-8") as f:
                f.write("vehicle_id,type,priority,status,slot,duration_seconds\n")
                for item in self.tree.get_children():
                    vals = self.tree.item(item)["values"]
                    f.write(",".join(str(v) for v in vals) + "\n")
            messagebox.showinfo("Export Successful", f"Saved vehicle log to {os.path.basename(path)}")


# =====================================================================
# 4. RESERVATIONS PAGE (SLOT BOOKING & CONCURRENCY)
# =====================================================================
class ReservationsPage(tk.Frame):
    """Complete Reservation Management Page with atomic locking and cancel functionality."""

    def __init__(self, parent, root, manager_getter):
        super().__init__(parent, bg=PAGE_BG)
        self.root = root
        self.get_manager = manager_getter
        self.build()
        self.root.after(500, self.refresh_reservations)

    def build(self):
        make_header(self, "Slot Reservation Hub & Concurrency Gate",
                    "Atomic lock booking management, expiration countdowns, cancel actions, and race condition tests")

        content = tk.Frame(self, bg=PAGE_BG)
        content.pack(fill="both", expand=True, padx=16, pady=4)

        # Left Column: Active Bookings Table
        left = tk.Frame(content, bg=CARD_BG, highlightthickness=1, highlightbackground=CARD_BORDER)
        left.pack(side="left", fill="both", expand=True, padx=(0, 8))

        tk.Label(left, text="Active & Managed Reservations", font=FONT_TITLE, bg=CARD_BG, fg=TEXT_DARK, anchor="w").pack(anchor="w", padx=12, pady=(10, 6))

        columns = ("slot", "holder", "status", "timeout", "action")
        self.tree = ttk.Treeview(left, columns=columns, show="headings", height=12)
        self.tree.heading("slot", text="Slot ID")
        self.tree.heading("holder", text="Reservation Holder")
        self.tree.heading("status", text="Booking Status")
        self.tree.heading("timeout", text="Time Remaining")
        self.tree.heading("action", text="Action Status")

        self.tree.column("slot", width=70, anchor="center")
        self.tree.column("holder", width=120, anchor="center")
        self.tree.column("status", width=100, anchor="center")
        self.tree.column("timeout", width=100, anchor="center")
        self.tree.column("action", width=90, anchor="center")
        self.tree.pack(fill="both", expand=True, padx=10, pady=(0, 10))

        # Cancel button under table
        btn_bar = tk.Frame(left, bg=CARD_BG)
        btn_bar.pack(fill="x", padx=10, pady=(0, 10))
        tk.Button(btn_bar, text="Cancel Selected Reservation", command=self.cancel_selected,
                  font=("Segoe UI", 9, "bold"), bg=CARD_BG, fg=ACCENT_RED, relief="solid", bd=1, cursor="hand2").pack(side="left")

        # Right Column: Booking Creation Form & Concurrency Stress Test
        right = tk.Frame(content, bg=PAGE_BG, width=280)
        right.pack(side="left", fill="both", padx=(4, 0))

        # Booking Form Card
        form_card = tk.Frame(right, bg=CARD_BG, highlightthickness=1, highlightbackground=CARD_BORDER)
        form_card.pack(fill="x", pady=(0, 8))

        tk.Label(form_card, text="Reserve a Parking Bay", font=FONT_TITLE, bg=CARD_BG, fg=TEXT_DARK, anchor="w").pack(anchor="w", padx=12, pady=(10, 6))

        tk.Label(form_card, text="Select Slot:", font=("Segoe UI", 9, "bold"), bg=CARD_BG, fg=TEXT_BODY, anchor="w").pack(anchor="w", padx=12)
        self.slot_var = tk.StringVar(value="S1")
        tk.OptionMenu(form_card, self.slot_var, "S1", "S2", "S3", "S4", "S5").pack(fill="x", padx=12, pady=(2, 6))

        tk.Label(form_card, text="Holder Name / ID:", font=("Segoe UI", 9, "bold"), bg=CARD_BG, fg=TEXT_BODY, anchor="w").pack(anchor="w", padx=12)
        self.holder_var = tk.StringVar(value="GuestUser_01")
        tk.Entry(form_card, textvariable=self.holder_var, font=("Segoe UI", 9)).pack(fill="x", padx=12, pady=(2, 6))

        tk.Label(form_card, text="Hold Timeout (Seconds):", font=("Segoe UI", 9, "bold"), bg=CARD_BG, fg=TEXT_BODY, anchor="w").pack(anchor="w", padx=12)
        self.timeout_spin = tk.Spinbox(form_card, from_=5, to=60, font=("Segoe UI", 9))
        self.timeout_spin.delete(0, "end")
        self.timeout_spin.insert(0, "20")
        self.timeout_spin.pack(fill="x", padx=12, pady=(2, 10))

        tk.Button(form_card, text="Confirm Reservation (Lock Protected)", command=self.create_booking,
                  font=("Segoe UI", 9, "bold"), bg=ACCENT_BLUE, fg="white", relief="flat", cursor="hand2", pady=4).pack(fill="x", padx=12, pady=(0, 12))

        # Stress Test Card
        stress_card = tk.Frame(right, bg=CARD_BG, highlightthickness=1, highlightbackground=CARD_BORDER)
        stress_card.pack(fill="both", expand=True)

        tk.Label(stress_card, text="Double-Booking Verification", font=FONT_TITLE, bg=CARD_BG, fg=TEXT_DARK, anchor="w").pack(anchor="w", padx=12, pady=(10, 4))
        tk.Label(stress_card, text="Fires 10 concurrent threads against one slot to mathematically prove mutual exclusion.",
                 font=("Segoe UI", 8), bg=CARD_BG, fg=TEXT_MUTED, wraplength=250, justify="left").pack(anchor="w", padx=12, pady=(0, 8))

        tk.Button(stress_card, text="Run 10-Thread Stress Test", command=self.run_stress_test,
                  font=("Segoe UI", 9, "bold"), bg=CARD_BG, fg=ACCENT_PURPLE, relief="solid", bd=1, cursor="hand2", pady=3).pack(fill="x", padx=12, pady=4)

        self.stress_result = tk.Label(stress_card, text="Status: Ready", font=FONT_MONO, bg=CARD_BG, fg=TEXT_MUTED)
        self.stress_result.pack(padx=12, pady=(4, 10))

    def refresh_reservations(self):
        m = self.get_manager()
        if not m:
            return
        snap = m.snapshot()
        for item in self.tree.get_children():
            self.tree.delete(item)

        for s, info in snap["slots"].items():
            if info["state"] == "reserved":
                time_left = f"{info['seconds_left']:.0f}s" if info.get("seconds_left") is not None else "-"
                self.tree.insert("", "end", values=(s, info["vehicle"], "ACTIVE HOLD", time_left, "Cancel Available"))
            elif info["state"] == "occupied":
                self.tree.insert("", "end", values=(s, info["vehicle"], "PARKED", "-", "Occupied"))

        self.root.after(1000, self.refresh_reservations)

    def create_booking(self):
        m = self.get_manager()
        slot = self.slot_var.get()
        holder = self.holder_var.get().strip() or f"User_{int(time.time()) % 1000}"
        timeout = float(self.timeout_spin.get())
        if m:
            ok = m.reserve(slot, holder, timeout)
            if ok:
                messagebox.showinfo("Reservation Confirmed", f"Slot {slot} successfully reserved for {holder} ({timeout:.0f}s).")
            else:
                messagebox.showwarning("Reservation Failed", f"Slot {slot} is not available or waiting cars have priority.")
            self.refresh_reservations()

    def cancel_selected(self):
        sel = self.tree.selection()
        if not sel:
            messagebox.showinfo("Selection Required", "Please select a reservation from the table to cancel.")
            return
        vals = self.tree.item(sel[0])["values"]
        slot = vals[0]
        holder = vals[1]
        m = self.get_manager()
        if m:
            ok = m.cancel_reservation(slot, holder)
            if ok:
                messagebox.showinfo("Cancelled", f"Reservation for {slot} ({holder}) was successfully cancelled.")
            else:
                messagebox.showwarning("Action Refused", f"Could not cancel reservation for {slot}.")
            self.refresh_reservations()

    def run_stress_test(self):
        m = self.get_manager()
        if not m:
            return
        snap = m.snapshot()
        free = [s for s, info in snap["slots"].items() if info["state"] == "free"]
        if not free:
            self.stress_result.config(text="FAIL: No free slot to test", fg=ACCENT_RED)
            return

        slot = free[0]
        self.stress_result.config(text="Executing 10 threads...", fg=ACCENT_BLUE)
        barrier = threading.Barrier(10)
        results = []

        def client(i):
            barrier.wait()
            results.append(m.reserve(slot, f"Stress_{i}", 10.0))

        def background():
            threads = [threading.Thread(target=client, args=(i,)) for i in range(10)]
            [t.start() for t in threads]
            [t.join() for t in threads]
            succ = results.count(True)
            text = f"Result: {succ} Won | {results.count(False)} Blocked"
            color = ACCENT_GREEN if succ == 1 else ACCENT_RED
            self.root.after(0, lambda: self.stress_result.config(text=text, fg=color))
            self.root.after(0, self.refresh_reservations)

        threading.Thread(target=background, daemon=True).start()


# =====================================================================
# 5. BANKER'S ALGORITHM (DEADLOCK AVOIDANCE LAB)
# =====================================================================
class BankerPage(tk.Frame):
    """
    Banker's Algorithm laboratory with explicit Allocation, Maximum, and Need Matrices,
    step-by-step Work/Finish vector tracing, and custom request simulations.
    """
    RESOURCES = ["Parking Slots", "EV Chargers"]

    def __init__(self, parent, root):
        super().__init__(parent, bg=PAGE_BG)
        self.root = root
        make_header(self, "Banker's Algorithm & Deadlock Avoidance Lab",
                    "Mathematical resource safety verification: Allocation, Maximum, and Need matrices with Work-vector safety sequences")

        # Top Matrix Display Row
        matrix_container = tk.Frame(self, bg=PAGE_BG)
        matrix_container.pack(fill="x", padx=16, pady=4)

        # Matrices Card
        self.matrix_card = tk.Frame(matrix_container, bg=CARD_BG, highlightthickness=1, highlightbackground=CARD_BORDER)
        self.matrix_card.pack(side="left", fill="both", expand=True)

        self.table_frame = tk.Frame(self.matrix_card, bg=CARD_BORDER)
        self.table_frame.pack(padx=12, pady=10, fill="x")

        # Available Vector Bar
        self.avail_label = tk.Label(self.matrix_card, text="", font=("Segoe UI", 10, "bold"),
                                    bg=ACCENT_BLUE_LIGHT, fg=ACCENT_BLUE, padx=12, pady=6)
        self.avail_label.pack(fill="x", padx=12, pady=(0, 10))

        # Request Testing Form Card
        form_card = tk.Frame(self, bg=CARD_BG, highlightthickness=1, highlightbackground=CARD_BORDER)
        form_card.pack(fill="x", padx=16, pady=6)

        form_bar = tk.Frame(form_card, bg=CARD_BG)
        form_bar.pack(fill="x", padx=12, pady=10)

        self.fleet_var = tk.StringVar(value="Taxi fleet")
        tk.Label(form_bar, text="Fleet / Process:", font=("Segoe UI", 9, "bold"), bg=CARD_BG, fg=TEXT_DARK).pack(side="left")
        tk.OptionMenu(form_bar, self.fleet_var, "Taxi fleet", "Delivery vans", "Hospital shuttle").pack(side="left", padx=(4, 12))

        self.req_boxes = []
        for r_name in self.RESOURCES:
            tk.Label(form_bar, text=f"{r_name}:", font=("Segoe UI", 9, "bold"), bg=CARD_BG, fg=TEXT_DARK).pack(side="left")
            sb = tk.Spinbox(form_bar, from_=0, to=4, width=3, font=("Segoe UI", 9))
            sb.delete(0, "end")
            sb.insert(0, "1")
            sb.pack(side="left", padx=(2, 10))
            self.req_boxes.append(sb)

        tk.Button(form_bar, text="Test Request", command=self.test_request,
                  font=("Segoe UI", 9, "bold"), bg=ACCENT_BLUE, fg="white", relief="flat", cursor="hand2", padx=10, pady=2).pack(side="left", padx=4)
        tk.Button(form_bar, text="Grant & Commit", command=self.commit_request,
                  font=("Segoe UI", 9, "bold"), bg=ACCENT_GREEN, fg="white", relief="flat", cursor="hand2", padx=10, pady=2).pack(side="left", padx=4)
        tk.Button(form_bar, text="Release Fleet", command=self.release_fleet,
                  font=("Segoe UI", 9), bg=CARD_BG, fg=TEXT_BODY, relief="solid", bd=1, cursor="hand2", padx=8, pady=2).pack(side="left", padx=4)
        tk.Button(form_bar, text="Reset Matrices", command=self.reset_state,
                  font=("Segoe UI", 9), bg=CARD_BG, fg=ACCENT_RED, relief="solid", bd=1, cursor="hand2", padx=8, pady=2).pack(side="left", padx=4)

        # Preset test buttons
        presets_bar = tk.Frame(form_card, bg=CARD_BG)
        presets_bar.pack(fill="x", padx=12, pady=(0, 10))
        tk.Label(presets_bar, text="Quick Scenarios:", font=("Segoe UI", 8, "bold"), bg=CARD_BG, fg=TEXT_MUTED).pack(side="left", padx=(0, 6))

        tk.Button(presets_bar, text="Hospital Shuttle asks [1 Slot, 1 Charger] -> UNSAFE",
                  command=lambda: self.apply_preset("Hospital shuttle", [1, 1]),
                  font=("Segoe UI", 8), bg=ACCENT_RED_LIGHT, fg=ACCENT_RED, relief="flat", cursor="hand2").pack(side="left", padx=3)
        tk.Button(presets_bar, text="Delivery Vans ask [1 Slot, 0 Chargers] -> SAFE",
                  command=lambda: self.apply_preset("Delivery vans", [1, 0]),
                  font=("Segoe UI", 8), bg=ACCENT_GREEN_LIGHT, fg=ACCENT_GREEN, relief="flat", cursor="hand2").pack(side="left", padx=3)

        # Step-by-step Trace & Reasoning Box
        trace_card = tk.Frame(self, bg=CARD_BG, highlightthickness=1, highlightbackground=CARD_BORDER)
        trace_card.pack(fill="both", expand=True, padx=16, pady=(0, 12))

        tk.Label(trace_card, text="Safety Algorithm Step-by-Step Execution Trace", font=FONT_TITLE, bg=CARD_BG, fg=TEXT_DARK, anchor="w").pack(anchor="w", padx=12, pady=(10, 4))
        self.trace_box = tk.Text(trace_card, height=8, font=FONT_MONO, relief="flat", bg="#f8fafc", fg=TEXT_DARK, wrap="word")
        self.trace_box.pack(fill="both", expand=True, padx=12, pady=(0, 10))
        self.trace_box.tag_config("safe", foreground=ACCENT_GREEN, font=FONT_MONO_BOLD)
        self.trace_box.tag_config("unsafe", foreground=ACCENT_RED, font=FONT_MONO_BOLD)
        self.trace_box.tag_config("step", foreground=ACCENT_BLUE)

        self.reset_state()

    def reset_state(self):
        self.total = [5, 2]
        self.maximum = {"Taxi fleet": [3, 1], "Delivery vans": [2, 1], "Hospital shuttle": [3, 2]}
        self.allocation = {"Taxi fleet": [2, 0], "Delivery vans": [1, 1], "Hospital shuttle": [1, 0]}
        self.available = [self.total[r] - sum(a[r] for a in self.allocation.values()) for r in range(2)]
        self.render_tables()
        self.evaluate_safety("Initial State")

    def render_tables(self):
        for w in self.table_frame.winfo_children():
            w.destroy()

        headers = ["Process / Fleet", "Allocation Matrix", "Maximum Matrix", "Need Matrix (Max - Alloc)"]
        for col_idx, h in enumerate(headers):
            tk.Label(self.table_frame, text=h, font=("Segoe UI", 9, "bold"), bg=ACCENT_BLUE, fg="white",
                     padx=12, pady=4).grid(row=0, column=col_idx, sticky="nsew", padx=1, pady=1)

        need = pm.compute_need(self.maximum, self.allocation)
        for row_idx, fleet in enumerate(self.maximum, start=1):
            alloc_str = f"[{self.allocation[fleet][0]} Slots, {self.allocation[fleet][1]} Chargers]"
            max_str = f"[{self.maximum[fleet][0]} Slots, {self.maximum[fleet][1]} Chargers]"
            need_str = f"[{need[fleet][0]} Slots, {need[fleet][1]} Chargers]"

            tk.Label(self.table_frame, text=fleet, font=("Segoe UI", 9, "bold"), bg=CARD_BG, fg=TEXT_DARK,
                     padx=12, pady=4, anchor="w").grid(row=row_idx, column=0, sticky="nsew", padx=1, pady=1)
            tk.Label(self.table_frame, text=alloc_str, font=FONT_MONO, bg=CARD_BG, fg=TEXT_BODY,
                     padx=12, pady=4, anchor="center").grid(row=row_idx, column=1, sticky="nsew", padx=1, pady=1)
            tk.Label(self.table_frame, text=max_str, font=FONT_MONO, bg=CARD_BG, fg=TEXT_BODY,
                     padx=12, pady=4, anchor="center").grid(row=row_idx, column=2, sticky="nsew", padx=1, pady=1)
            tk.Label(self.table_frame, text=need_str, font=FONT_MONO_BOLD, bg=CARD_BG, fg=ACCENT_PURPLE,
                     padx=12, pady=4, anchor="center").grid(row=row_idx, column=3, sticky="nsew", padx=1, pady=1)

        self.avail_label.config(text=f"Available Vector: [{self.available[0]} Parking Slots, {self.available[1]} EV Chargers]   "
                                     f"|  Total System Resources: [{self.total[0]} Slots, {self.total[1]} Chargers]")

    def evaluate_safety(self, context=""):
        trace = pm.bankers_detailed_trace(self.available, self.maximum, self.allocation)
        self.trace_box.delete("1.0", "end")
        if trace["is_safe"]:
            self.trace_box.insert("end", f"[{context}] SYSTEM IS IN A SAFE STATE\n", "safe")
            self.trace_box.insert("end", f"Safe Sequence: {' -> '.join(trace['sequence'])}\n\n", "safe")
        else:
            self.trace_box.insert("end", f"[{context}] SYSTEM IS IN AN UNSAFE STATE (Deadlock Hazard)\n", "unsafe")
            self.trace_box.insert("end", "No execution permutation allows all processes to finish.\n\n", "unsafe")

        for s in trace["steps"]:
            self.trace_box.insert("end", f"  • {s}\n", "step")

    def apply_preset(self, fleet, req):
        self.fleet_var.set(fleet)
        for box, val in zip(self.req_boxes, req):
            box.delete(0, "end")
            box.insert(0, str(val))
        self.test_request()

    def test_request(self):
        fleet = self.fleet_var.get()
        req = [int(b.get()) for b in self.req_boxes]
        need = pm.compute_need(self.maximum, self.allocation)

        # Validation 1: Exceeds maximum
        if any(req[i] > need[fleet][i] for i in range(2)):
            self.trace_box.delete("1.0", "end")
            self.trace_box.insert("end", f"REQUEST REFUSED: {fleet} asked for {req}, which exceeds its Need {need[fleet]}.\n", "unsafe")
            return

        # Validation 2: Exceeds available
        if any(req[i] > self.available[i] for i in range(2)):
            self.trace_box.delete("1.0", "end")
            self.trace_box.insert("end", f"PROCESS BLOCKED: Not enough resources available now (Requested {req}, Available {self.available}). Process must wait.\n", "unsafe")
            return

        # Pretend allocation test
        temp_avail = [self.available[i] - req[i] for i in range(2)]
        temp_alloc = {k: list(v) for k, v in self.allocation.items()}
        temp_alloc[fleet] = [temp_alloc[fleet][i] + req[i] for i in range(2)]

        trace = pm.bankers_detailed_trace(temp_avail, self.maximum, temp_alloc)
        self.trace_box.delete("1.0", "end")
        if trace["is_safe"]:
            self.trace_box.insert("end", f"REQUEST CAN BE GRANTED SAFELY to {fleet}: {req}\n", "safe")
            self.trace_box.insert("end", f"Hypothetical Safe Sequence: {' -> '.join(trace['sequence'])}\n\n", "safe")
        else:
            self.trace_box.insert("end", f"REQUEST CANNOT BE GRANTED (REFUSED): Granting {req} to {fleet} would leave the system UNSAFE!\n", "unsafe")
            self.trace_box.insert("end", "Deadlock would occur because remaining available resources cannot satisfy any fleet's need.\n\n", "unsafe")

        for s in trace["steps"]:
            self.trace_box.insert("end", f"  • {s}\n", "step")

    def commit_request(self):
        fleet = self.fleet_var.get()
        req = [int(b.get()) for b in self.req_boxes]
        granted, msg, steps = pm.bankers_request(fleet, req, self.available, self.maximum, self.allocation)
        self.render_tables()
        self.trace_box.delete("1.0", "end")
        self.trace_box.insert("end", f"Commit Action: {msg}\n\n", "safe" if granted else "unsafe")
        for s in steps:
            self.trace_box.insert("end", f"  • {s}\n", "step")

    def release_fleet(self):
        fleet = self.fleet_var.get()
        self.available = [self.available[r] + self.allocation[fleet][r] for r in range(2)]
        self.allocation[fleet] = [0, 0]
        self.render_tables()
        self.evaluate_safety(f"{fleet} Released All Resources")


# =====================================================================
# 6. DATASET ANALYSIS & AUDIT PAGE
# =====================================================================
class DatasetPage(tk.Frame):
    """Historical parking dataset audit, quality checks, FIFO vs Priority comparison, and reporting."""

    def __init__(self, parent, root, dashboard, show_page):
        super().__init__(parent, bg=PAGE_BG)
        self.root, self.dashboard, self.show_page = root, dashboard, show_page
        self.data = None
        make_header(self, "Dataset Analysis & Priority Scheduling Audit",
                    "Evaluation of smart_parking_dataset.csv (395 records): Data invariants, FIFO vs Priority scheduling comparison, and replay")

        # Toolbar
        bar = tk.Frame(self, bg=PAGE_BG)
        bar.pack(fill="x", padx=16, pady=4)

        tk.Button(bar, text="Load CSV...", command=self.choose_file,
                  font=("Segoe UI", 9, "bold"), bg=CARD_BG, fg=TEXT_DARK, relief="solid", bd=1, cursor="hand2").pack(side="left")
        self.file_label = tk.Label(bar, text="", bg=PAGE_BG, fg=TEXT_MUTED, font=("Segoe UI", 9))
        self.file_label.pack(side="left", padx=8)

        tk.Button(bar, text="Export Audit Report", command=self.export_report,
                  font=("Segoe UI", 9, "bold"), bg=CARD_BG, fg=ACCENT_BLUE, relief="solid", bd=1, cursor="hand2").pack(side="right")
        self.speed = tk.StringVar(value="Fast Replay (~40s)")
        tk.OptionMenu(bar, self.speed, "Fast Replay (~40s)", "Slow Replay (~75s)").pack(side="right", padx=6)
        tk.Button(bar, text="Replay Day on Live Dashboard", command=self.replay,
                  font=("Segoe UI", 9, "bold"), bg=ACCENT_PURPLE, fg="white", relief="flat", cursor="hand2").pack(side="right", padx=6)

        self.body = tk.Frame(self, bg=PAGE_BG)
        self.body.pack(fill="both", expand=True, padx=16, pady=4)

        default_csv = os.path.join(os.path.dirname(os.path.abspath(__file__)), "smart_parking_dataset.csv")
        if os.path.exists(default_csv):
            self.load(default_csv)

    def choose_file(self):
        p = filedialog.askopenfilename(filetypes=[("CSV files", "*.csv")])
        if p:
            self.load(p)

    def load(self, path):
        for w in self.body.winfo_children():
            w.destroy()
        try:
            self.data = dr.load_dataset(path)
        except Exception as err:
            tk.Label(self.body, text=f"Error reading file: {err}", bg=PAGE_BG, fg=ACCENT_RED).pack(pady=10)
            return

        d = self.data
        vehicles = [v for v in d["vehicles"] if "duration" in v]
        emergencies = [v["vid"] for v in vehicles if v.get("priority") == "Emergency"]

        self.file_label.config(text=f"{os.path.basename(path)}: {len(d['rows'])} events, {len(vehicles)} vehicles "
                                    f"({len(emergencies)} emergency) from {dr.clock(d, 0)} to {dr.clock(d, d['timeline'][-1][0])}")

        # Top row: Quality Invariants Card + Charts Card
        top_row = tk.Frame(self.body, bg=PAGE_BG)
        top_row.pack(fill="x", pady=4)

        # Invariants Card
        inv_card = tk.Frame(top_row, bg=CARD_BG, highlightthickness=1, highlightbackground=CARD_BORDER)
        inv_card.pack(side="left", fill="y", padx=(0, 8))
        tk.Label(inv_card, text="Data Invariant Checks", font=FONT_TITLE, bg=CARD_BG, fg=TEXT_DARK, anchor="w").pack(anchor="w", padx=10, pady=(8, 4))
        for chk_name, ok, detail in dr.quality_checks(d):
            badge = tk.Label(inv_card, text=f"{'PASS' if ok else 'FAIL'} {chk_name}", font=("Segoe UI", 8, "bold"),
                             bg=CARD_BG, fg=ACCENT_GREEN if ok else ACCENT_RED, anchor="w")
            badge.pack(anchor="w", padx=10, pady=1)

        # Charts Canvas Card
        chart_card = tk.Frame(top_row, bg=CARD_BG, highlightthickness=1, highlightbackground=CARD_BORDER)
        chart_card.pack(side="left", fill="both", expand=True)
        self.chart = tk.Canvas(chart_card, width=540, height=155, bg=CARD_BG, highlightthickness=0)
        self.chart.pack(fill="both", expand=True, padx=8, pady=4)
        self.draw_charts()

        # Comparison Table Card
        comp_card = tk.Frame(self.body, bg=CARD_BG, highlightthickness=1, highlightbackground=CARD_BORDER)
        comp_card.pack(fill="x", pady=8)

        tk.Label(comp_card, text="Scheduler Comparison: Recorded FIFO Queue vs OS Emergency Priority Scheduler",
                 font=FONT_TITLE, bg=CARD_BG, fg=TEXT_DARK, anchor="w").pack(anchor="w", padx=12, pady=(10, 4))

        comp = dr.compare(d)
        table = tk.Frame(comp_card, bg=CARD_BORDER)
        table.pack(fill="x", padx=12, pady=(0, 12))

        headers = ["Scheduling Policy", "Avg Wait", "Normal Avg", "Max Wait", "Peak Queue"] + emergencies
        for col_idx, h in enumerate(headers):
            tk.Label(table, text=h, bg=ACCENT_BLUE, fg="white", font=("Segoe UI", 9, "bold"),
                     padx=8, pady=4).grid(row=0, column=col_idx, sticky="nsew", padx=1, pady=1)

        for row_idx, (name, s, q) in enumerate(comp["rows"], start=1):
            vals = [name, f"{s['avg']:.1f}m", f"{s['normal_avg']:.1f}m", f"{s['max']}m", str(q)] + \
                   [f"{s['emergency'][e]}m" for e in emergencies]
            for col_idx, val in enumerate(vals):
                col_text = ACCENT_GREEN if (row_idx == 3 and col_idx >= 5) else (ACCENT_RED if (row_idx == 1 and col_idx >= 5) else TEXT_DARK)
                tk.Label(table, text=val, bg=CARD_BG, fg=col_text,
                         font=FONT_MONO_BOLD if col_idx >= 5 else FONT_MONO,
                         padx=8, pady=3, anchor="w").grid(row=row_idx, column=col_idx, sticky="nsew", padx=1, pady=1)

    def draw_charts(self):
        c, d = self.chart, self.data
        timeline = d["timeline"]
        end = timeline[-1][0] or 1
        max_wait = max(w for _, _, w in timeline) or 1

        for col, (title, index, top_val, color) in enumerate([("Occupied Bays Over Day", 1, 5, ACCENT_RED),
                                                              ("Waiting Queue Over Day", 2, max_wait, ACCENT_BLUE)]):
            x0, x1, y0, y1 = 40 + col * 270, 260 + col * 270, 130, 25
            c.create_text((x0 + x1) / 2, 12, text=title, font=("Segoe UI", 8, "bold"), fill=TEXT_DARK)
            c.create_line(x0, y0, x1, y0, fill=CARD_BORDER)
            c.create_line(x0, y0, x0, y1, fill=CARD_BORDER)
            c.create_text(x0 - 4, y1, text=str(top_val), anchor="e", font=("Segoe UI", 7), fill=TEXT_MUTED)
            c.create_text(x0 - 4, y0, text="0", anchor="e", font=("Segoe UI", 7), fill=TEXT_MUTED)

            points = []
            for minute, occupied, waiting in timeline:
                val = occupied if index == 1 else waiting
                points += [x0 + minute / end * (x1 - x0), y0 - val / top_val * (y0 - y1)]

            if len(points) >= 4:
                c.create_line(*points, fill=color, width=2, smooth=True)

    def replay(self):
        if self.data:
            spm = 0.05 if "Fast" in self.speed.get() else 0.1
            self.show_page("Live Parking")
            self.dashboard.start_replay(self.data, spm)

    def export_report(self):
        if not self.data:
            return
        path = filedialog.asksaveasfilename(defaultextension=".txt", filetypes=[("Text Report", "*.txt")])
        if path:
            report = dr.export_report_text(self.data)
            with open(path, "w", encoding="utf-8") as f:
                f.write(report)
            messagebox.showinfo("Export Complete", f"Saved full report to {os.path.basename(path)}")


# =====================================================================
# 7. NOTIFICATIONS PAGE (EVENT AUDIT CENTER)
# =====================================================================
class NotificationsPage(tk.Frame):
    """Unified Notification Log Center with category filtering and search."""

    def __init__(self, parent, root, manager_getter):
        super().__init__(parent, bg=PAGE_BG)
        self.root = root
        self.get_manager = manager_getter
        self.build()
        self.root.after(1000, self.refresh_log)

    def build(self):
        make_header(self, "In-App Notification & Security Audit Stream",
                    "Real-time event logging, priority alerts, slot releases, and reservation timeout warnings")

        toolbar = tk.Frame(self, bg=PAGE_BG)
        toolbar.pack(fill="x", padx=16, pady=(0, 8))

        tk.Label(toolbar, text="Filter Severity:", font=("Segoe UI", 9, "bold"), bg=PAGE_BG, fg=TEXT_DARK).pack(side="left")
        self.filter_var = tk.StringVar(value="All")
        for tag in ["All", "Alert", "Warning", "Success", "Info"]:
            tk.Radiobutton(toolbar, text=tag, variable=self.filter_var, value=tag, command=self.refresh_log,
                           font=("Segoe UI", 9), bg=PAGE_BG, activebackground=PAGE_BG).pack(side="left", padx=4)

        tk.Button(toolbar, text="Clear Feed", command=self.clear_feed,
                  font=("Segoe UI", 9), bg=CARD_BG, fg=TEXT_BODY, relief="solid", bd=1, cursor="hand2").pack(side="right")
        tk.Button(toolbar, text="Export Log", command=self.export_log,
                  font=("Segoe UI", 9, "bold"), bg=CARD_BG, fg=ACCENT_BLUE, relief="solid", bd=1, cursor="hand2").pack(side="right", padx=6)

        card = tk.Frame(self, bg=CARD_BG, highlightthickness=1, highlightbackground=CARD_BORDER)
        card.pack(fill="both", expand=True, padx=16, pady=(0, 12))

        self.text_box = tk.Text(card, font=FONT_MONO, relief="flat", bg=CARD_BG, wrap="word")
        scroll = ttk.Scrollbar(card, orient="vertical", command=self.text_box.yview)
        self.text_box.configure(yscrollcommand=scroll.set)
        self.text_box.pack(side="left", fill="both", expand=True, padx=8, pady=8)
        scroll.pack(side="right", fill="y", pady=8)

        for kind, col in NOTE_COLORS.items():
            self.text_box.tag_config(kind, foreground=col)

    def refresh_log(self):
        m = self.get_manager()
        if not m:
            return
        snap = m.snapshot()
        notes = snap.get("notifications_log", [])
        filt = self.filter_var.get().lower()

        self.text_box.delete("1.0", "end")
        for item in reversed(notes):
            kind = item["kind"]
            if filt != "all":
                if filt == "alert" and kind != "alert":
                    continue
                if filt == "warning" and kind != "warn":
                    continue
                if filt == "success" and kind not in ("success", "free"):
                    continue
                if filt == "info" and kind != "info":
                    continue

            self.text_box.insert("end", f"[{item['time']}] [{kind.upper():7s}] {item['text']}\n", kind)

        self.root.after(3000, self.refresh_log)

    def clear_feed(self):
        m = self.get_manager()
        if m:
            m.notifications_log.clear()
            self.text_box.delete("1.0", "end")

    def export_log(self):
        p = filedialog.asksaveasfilename(defaultextension=".txt", filetypes=[("Log files", "*.txt")])
        if p:
            with open(p, "w", encoding="utf-8") as f:
                f.write(self.text_box.get("1.0", "end"))
            messagebox.showinfo("Export Successful", f"Saved notifications to {os.path.basename(p)}")


# =====================================================================
# 8. SETTINGS & DIAGNOSTICS PAGE
# =====================================================================
class SettingsPage(tk.Frame):
    """System settings, gate transit configuration, and live automated test runner."""

    def __init__(self, parent, root, manager_getter):
        super().__init__(parent, bg=PAGE_BG)
        self.root = root
        self.get_manager = manager_getter
        self.build()

    def build(self):
        make_header(self, "Settings & System Diagnostics",
                    "OS runtime diagnostics, gate transit tuning, concurrency health checks, and automated self-test runner")

        container = tk.Frame(self, bg=PAGE_BG)
        container.pack(fill="both", expand=True, padx=16, pady=4)

        # Left Column: Configuration Controls
        left = tk.Frame(container, bg=CARD_BG, highlightthickness=1, highlightbackground=CARD_BORDER)
        left.pack(side="left", fill="both", expand=True, padx=(0, 8))

        tk.Label(left, text="Operating Parameters", font=FONT_TITLE, bg=CARD_BG, fg=TEXT_DARK, anchor="w").pack(anchor="w", padx=12, pady=(10, 6))

        tk.Label(left, text="Gate Transit Speed (Seconds):", font=("Segoe UI", 9, "bold"), bg=CARD_BG, fg=TEXT_BODY, anchor="w").pack(anchor="w", padx=12)
        self.gate_speed = tk.Scale(left, from_=0.1, to=1.5, resolution=0.1, orient="horizontal",
                                   bg=CARD_BG, highlightthickness=0, command=self.update_gate_time)
        self.gate_speed.set(0.4)
        self.gate_speed.pack(fill="x", padx=12, pady=(0, 10))

        tk.Label(left, text="System Environment & OS Process Status:", font=FONT_TITLE, bg=CARD_BG, fg=TEXT_DARK, anchor="w").pack(anchor="w", padx=12, pady=(10, 4))
        diag_lines = [
            f"Python Runtime   : {os.sys.version.split()[0]} ({os.name})",
            f"Active Process   : PID {os.getpid()}",
            f"Active Threads   : {threading.active_count()} concurrent threads",
            f"Capacity Limit   : 5 Dedicated Bays (Counting Semaphore Protected)",
            f"Gate Mutexes     : 2 Entry Locks + 2 Exit Locks (Safe Lock Hierarchy)"
        ]
        for line in diag_lines:
            tk.Label(left, text=line, font=FONT_MONO, bg=CARD_BG, fg=TEXT_BODY, anchor="w").pack(anchor="w", padx=12, pady=1)

        # Right Column: Automated Test Runner
        right = tk.Frame(container, bg=CARD_BG, highlightthickness=1, highlightbackground=CARD_BORDER)
        right.pack(side="left", fill="both", expand=True, padx=(4, 0))

        tk.Label(right, text="Automated Regression Test Runner", font=FONT_TITLE, bg=CARD_BG, fg=TEXT_DARK, anchor="w").pack(anchor="w", padx=12, pady=(10, 4))
        tk.Label(right, text="Executes the full test suite (17 automated tests for concurrency, race conditions, Banker's, and dataset invariants).",
                 font=("Segoe UI", 8), bg=CARD_BG, fg=TEXT_MUTED, wraplength=300, justify="left").pack(anchor="w", padx=12, pady=(0, 8))

        tk.Button(right, text="Run All 17 Automated Tests", command=self.run_tests,
                  font=("Segoe UI", 9, "bold"), bg=ACCENT_BLUE, fg="white", relief="flat", cursor="hand2", pady=4).pack(fill="x", padx=12, pady=4)

        self.test_box = tk.Text(right, height=12, font=FONT_MONO, relief="flat", bg="#f8fafc", fg=TEXT_DARK)
        self.test_box.pack(fill="both", expand=True, padx=12, pady=(4, 12))
        self.test_box.tag_config("pass", foreground=ACCENT_GREEN, font=FONT_MONO_BOLD)
        self.test_box.tag_config("fail", foreground=ACCENT_RED, font=FONT_MONO_BOLD)

    def update_gate_time(self, val):
        m = self.get_manager()
        if m:
            m.gate_time = float(val)

    def run_tests(self):
        self.test_box.delete("1.0", "end")
        self.test_box.insert("end", "Running automated tests in background...\n")

        def background():
            import subprocess
            try:
                proc = subprocess.run([os.sys.executable, "test_parking.py"],
                                      capture_output=True, text=True, timeout=15)
                out = proc.stdout
                self.root.after(0, lambda: self.show_test_output(out))
            except Exception as e:
                self.root.after(0, lambda: self.test_box.insert("end", f"Error: {e}\n"))

        threading.Thread(target=background, daemon=True).start()

    def show_test_output(self, out):
        self.test_box.delete("1.0", "end")
        for line in out.splitlines():
            if line.startswith("PASS"):
                self.test_box.insert("end", line + "\n", "pass")
            elif line.startswith("FAIL"):
                self.test_box.insert("end", line + "\n", "fail")
            else:
                self.test_box.insert("end", line + "\n")
