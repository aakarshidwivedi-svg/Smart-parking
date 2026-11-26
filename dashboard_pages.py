"""
dashboard_pages.py - the three new pages of the Smart Parking Management System:

  DashboardPage : live parking lot with gates, reservations, emergency priority,
                  notifications and real-time statistics (uses parking_manager.py)
  DatasetPage   : analysis of smart_parking_dataset.csv and FIFO vs priority results
  BankerPage    : Banker's algorithm for fleet bookings (deadlock avoidance)

Only the main (window) thread draws. Vehicle threads send events through a
thread-safe queue.Queue, exactly like the original OS Scenarios page.
"""

import os
import queue
import threading
import time
import tkinter as tk
from tkinter import filedialog

import parking_manager as pm
import dataset_replay as dr

# Colours (same theme as the OS Scenarios page)
PAGE = "#f4f6f8"
CARD = "#ffffff"
GROUND = "#e3e8e4"
ASPHALT = "#6b7177"
DARK = "#263238"
MUTED = "#607d8b"
GREEN = "#2e7d32"
RED = "#c62828"
AMBER = "#f9a825"
BLUE = "#1565c0"
PURPLE = "#6a1b9a"
CAR_COLORS = ["#1e88e5", "#43a047", "#fdd835", "#e53935", "#ec407a", "#fb8c00", "#8e24aa", "#b0bec5"]
SLOT_STYLE = {"free": ("#e8f5e9", GREEN, "FREE"),
              "occupied": ("#ffebee", RED, ""),
              "reserved": ("#fff8e1", AMBER, "RESERVED")}
NOTE_COLORS = {"success": GREEN, "free": GREEN, "info": BLUE, "warn": "#e65100", "alert": RED}


def heading(parent, text, sub=""):
    tk.Label(parent, text=text, font=("Arial", 16, "bold"), bg=PAGE, fg=BLUE, anchor="w").pack(fill="x", padx=12, pady=(10, 0))
    if sub:
        tk.Label(parent, text=sub, font=("Arial", 10), bg=PAGE, fg=MUTED, anchor="w",
                 justify="left", wraplength=920).pack(fill="x", padx=12)


def draw_mini_car(canvas, x, y, color, label, tag, ambulance=False):
    """A small side-view car. All parts share one tag so the car moves as one."""
    body_color = "#fafafa" if ambulance else color
    canvas.create_oval(x - 22, y + 8, x + 22, y + 15, fill="#4a4f54", outline="", tags=tag)
    canvas.create_polygon(x - 22, y + 7, x - 22, y - 2, x - 15, y - 5, x - 9, y - 13, x + 8, y - 13,
                          x + 13, y - 5, x + 21, y - 2, x + 22, y + 7,
                          fill=body_color, outline=DARK, width=1, smooth=True, tags=tag)
    canvas.create_polygon(x - 8, y - 5, x - 6, y - 10, x, y - 10, x, y - 5, fill="#cfe8fc", outline="", tags=tag)
    canvas.create_polygon(x + 2, y - 5, x + 2, y - 10, x + 6, y - 10, x + 10, y - 5, fill="#cfe8fc", outline="", tags=tag)
    for wx in (x - 13, x + 13):
        canvas.create_oval(wx - 5, y + 2, wx + 5, y + 12, fill="#212121", outline="", tags=tag)
    if ambulance:
        canvas.create_rectangle(x - 3, y - 20, x + 3, y - 14, fill=RED, outline="", tags=tag)   # siren light
        canvas.create_text(x, y + 1, text="+", fill=RED, font=("Arial", 11, "bold"), tags=tag)
        canvas.create_text(x, y + 22, text=label, fill=RED, font=("Arial", 8, "bold"), tags=tag)
    else:
        text_color = DARK if color in ("#fdd835", "#b0bec5", "#fb8c00") else "white"
        canvas.create_text(x, y + 1, text=label, fill=text_color, font=("Arial", 8, "bold"), tags=tag)


# =====================================================================
# 1. LIVE DASHBOARD
# =====================================================================
class DashboardPage(tk.Frame):
    W, H = 660, 330
    LANE_Y = {"A": 80, "B": 190}

    def __init__(self, parent, root):
        super().__init__(parent, bg=PAGE)
        self.root = root
        self.events = queue.Queue()          # vehicle threads -> window thread
        self.generation = 0                  # events from an old (reset) lot are ignored
        self.cars = {}                       # vehicle -> drawing info
        self.leave_events = {}               # vehicle -> threading.Event (makes it leave early)
        self.counter = 0
        self.replay = None                   # replay information while a dataset replay runs
        self.speed = 12
        self.build()
        self.new_lot()
        self.root.after(50, self.poll)
        self.root.after(30, self.animate)
        self.root.after(500, self.tick)

    # ---------------- layout ----------------
    def build(self):
        top = tk.Frame(self, bg=PAGE)
        top.pack(fill="x")
        tk.Label(top, text="Live Parking Dashboard", font=("Arial", 16, "bold"), bg=PAGE, fg=BLUE).pack(side="left", padx=12, pady=(10, 0))
        self.mode_label = tk.Label(top, text="LIVE", font=("Arial", 11, "bold"), bg=GREEN, fg="white", padx=10)
        self.mode_label.pack(side="right", padx=12, pady=(12, 0))

        cards = tk.Frame(self, bg=PAGE)
        cards.pack(fill="x", padx=8, pady=6)
        self.card_values = {}
        for name, color in [("Total", DARK), ("Available", GREEN), ("Occupied", RED),
                            ("Reserved", AMBER), ("Waiting", BLUE), ("Served", PURPLE)]:
            box = tk.Frame(cards, bg=CARD, highlightthickness=1, highlightbackground="#cfd8dc")
            box.pack(side="left", expand=True, fill="x", padx=4)
            value = tk.Label(box, text="0", font=("Arial", 22, "bold"), bg=CARD, fg=color)
            value.pack(pady=(4, 0))
            tk.Label(box, text=name, font=("Arial", 10), bg=CARD, fg=MUTED).pack(pady=(0, 4))
            self.card_values[name] = value

        middle = tk.Frame(self, bg=PAGE)
        middle.pack(fill="x", padx=12)
        self.canvas = tk.Canvas(middle, width=self.W, height=self.H, bg=GROUND,
                                highlightthickness=1, highlightbackground="#b0bec5", cursor="hand2")
        self.canvas.pack(side="left")
        self.canvas.bind("<Button-1>", self.on_click)

        side = tk.Frame(middle, bg=PAGE)
        side.pack(side="left", fill="both", expand=True, padx=(10, 0))
        tk.Label(side, text="Waiting queue (priority order)", font=("Arial", 10, "bold"), bg=PAGE, fg=DARK, anchor="w").pack(fill="x")
        self.queue_box = tk.Text(side, height=6, width=34, font=("Consolas", 9), relief="solid", bd=1, bg=CARD, fg=DARK)
        self.queue_box.pack(fill="x")
        self.queue_box.tag_config("em", foreground=RED, font=("Consolas", 9, "bold"))
        tk.Label(side, text="Notifications", font=("Arial", 10, "bold"), bg=PAGE, fg=DARK, anchor="w").pack(fill="x", pady=(6, 0))
        self.notes = tk.Text(side, height=11, width=34, font=("Arial", 9), relief="solid", bd=1, bg=CARD, wrap="word")
        self.notes.pack(fill="both", expand=True)
        for kind, color in NOTE_COLORS.items():
            self.notes.tag_config(kind, foreground=color)

        controls = tk.Frame(self, bg=PAGE)
        controls.pack(fill="x", padx=12, pady=(8, 0))
        buttons = [("Car via Entry A", lambda: self.add_car("A")), ("Car via Entry B", lambda: self.add_car("B")),
                   ("Ambulance (priority)", self.add_ambulance), ("Rush hour: 6 cars", self.rush_hour),
                   ("Double-booking test", self.double_booking_test), ("Reset", self.reset)]
        self.buttons = []
        for text, cmd in buttons:
            b = tk.Button(controls, text=text, command=cmd, font=("Arial", 9, "bold"), bg=CARD, fg=DARK,
                          relief="raised", bd=1, padx=6, cursor="hand2")
            b.pack(side="left", padx=(0, 5))
            self.buttons.append(b)
        tk.Label(controls, text="Reservation timeout (s):", bg=PAGE, fg=DARK, font=("Arial", 9)).pack(side="left", padx=(6, 2))
        self.timeout = tk.Spinbox(controls, from_=5, to=60, width=4, font=("Arial", 9))
        self.timeout.delete(0, "end")
        self.timeout.insert(0, "15")
        self.timeout.pack(side="left")
        tk.Label(self, text="Click a slot:  GREEN = reserve it    AMBER = the reserved car arrives    "
                            "RED = that car leaves now", font=("Arial", 9, "bold"), bg=PAGE, fg=MUTED,
                 anchor="w").pack(fill="x", padx=12, pady=(4, 6))

    def slot_x(self, i):
        return 155 + i * 90

    def draw_lot(self):
        c = self.canvas
        c.delete("all")
        c.create_rectangle(0, 30, self.W, 240, fill=ASPHALT, outline="")
        self.slot_items = {}
        for i, s in enumerate(self.manager.slot_ids):
            x = self.slot_x(i)
            rect = c.create_rectangle(x - 38, 70, x + 38, 200, fill="#e8f5e9", outline=GREEN, width=3)
            dot = c.create_oval(x + 22, 76, x + 32, 86, fill=GREEN, outline="")
            c.create_text(x - 26, 81, text=s, fill=DARK, font=("Arial", 9, "bold"))
            status = c.create_text(x, 182, text="FREE", fill=GREEN, font=("Arial", 8, "bold"), justify="center")
            self.slot_items[s] = (rect, dot, status)
        self.gate_lights = {}
        for side, x, ex in [("Entry", 45, 22), ("Exit", 615, 638)]:
            for letter in "AB":
                y = self.LANE_Y[letter]
                c.create_line(ex, y - 30, ex, y + 30, width=6, fill=RED)
                c.create_line(ex, y - 30, ex, y + 30, width=6, fill="white", dash=(6, 6))
                c.create_text(x, y - 40, text=f"{side} {letter}", fill="white", font=("Arial", 8, "bold"))
                self.gate_lights[f"{side} {letter}"] = c.create_oval(x - 6, y + 32, x + 6, y + 44, fill="#43a047", outline="white")
        c.create_text(12, 15, text="Gate lights: green = free, red = a car is passing (gate lock held)",
                      anchor="w", fill=DARK, font=("Arial", 8))
        c.create_rectangle(80, 252, 580, 322, outline="#e65100", width=2, dash=(6, 4))
        c.create_text(88, 262, text="WAITING AREA  (front of the queue on the left)", anchor="w",
                      fill="#e65100", font=("Arial", 8, "bold"))
        self.overflow = c.create_text(575, 312, text="", anchor="e", fill="#e65100", font=("Arial", 8, "bold"))

    # ---------------- creating a new lot ----------------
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
        self.speed = 12
        self.mode_label.config(text="LIVE", bg=GREEN)
        self.notes.delete("1.0", "end")
        self.new_lot()
        self.note("info", "New empty parking lot (5 slots, 2 entry and 2 exit gates)")

    # ---------------- user actions ----------------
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
        for i in range(6):                         # 6 cars at once, spread over both gates
            self.counter += 1
            self.start_vehicle(f"C{self.counter}", False, "AB"[i % 2])

    def double_booking_test(self):
        snap = self.manager.snapshot()
        free = [s for s, info in snap["slots"].items() if info["state"] == "free"]
        if not free:
            self.note("warn", "No free slot to test with - wait for a car to leave")
            return
        slot, start_together = free[0], threading.Barrier(10)
        results = []

        def user(n):
            start_together.wait()                  # all 10 threads book at the same instant
            results.append(self.manager.reserve(slot, f"User{n}", float(self.timeout.get())))

        def run():
            threads = [threading.Thread(target=user, args=(n,)) for n in range(1, 11)]
            [t.start() for t in threads]
            [t.join() for t in threads]
            self.events.put((self.generation, "note", "alert" if results.count(True) != 1 else "success",
                             f"Double-booking test: 10 users booked {slot} at once -> {results.count(True)} succeeded, "
                             f"{results.count(False)} refused"))
        threading.Thread(target=run, daemon=True).start()

    def on_click(self, event):
        for i, s in enumerate(self.manager.slot_ids):
            x = self.slot_x(i)
            if x - 38 <= event.x <= x + 38 and 70 <= event.y <= 200:
                info = self.manager.snapshot()["slots"][s]
                if info["state"] == "free":
                    self.counter += 1
                    self.manager.reserve(s, f"R{self.counter}", float(self.timeout.get()))
                elif info["state"] == "reserved":
                    self.start_vehicle(info["vehicle"], False, "A")
                elif info["state"] == "occupied" and info["vehicle"] in self.leave_events:
                    self.leave_events[info["vehicle"]].set()

    # ---------------- dataset replay ----------------
    def start_replay(self, data, seconds_per_minute):
        vehicles = [v for v in data["vehicles"] if "duration" in v]
        self.notes.delete("1.0", "end")
        self.new_lot(gate_time=min(0.15, seconds_per_minute * 1.5))
        self.speed = 30
        g, spm, manager = self.generation, seconds_per_minute, self.manager
        self.replay = {"data": data, "spm": spm, "start": time.time(), "total": len(vehicles), "done": False}
        self.mode_label.config(text="REPLAY", bg=PURPLE)
        self.note("info", f"Replaying {len(vehicles)} recorded vehicles with EMERGENCY PRIORITY. "
                          "Gates are chosen by the simulation (the dataset has no gate data).")

        def driver():
            t0 = self.replay["start"]
            for n, v in enumerate(vehicles):
                delay = t0 + v["arrival"] * spm - time.time()
                if delay > 0:
                    time.sleep(delay)
                if self.generation != g:
                    return                          # replay was stopped or reset
                ev = threading.Event()
                self.leave_events[v["vid"]] = ev
                gate = "AB"[n % 2]
                threading.Thread(target=pm.vehicle_trip, daemon=True,
                                 args=(manager, v["vid"], v["priority"] == "Emergency", f"Entry {gate}",
                                       f"Exit {gate}", v["duration"] * spm, ev)).start()
                if v["priority"] == "Emergency":
                    self.events.put((g, "note", "alert", f"{v['vid']} (Emergency) detected by entry sensor {v['sensor']}"))
        threading.Thread(target=driver, daemon=True).start()

    # ---------------- drawing cars ----------------
    def create_car(self, vid, gate, priority):
        tag = f"car_{vid}"
        y = self.LANE_Y[gate[-1]]
        n = sum(ch.isdigit() and int(ch) or 0 for ch in vid)
        draw_mini_car(self.canvas, -30, y, CAR_COLORS[n % len(CAR_COLORS)], vid, tag, priority == pm.EMERGENCY)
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
                dist = (dx * dx + dy * dy) ** 0.5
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

    # ---------------- events from the vehicle threads ----------------
    def poll(self):
        changed = False
        while True:
            try:
                event = self.events.get_nowait()
            except queue.Empty:
                break
            if event[0] != self.generation:
                continue                            # from an old lot
            kind, args = event[1], event[2:]
            if kind == "arrive":
                self.create_car(*args)
            elif kind == "gate":
                name, busy, _ = args
                self.canvas.itemconfig(self.gate_lights[name], fill=RED if busy else "#43a047")
            elif kind == "park":
                vid, slot = args
                if vid in self.cars:
                    self.canvas.itemconfig(self.cars[vid]["tag"], state="normal")
                i = self.manager.slot_ids.index(slot)
                self.move(vid, (100, self.cars.get(vid, {}).get("y", 130)), (self.slot_x(i), 140))
            elif kind == "leave":
                vid, slot, gate = args
                y = self.LANE_Y[gate[-1]]
                self.move(vid, (self.cars.get(vid, {}).get("x", 300), 225), (615, y), (700, y), remove=True)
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
        self.notes.insert("1.0", f"{stamp}  {text}\n", kind)
        self.notes.delete("80.0", "end")

    def refresh(self):
        snap = self.manager.snapshot()
        for name, key in [("Total", "total"), ("Available", "free"), ("Occupied", "occupied"),
                          ("Reserved", "reserved"), ("Waiting", "waiting"), ("Served", "served")]:
            self.card_values[name].config(text=str(snap[key]))
        for s, (rect, dot, status) in self.slot_items.items():
            info = snap["slots"][s]
            fill, line, word = SLOT_STYLE[info["state"]]
            self.canvas.itemconfig(rect, fill=fill, outline=line)
            self.canvas.itemconfig(dot, fill=line)
            if info["state"] == "reserved":
                word = f"RESERVED\n{info['vehicle']}  {info['seconds_left']:.0f} s"
            elif info["state"] == "occupied":
                word = "OCCUPIED"
            self.canvas.itemconfig(status, text=word, fill=line)
        # waiting queue list and waiting area positions
        self.queue_box.delete("1.0", "end")
        for k, (prio, vid) in enumerate(snap["queue"]):
            label = f"{k + 1:2d}. {vid:8s} {pm.PRIORITY_NAME[prio]}\n"
            self.queue_box.insert("end", label, "em" if prio == pm.EMERGENCY else "")
            if vid in self.cars:
                target = (115 + k * 58, 292) if k < 8 else (115 + 7 * 58, 292)
                car = self.cars[vid]
                # only the first 8 waiting cars are drawn; the rest are counted in "+N more"
                self.canvas.itemconfig(car["tag"], state="normal" if k < 8 else "hidden")
                if not car["path"] or car["path"][-1] != target:
                    car["path"] = [(car["x"], 245) if car["y"] < 245 else (car["x"], car["y"]), target]
        if not snap["queue"]:
            self.queue_box.insert("end", "  (nobody is waiting)")
        extra = len(snap["queue"]) - 8
        self.canvas.itemconfig(self.overflow, text=f"+{extra} more" if extra > 0 else "")

    def tick(self):
        # Updates the reservation countdowns and the replay clock twice a second
        snap = self.manager.snapshot()
        if snap["reserved"]:
            self.refresh()
        if self.replay:
            minute = (time.time() - self.replay["start"]) / self.replay["spm"]
            self.mode_label.config(text=f"REPLAY  {dr.clock(self.replay['data'], int(minute))}")
            if (not self.replay["done"] and snap["served"] == self.replay["total"]
                    and snap["occupied"] == 0 and snap["waiting"] == 0):
                self.replay["done"] = True
                waits = [w / self.replay["spm"] for w in self.manager.stats["emergency_waits"]]
                self.note("success", "Replay finished: all vehicles served, capacity never exceeded "
                                     f"(peak {snap['peak']}). Emergency waits in this live replay: "
                                     + ", ".join(f"{w:.0f}" for w in waits) + " simulated minutes.")
        self.root.after(500, self.tick)


# =====================================================================
# 2. DATASET ANALYSIS
# =====================================================================
class DatasetPage(tk.Frame):
    def __init__(self, parent, root, dashboard, show_page):
        super().__init__(parent, bg=PAGE)
        self.root, self.dashboard, self.show_page = root, dashboard, show_page
        self.data = None
        heading(self, "Dataset Analysis", "Recorded parking log (one day). Arrivals, parking times and "
                "priorities come from the file; the dataset has no gate or reservation data, so sensor_id "
                "is shown only as the entry sensor.")
        bar = tk.Frame(self, bg=PAGE)
        bar.pack(fill="x", padx=12, pady=6)
        tk.Button(bar, text="Load CSV...", command=self.choose_file, font=("Arial", 9, "bold"), bg=CARD).pack(side="left")
        self.file_label = tk.Label(bar, text="", bg=PAGE, fg=DARK, font=("Arial", 9))
        self.file_label.pack(side="left", padx=8)
        self.speed = tk.StringVar(value="Fast (about 40 s)")
        tk.OptionMenu(bar, self.speed, "Fast (about 40 s)", "Slow (about 75 s)").pack(side="right")
        tk.Button(bar, text="Replay this day on the Dashboard", command=self.replay, font=("Arial", 9, "bold"),
                  bg="#e1bee7", fg=DARK).pack(side="right", padx=6)
        self.body = tk.Frame(self, bg=PAGE)
        self.body.pack(fill="both", expand=True, padx=12)
        default = os.path.join(os.path.dirname(os.path.abspath(__file__)), "smart_parking_dataset.csv")
        if os.path.exists(default):
            self.load(default)
        else:
            tk.Label(self.body, text="No dataset found next to the program. Click 'Load CSV...'.",
                     bg=PAGE, fg=RED, font=("Arial", 11, "bold")).pack(pady=20)

    def choose_file(self):
        path = filedialog.askopenfilename(filetypes=[("CSV files", "*.csv")])
        if path:
            self.load(path)

    def load(self, path):
        for w in self.body.winfo_children():
            w.destroy()
        try:
            self.data = dr.load_dataset(path)
        except Exception as error:
            tk.Label(self.body, text=f"Could not read the file: {error}", bg=PAGE, fg=RED).pack()
            self.data = None
            return
        d = self.data
        vehicles = [v for v in d["vehicles"] if "duration" in v]
        emergencies = [v["vid"] for v in vehicles if v["priority"] == "Emergency"]
        self.file_label.config(text=f"{os.path.basename(path)}: {len(d['rows'])} rows, {len(vehicles)} vehicles, "
                                    f"{len(emergencies)} emergency, {dr.clock(d, 0)} to "
                                    f"{dr.clock(d, d['timeline'][-1][0])}")
        top = tk.Frame(self.body, bg=PAGE)
        top.pack(fill="x")
        checks = tk.Frame(top, bg=CARD, highlightthickness=1, highlightbackground="#cfd8dc")
        checks.pack(side="left", fill="y", padx=(0, 10))
        tk.Label(checks, text="Data quality checks", font=("Arial", 10, "bold"), bg=CARD, fg=DARK).pack(anchor="w", padx=8, pady=(6, 2))
        for name, ok, detail in dr.quality_checks(d):
            tk.Label(checks, text=f"{'PASS' if ok else 'FAIL'}  {name} ({detail})", bg=CARD,
                     fg=GREEN if ok else RED, font=("Arial", 9)).pack(anchor="w", padx=8)
        self.chart = tk.Canvas(top, width=560, height=170, bg=CARD, highlightthickness=1, highlightbackground="#cfd8dc")
        self.chart.pack(side="left")
        self.draw_charts()

        result = dr.compare(d)
        tk.Label(self.body, text="Waiting time: recorded FIFO queue vs our emergency-priority scheduler "
                                 "(same arrivals and parking times, minutes)",
                 font=("Arial", 10, "bold"), bg=PAGE, fg=DARK, anchor="w").pack(fill="x", pady=(10, 2))
        table = tk.Frame(self.body, bg="#cfd8dc")
        table.pack(anchor="w")
        headers = ["Queue policy", "Average wait", "Normal cars avg", "Longest wait", "Largest queue"] + emergencies
        for c, h in enumerate(headers):
            tk.Label(table, text=h, bg=BLUE, fg="white", font=("Arial", 9, "bold"), padx=6, pady=3).grid(row=0, column=c, sticky="nsew", padx=1, pady=1)
        for r, (name, s, q) in enumerate(result["rows"], start=1):
            values = [name, f"{s['avg']:.1f}", f"{s['normal_avg']:.1f}", str(s["max"]), str(q)] + \
                     [str(s["emergency"][e]) for e in emergencies]
            for c, val in enumerate(values):
                color = GREEN if (r == 3 and c >= 5) else (RED if (r == 1 and c >= 5) else DARK)
                tk.Label(table, text=val, bg=CARD, fg=color, font=("Arial", 9, "bold" if c >= 5 or c == 0 else "normal"),
                         padx=6, pady=3, anchor="w").grid(row=r, column=c, sticky="nsew", padx=1, pady=1)
        rec, pri = result["rows"][0][1], result["rows"][2][1]
        before = ", ".join(str(rec["emergency"][e]) for e in emergencies)
        after = ", ".join(str(pri["emergency"][e]) for e in emergencies)
        findings = [
            (f"Model check: our FIFO model reproduces the recorded start time of {result['fifo_matches']} of "
             f"{result['vehicles']} vehicles, so the simulation matches the real log.", BLUE),
            (f"In the recorded log the queue was strictly first-come-first-served: emergency vehicles waited "
             f"{before} minutes.", RED),
            (f"With priority scheduling they would wait {after} minutes. The cost: normal cars wait "
             f"{pri['normal_avg'] - rec['normal_avg']:.1f} minutes longer on average.", GREEN),
        ]
        for text, color in findings:
            tk.Label(self.body, text=text, bg=PAGE, fg=color, font=("Arial", 10, "bold"), anchor="w",
                     justify="left", wraplength=920).pack(fill="x", pady=(6, 0))

    def draw_charts(self):
        c, d = self.chart, self.data
        timeline = d["timeline"]
        end = timeline[-1][0] or 1
        max_wait = max(w for _, _, w in timeline) or 1
        for col, (title, index, top_value, color) in enumerate([("Occupied slots over the day", 1, 5, RED),
                                                                 ("Vehicles waiting over the day", 2, max_wait, BLUE)]):
            x0, x1, y0, y1 = 40 + col * 280, 260 + col * 280, 150, 35
            c.create_text((x0 + x1) / 2, 15, text=title, font=("Arial", 9, "bold"), fill=DARK)
            c.create_line(x0, y0, x1, y0, fill=MUTED)
            c.create_line(x0, y0, x0, y1, fill=MUTED)
            c.create_text(x0 - 4, y1, text=str(top_value), anchor="e", font=("Arial", 8), fill=MUTED)
            c.create_text(x0 - 4, y0, text="0", anchor="e", font=("Arial", 8), fill=MUTED)
            for frac in (0, 0.5, 1):
                c.create_text(x0 + frac * (x1 - x0), y0 + 10, text=dr.clock(d, int(frac * end)),
                              font=("Arial", 8), fill=MUTED)
            points = []
            for minute, occupied, waiting in timeline:
                value = occupied if index == 1 else waiting
                points += [x0 + minute / end * (x1 - x0), y0 - value / top_value * (y0 - y1)]
            if len(points) >= 4:
                c.create_line(*points, fill=color, width=2)

    def replay(self):
        if self.data:
            spm = 0.05 if self.speed.get().startswith("Fast") else 0.1
            self.show_page("Dashboard")
            self.dashboard.start_replay(self.data, spm)


# =====================================================================
# 3. BANKER'S ALGORITHM
# =====================================================================
class BankerPage(tk.Frame):
    RESOURCES = ["Parking slots", "EV chargers"]

    def __init__(self, parent, root):
        super().__init__(parent, bg=PAGE)
        heading(self, "Banker's Algorithm - fleet bookings (deadlock avoidance)",
                "Fleets book several resources over time. Before granting a request, the system checks "
                "that it stays in a SAFE state: an order exists in which every fleet can still get its "
                "declared maximum and finish. Otherwise the request is refused, so deadlock can never happen.")
        self.table = tk.Frame(self, bg="#cfd8dc")
        self.table.pack(padx=12, pady=10, anchor="w")
        form = tk.Frame(self, bg=PAGE)
        form.pack(fill="x", padx=12)
        self.fleet = tk.StringVar(value="Taxi fleet")
        tk.Label(form, text="Fleet:", bg=PAGE, font=("Arial", 10)).pack(side="left")
        tk.OptionMenu(form, self.fleet, "Taxi fleet", "Delivery vans", "Hospital shuttle").pack(side="left")
        self.req = []
        for name in self.RESOURCES:
            tk.Label(form, text=f"  {name}:", bg=PAGE, font=("Arial", 10)).pack(side="left")
            box = tk.Spinbox(form, from_=0, to=3, width=3, font=("Arial", 10))
            box.pack(side="left")
            self.req.append(box)
        for text, cmd in [("Request", self.request), ("Fleet finished: release all", self.release), ("Reset", self.reset)]:
            tk.Button(form, text=text, command=cmd, font=("Arial", 9, "bold"), bg=CARD).pack(side="left", padx=4)
        examples = tk.Frame(self, bg=PAGE)
        examples.pack(fill="x", padx=12, pady=6)
        tk.Label(examples, text="Try:", bg=PAGE, font=("Arial", 10, "bold")).pack(side="left")
        tk.Button(examples, text="Hospital shuttle asks 1 slot + 1 charger", bg="#ffcdd2", font=("Arial", 9),
                  command=lambda: self.example("Hospital shuttle", [1, 1])).pack(side="left", padx=4)
        tk.Button(examples, text="Delivery vans ask 1 slot", bg="#c8e6c9", font=("Arial", 9),
                  command=lambda: self.example("Delivery vans", [1, 0])).pack(side="left", padx=4)
        self.result = tk.Text(self, height=9, font=("Consolas", 10), relief="solid", bd=1, bg=CARD, wrap="word")
        self.result.pack(fill="both", expand=True, padx=12, pady=(4, 12))
        self.result.tag_config("ok", foreground=GREEN, font=("Consolas", 10, "bold"))
        self.result.tag_config("no", foreground=RED, font=("Consolas", 10, "bold"))
        self.reset()

    def reset(self):
        self.total = [5, 2]
        self.maximum = {"Taxi fleet": [3, 1], "Delivery vans": [2, 1], "Hospital shuttle": [3, 2]}
        self.allocation = {"Taxi fleet": [2, 0], "Delivery vans": [1, 1], "Hospital shuttle": [1, 0]}
        self.available = [self.total[r] - sum(a[r] for a in self.allocation.values()) for r in range(2)]
        self.draw_table()
        safe, sequence, _ = pm.bankers_safety(self.available, self.maximum, self.allocation)
        self.show(f"Starting state is {'SAFE' if safe else 'UNSAFE'}. Safe sequence: {' -> '.join(sequence)}", safe, [])

    def draw_table(self):
        for w in self.table.winfo_children():
            w.destroy()
        headers = ["Fleet", "Maximum (slots, chargers)", "Allocated", "Still needs"]
        for c, h in enumerate(headers):
            tk.Label(self.table, text=h, bg=BLUE, fg="white", font=("Arial", 10, "bold"), padx=10, pady=4).grid(row=0, column=c, sticky="nsew", padx=1, pady=1)
        for r, name in enumerate(self.maximum, start=1):
            need = [self.maximum[name][i] - self.allocation[name][i] for i in range(2)]
            for c, val in enumerate([name, self.maximum[name], self.allocation[name], need]):
                tk.Label(self.table, text=str(val), bg=CARD, font=("Arial", 10, "bold" if c == 0 else "normal"),
                         padx=10, pady=4, anchor="w").grid(row=r, column=c, sticky="nsew", padx=1, pady=1)
        tk.Label(self.table, text=f"Available now: {self.available}   (total {self.total})", bg="#e3f2fd",
                 font=("Arial", 10, "bold"), fg=BLUE, padx=10, pady=4, anchor="w").grid(row=4, column=0, columnspan=4, sticky="nsew", padx=1, pady=1)

    def show(self, message, good, steps):
        self.result.delete("1.0", "end")
        self.result.insert("end", message + "\n\n", "ok" if good else "no")
        for s in steps:
            self.result.insert("end", "  " + s + "\n")

    def example(self, fleet, request):
        self.fleet.set(fleet)
        for box, value in zip(self.req, request):
            box.delete(0, "end")
            box.insert(0, str(value))
        self.request()

    def request(self):
        fleet = self.fleet.get()
        request = [int(b.get()) for b in self.req]
        granted, message, steps = pm.bankers_request(fleet, request, self.available, self.maximum, self.allocation)
        self.draw_table()
        self.show(f"{fleet} requests {request}: {message}", granted, steps)

    def release(self):
        fleet = self.fleet.get()
        self.available = [self.available[r] + self.allocation[fleet][r] for r in range(2)]
        self.allocation[fleet] = [0, 0]
        self.draw_table()
        self.show(f"{fleet} finished and released everything. Available is now {self.available}.", True, [])
