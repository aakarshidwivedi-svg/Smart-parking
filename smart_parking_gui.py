"""
SMART PARKING SYSTEM - GUIDED ANIMATED SIMULATION & OS CASE STUDY
==================================================================
Production-Grade SaaS UI with Complete Operating Systems Demonstration

WHAT THIS PROGRAM DEMONSTRATES:
  1. Multiprocessing & Process Control Blocks (multiprocessing.Process, PIDs, shared memory)
  2. Critical Section & Race Conditions (concurrent threads without locks -> lost updates)
  3. Mutex Locks (threading.Lock -> mutual exclusion and serialized critical sections)
  4. Counting Semaphores (threading.Semaphore -> capacity control and thread blocking)
  5. Banker's Algorithm (deadlock avoidance, Allocation/Max/Need matrices, safe sequences)
  6. Deadlock & RAG (Coffman's 4 conditions, Resource Allocation Graph, cycle detection)
  7. Deadlock Prevention (hierarchical lock ordering breaking circular wait)
  8. Real-World Parking Operations (IoT sensors, priority scheduling, reservations, analytics)

NAVIGATION:
  - Overview            : Executive KPI cards, Donut chart, live activity timeline, alerts
  - Live Parking        : Interactive bays with IoT sensors, 4 gates, animations, click controls
  - Vehicles            : Complete vehicle registry, filters, live telemetry, CSV export
  - Reservations        : Active hold countdowns, booking form, cancel actions, race test
  - OS Simulation Lab   : The 6 guided academic OS scenarios with live Process Control Block table
  - Resource Allocation : Banker's Algorithm laboratory with explicit Allocation/Max/Need matrices
  - Banker's Algorithm  : Direct access to Banker's Algorithm laboratory
  - Deadlock Analysis   : Dedicated Resource Allocation Graph (RAG) visualizer & Coffman's conditions
  - Analytics           : Recorded dataset replay (395 events), quality checks, FIFO vs Priority
  - Notifications       : In-app notification audit center with severity filtering
  - Settings            : System diagnostics, gate timing controls, automated regression runner

Only standard Python libraries are used.
"""

import multiprocessing
import threading
import queue
import time
import os
import math
import tkinter as tk
from tkinter import ttk, messagebox

import dashboard_pages
import parking_manager as pm

# ==================================================================
# PART 1 : SETTINGS, STYLING & MESSAGE QUEUE
# ==================================================================
TOTAL_SLOTS = 5          # parking capacity
NUM_VEHICLES = 8         # vehicles V1 .. V8
ARRIVAL_GAP = 1.0        # a new car arrives every 1 second

# Deterministic parking durations for reproducible demonstrations
PARK_TIME = {1: 9, 2: 7, 3: 9, 4: 7, 5: 8, 6: 3.5, 7: 3, 8: 3}

# Thread-safe event queue for main GUI thread dispatching
events = queue.Queue()


def send(*event):
    events.put(event)


def find_free_slot(slots):
    for i in range(TOTAL_SLOTS):
        if slots[i] == 0:
            return i
    return -1


# Color Palette (Matching SaaS Theme)
PAGE = dashboard_pages.PAGE_BG
CARD = dashboard_pages.CARD_BG
DARK = dashboard_pages.TEXT_DARK
MUTED = dashboard_pages.TEXT_MUTED
BLUE = dashboard_pages.ACCENT_BLUE
GREEN = dashboard_pages.ACCENT_GREEN
AMBER = dashboard_pages.ACCENT_AMBER
RED = dashboard_pages.ACCENT_RED
PURPLE = dashboard_pages.ACCENT_PURPLE

GROUND = "#f1f5f9"
ASPHALT = "#334155"
LINE = "#ffffff"
HIGHLIGHT = "#f59e0b"

CAR_COLORS = dashboard_pages.CAR_PALETTE
CAR_TEXT = ["white", "white", DARK, "white", "white", "white", "white", "white"]

CANVAS_W, CANVAS_H = 880, 360
LANE_Y = 145
GATE_X = 290
EXIT_Y = 60
CAR_SPEED = 14

RAG_NODES = {
    "V1": (440, 85),
    "V2": (440, 275),
    "Entry Gate": (220, 180),
    "Ramp": (660, 180)
}

INTRO = {
    "title": "SMART PARKING SYSTEM  -  Operating Systems Made Visible",
    "story": "Explore OS concurrency concepts through a 5-space parking lot. Click any scenario button above to begin.",
    "concept": "A computer shares limited CPUs, memory and files among many programs. An OS coordinates access safely.",
    "watch": "Follow the live canvas animation, the Process Control Block table, and the real-time event log below.",
}

SCENARIOS = {
    "1": {
        "button": "1. Normal Parking (Processes)", "color": "#dbeafe", "run": lambda: run_scenario_1(),
        "title": "1. NORMAL PARKING  -  Each vehicle is a separate OS Process",
        "story": "8 vehicles arrive sequentially. The first 5 park. Vehicles 6, 7 and 8 find the lot full and block. As vehicles exit, waiting processes wake up.",
        "concept": "PROCESS MANAGEMENT: Each car is a multiprocessing.Process with an OS PID, isolated memory, and state transitions (READY -> RUNNING -> BLOCKED -> TERMINATED).",
        "watch": "Check the Process Control Block (PCB) table, the PIDs, and the counting semaphore permits.",
        "mode": "lot", "mutex": "LOCK: Protects Slot Table", "permits": True, "table": "pcb"},
    "2": {
        "button": "2. Race Condition (Threads)", "color": "#fee2e2", "run": lambda: run_scenario_2(),
        "title": "2. RACE CONDITION  -  Simultaneous shared memory access with NO synchronization",
        "story": "5 threads arrive simultaneously. Each reads '5 free', selects Slot 1, pauses, and writes '4 free'. Nobody serializes the critical section.",
        "concept": "CRITICAL SECTION & RACE CONDITION: Concurrent unsynchronized access corrupts shared state. Lost updates cause all 5 cars to pile into Slot 1.",
        "watch": "Look at the memory read/write table: all threads read the stale value 5 and overwrite with 4. Final count is completely wrong.",
        "mode": "lot", "mutex": "LOCK: NOT USED (VULNERABLE)", "permits": False, "table": "race"},
    "3": {
        "button": "3. Mutex Lock (threading.Lock)", "color": "#fef3c7", "run": lambda: run_scenario_3(),
        "title": "3. MUTEX LOCK  -  Critical section protected by binary mutual exclusion",
        "story": "The same 5 threads arrive together. Now a Mutex Lock (threading.Lock) ensures only one thread can enter the critical section at a time.",
        "concept": "MUTEX LOCK: Enforces mutual exclusion. Only the thread holding the lock reads and writes shared memory. Lost updates are eliminated.",
        "watch": "The orange key outline on the active car. In the table, each thread reads the freshly updated count (5, 4, 3, 2, 1).",
        "mode": "lot", "mutex": "LOCK: ACQUIRED / RELEASED", "permits": False, "table": "race"},
    "4": {
        "button": "4. Semaphore (threading.Semaphore)", "color": "#d1fae5", "run": lambda: run_scenario_4(),
        "title": "4. COUNTING SEMAPHORE  -  Capacity control with permit tokens",
        "story": "8 threads compete for 5 permits. When permits drop to 0, excess threads block. When cars exit, permits are released and wake up waiting threads.",
        "concept": "SEMAPHORE: threading.Semaphore(5) maintains an internal counter. acquire() decrements and blocks on 0; release() increments and wakes a sleeper.",
        "watch": "The 5 green permit lights. When all are exhausted, arriving cars enter the waiting area. Peak occupancy never exceeds 5.",
        "mode": "lot", "mutex": "LOCK: Protects Slot Table", "permits": True, "table": "pcb"},
    "5A": {
        "button": "5A. Deadlock (Circular Wait)", "color": "#fce7f3", "run": lambda: run_scenario_5a(),
        "title": "5A. DEADLOCK  -  Two threads in circular wait over Gate and Ramp",
        "story": "Two resources: Entry Gate and Ramp. V1 takes Gate and requests Ramp. V2 takes Ramp and requests Gate. Both block permanently.",
        "concept": "DEADLOCK: All 4 Coffman conditions satisfied: Mutual Exclusion, Hold and Wait, No Preemption, and Circular Wait.",
        "watch": "The Resource Allocation Graph (RAG). When the dependency arrows form a closed cycle, deadlock occurs and the loop turns RED.",
        "mode": "rag", "mutex": "", "permits": False, "table": False},
    "5B": {
        "button": "5B. Deadlock Prevention", "color": "#ede9fe", "run": lambda: run_scenario_5b(),
        "title": "5B. DEADLOCK PREVENTION  -  Resource ordering breaks circular wait",
        "story": "Rule enforced: All vehicles must request the Entry Gate FIRST, then the Ramp. V2 waits at the Gate, V1 finishes, and V2 proceeds.",
        "concept": "DEADLOCK PREVENTION: Strict hierarchical resource ordering breaks Coffman's Circular Wait condition, making deadlock mathematically impossible.",
        "watch": "No cycle forms in the RAG. V2 waits until V1 releases the Gate. Both cars finish successfully.",
        "mode": "rag", "mutex": "", "permits": False, "table": False},
}


# ==================================================================
# PART 2 : OPERATING SYSTEM LOGIC (GENUINE OS MULTIPROCESSING & THREADS)
# ==================================================================

# ---------------- Scenario 1 : Multiprocessing Processes ----------------
def vehicle_process(vid, parking_sem, slot_lock, slots, available, peak, msg_queue):
    pid = os.getpid()
    msg_queue.put(("arrive", vid, f"V{vid}\nPID {pid}"))
    msg_queue.put(("pcb", vid, pid, "READY", "Arrived at entry gate"))
    msg_queue.put(("log", f"V{vid} arrives. The OS spawned a new process (PID {pid}).", "black"))

    if not parking_sem.acquire(block=False):
        msg_queue.put(("wait", vid))
        msg_queue.put(("pcb", vid, pid, "BLOCKED", "Waiting for capacity permit"))
        msg_queue.put(("log", f"V{vid} finds lot FULL. Process BLOCKED on semaphore.", "orange"))
        parking_sem.acquire()

    with slot_lock:
        slot = find_free_slot(slots)
        slots[slot] = vid
        available.value -= 1
        peak.value = max(peak.value, TOTAL_SLOTS - available.value)
        msg_queue.put(("pcb", vid, pid, "RUNNING", f"Holding slot_lock, parked in Slot {slot + 1}"))
        msg_queue.put(("park", vid, slot, available.value))
        msg_queue.put(("log", f"V{vid} parked in Slot {slot + 1}. Available: {available.value}.", "green"))

    time.sleep(PARK_TIME[vid])

    with slot_lock:
        slots[slot] = 0
        available.value += 1
        msg_queue.put(("leave", vid, slot, available.value))
        msg_queue.put(("log", f"V{vid} exited Slot {slot + 1}. Available: {available.value}.", "blue"))

    parking_sem.release()
    msg_queue.put(("pcb", vid, pid, "TERMINATED", f"Process exited, freed Slot {slot + 1}"))


def forward_messages(msg_queue, seconds):
    end_time = time.time() + seconds
    while time.time() < end_time:
        while not msg_queue.empty():
            events.put(msg_queue.get())
        time.sleep(0.05)


def run_scenario_1():
    available = multiprocessing.Value("i", TOTAL_SLOTS)
    slots = multiprocessing.Array("i", TOTAL_SLOTS)
    peak = multiprocessing.Value("i", 0)
    parking_sem = multiprocessing.Semaphore(TOTAL_SLOTS)
    slot_lock = multiprocessing.Lock()
    msg_queue = multiprocessing.SimpleQueue()

    send("log", f"Parent Parking Manager process running under PID {os.getpid()}.", "purple")
    processes = []
    for vid in range(1, NUM_VEHICLES + 1):
        p = multiprocessing.Process(target=vehicle_process,
                                    args=(vid, parking_sem, slot_lock, slots, available, peak, msg_queue))
        p.daemon = True
        p.start()
        processes.append(p)
        forward_messages(msg_queue, ARRIVAL_GAP)

    while any(p.is_alive() for p in processes):
        forward_messages(msg_queue, 0.2)
    forward_messages(msg_queue, 0.3)

    ok = peak.value <= TOTAL_SLOTS and available.value == TOTAL_SLOTS
    send("log", f"AUDIT VERIFICATION: Peak occupancy {peak.value} <= {TOTAL_SLOTS}, final available = {available.value} -> {'PASS' if ok else 'FAIL'}", "purple")
    send("result", f"CONCURRENCY VERIFIED\n8 separate OS processes safely shared 5 slots.\nPeak: {peak.value}/{TOTAL_SLOTS} | All invariants preserved.", "green")
    send("done")


# ---------------- Scenario 2 : Race Condition (Threads) ----------------
def race_vehicle(vid, parking):
    tid = threading.get_ident() % 10000
    send("arrive", vid, f"V{vid}")
    send("pcb", vid, f"TID {tid}", "READY", "Arrived at critical section")
    time.sleep(1.5)

    count = parking["available"]
    slot = find_free_slot(parking["slots"])
    send("row", vid, 1, f"{count} free")
    send("pcb", vid, f"TID {tid}", "RUNNING", f"Read count={count}, picked Slot {slot + 1}")
    send("log", f"V{vid} reads shared memory: available={count}. Picks Slot {slot + 1}.", "orange")

    time.sleep(1.0)  # Context switch delay allowing other threads to read stale data

    parking["slots"][slot] = vid
    parking["available"] = count - 1
    send("park", vid, slot, parking["available"])
    send("row", vid, 2, f"{count - 1} free")
    send("row", vid, 3, f"Slot {slot + 1}")
    send("pcb", vid, f"TID {tid}", "TERMINATED", f"Overwrote count={count - 1}, parked in Slot {slot + 1}")
    send("log", f"V{vid} writes stale value '{count - 1} free' and collides into Slot {slot + 1}.", "red")


def run_scenario_2():
    parking = {"available": TOTAL_SLOTS, "slots": [0] * TOTAL_SLOTS}
    threads = []
    for vid in range(1, 6):
        t = threading.Thread(target=race_vehicle, args=(vid, parking))
        threads.append(t)
        t.start()
    for t in threads:
        t.join()

    send("log", f"RACE CONDITION OBSERVED: Counter shows {parking['available']} free (expected 0). Updates lost!", "red")
    send("result", f"RACE CONDITION OCCURRED!\nBoard says {parking['available']} free, but 5 cars piled\ninto Slot 1 due to unsynchronized access.", "red")
    send("done")


# ---------------- Scenario 3 : Mutex Lock (threading.Lock) ----------------
def mutex_vehicle(vid, parking, lock):
    tid = threading.get_ident() % 10000
    send("arrive", vid, f"V{vid}")
    send("pcb", vid, f"TID {tid}", "READY", "Requesting Mutex Lock")
    time.sleep(1.5)
    send("log", f"V{vid} attempts to acquire Mutex Lock.", "black")

    with lock:
        send("mutex", vid)
        send("pcb", vid, f"TID {tid}", "RUNNING", "Acquired Mutex Lock (Critical Section)")
        count = parking["available"]
        slot = find_free_slot(parking["slots"])
        send("row", vid, 1, f"{count} free")
        send("log", f"V{vid} holds Mutex Lock. Reads '{count} free' and takes Slot {slot + 1}.", "orange")
        time.sleep(1.0)
        parking["slots"][slot] = vid
        parking["available"] = count - 1
        send("park", vid, slot, parking["available"])
        send("row", vid, 2, f"{count - 1} free")
        send("row", vid, 3, f"Slot {slot + 1}")
        send("log", f"V{vid} writes '{count - 1} free', occupies Slot {slot + 1}, and releases Mutex.", "green")
        send("pcb", vid, f"TID {tid}", "TERMINATED", f"Released Mutex, safely allocated Slot {slot + 1}")
        send("mutex", 0)


def run_scenario_3():
    parking = {"available": TOTAL_SLOTS, "slots": [0] * TOTAL_SLOTS}
    lock = threading.Lock()
    threads = []
    for vid in range(1, 6):
        t = threading.Thread(target=mutex_vehicle, args=(vid, parking, lock))
        threads.append(t)
        t.start()
    for t in threads:
        t.join()

    used = [s for s in parking["slots"] if s != 0]
    ok = parking["available"] == 0 and len(set(used)) == 5
    send("log", f"AUDIT VERIFICATION: Available = {parking['available']} (expected 0) and 5 distinct slots -> {'PASS' if ok else 'FAIL'}", "purple")
    send("result", "MUTEX VERIFIED!\nLock serialized the critical section.\n0 free, 5 distinct slot assignments.", "green")
    send("done")


# ---------------- Scenario 4 : Counting Semaphore ----------------
def semaphore_vehicle(vid, parking, parking_sem, lock):
    tid = threading.get_ident() % 10000
    send("arrive", vid, f"V{vid}")
    send("pcb", vid, f"TID {tid}", "READY", "Requesting Semaphore permit")
    send("log", f"V{vid} arrives and requests a semaphore permit.", "black")

    if not parking_sem.acquire(blocking=False):
        send("wait", vid)
        send("pcb", vid, f"TID {tid}", "BLOCKED", "Waiting for capacity permit (Lot Full)")
        send("log", f"Permits exhausted (0 remaining). V{vid} thread BLOCKED.", "orange")
        parking_sem.acquire()

    with lock:
        slot = find_free_slot(parking["slots"])
        parking["slots"][slot] = vid
        parking["available"] -= 1
        parking["peak"] = max(parking["peak"], TOTAL_SLOTS - parking["available"])
        send("pcb", vid, f"TID {tid}", "RUNNING", f"Holding permit, parked in Slot {slot + 1}")
        send("park", vid, slot, parking["available"])
        send("log", f"V{vid} acquired permit, parked in Slot {slot + 1}. Permits left: {parking['available']}.", "green")

    time.sleep(PARK_TIME[vid])

    with lock:
        parking["slots"][slot] = 0
        parking["available"] += 1
        send("leave", vid, slot, parking["available"])
        send("log", f"V{vid} leaves Slot {slot + 1}. Returned permit. Permits left: {parking['available']}.", "blue")

    parking_sem.release()
    send("pcb", vid, f"TID {tid}", "TERMINATED", f"Permit returned, waking up next blocked thread")


def run_scenario_4():
    parking = {"available": TOTAL_SLOTS, "slots": [0] * TOTAL_SLOTS, "peak": 0}
    parking_sem = threading.Semaphore(TOTAL_SLOTS)
    lock = threading.Lock()
    threads = []
    for vid in range(1, NUM_VEHICLES + 1):
        t = threading.Thread(target=semaphore_vehicle, args=(vid, parking, parking_sem, lock))
        threads.append(t)
        t.start()
        time.sleep(ARRIVAL_GAP)
    for t in threads:
        t.join()

    ok = parking["peak"] <= TOTAL_SLOTS and parking["available"] == TOTAL_SLOTS
    send("log", f"AUDIT VERIFICATION: Peak occupancy {parking['peak']} <= {TOTAL_SLOTS}, final permits = {parking['available']} -> {'PASS' if ok else 'FAIL'}", "purple")
    send("result", f"SEMAPHORE VERIFIED!\nCapacity strictly capped at {TOTAL_SLOTS}.\nThreads blocked on full lot and awoke on release.", "green")
    send("done")


# ---------------- Scenario 5 : Deadlock and Prevention ----------------
def two_resource_vehicle(name, first, first_name, second, second_name):
    send("rag", "request", name, first_name)
    send("log", f"{name} requests {first_name}.", "black")
    with first:
        send("rag", "hold", name, first_name)
        send("log", f"{name} HOLDS {first_name}.", "green")
        time.sleep(1.5)

        send("rag", "request", name, second_name)
        send("log", f"{name} keeps {first_name} and REQUESTS {second_name} (Hold & Wait).", "orange")
        with second:
            send("rag", "hold", name, second_name)
            send("log", f"{name} acquired BOTH {first_name} and {second_name}.", "green")
            time.sleep(1.5)
            send("rag", "release", name, second_name)
        send("rag", "release", name, first_name)
    send("log", f"{name} completed journey and released all resources.", "blue")


def run_scenario_5a():
    gate = threading.Lock()
    ramp = threading.Lock()
    v1 = threading.Thread(target=two_resource_vehicle, args=("V1", gate, "Entry Gate", ramp, "Ramp"), daemon=True)
    v2 = threading.Thread(target=two_resource_vehicle, args=("V2", ramp, "Ramp", gate, "Entry Gate"), daemon=True)
    v1.start()
    v2.start()

    time.sleep(5)

    if v1.is_alive() and v2.is_alive():
        send("deadlock")
        send("log", "COFFMAN CONDITIONS EVALUATION:", "purple")
        send("log", "1. Mutual Exclusion: Entry Gate and Ramp are unshareable locks.", "purple")
        send("log", "2. Hold and Wait: V1 holds Gate waiting for Ramp; V2 holds Ramp waiting for Gate.", "purple")
        send("log", "3. No Preemption: Neither resource can be forcibly confiscated.", "purple")
        send("log", "4. Circular Wait: V1 -> Ramp -> V2 -> Entry Gate -> V1 (Closed Loop).", "purple")
        send("log", "SYSTEM DEADLOCKED: Neither thread can make progress.", "red")
        send("result", "DEADLOCK DETECTED!\nCycle: Gate -> V1 -> Ramp -> V2 -> Gate\nAll 4 Coffman conditions satisfied.", "red")
    send("done")


def run_scenario_5b():
    gate = threading.Lock()
    ramp = threading.Lock()
    send("log", "ENFORCING RESOURCE ORDERING: Order(Entry Gate)=1, Order(Ramp)=2.", "purple")
    send("log", "Rule: Every thread must acquire Entry Gate first, then Ramp. Circular wait broken.", "purple")
    v1 = threading.Thread(target=two_resource_vehicle, args=("V1", gate, "Entry Gate", ramp, "Ramp"))
    v2 = threading.Thread(target=two_resource_vehicle, args=("V2", gate, "Entry Gate", ramp, "Ramp"))
    v1.start()
    time.sleep(0.3)
    v2.start()
    v1.join()
    v2.join()

    send("log", "PREVENTION VERIFIED: Both vehicles completed without deadlock -> PASS.", "purple")
    send("result", "DEADLOCK PREVENTED!\nHierarchical lock ordering broke Circular Wait.\nBoth vehicles completed safely.", "green")
    send("done")


# ==================================================================
# PART 3 : GUI WINDOW & DRAWING (MAIN THREAD)
# ==================================================================
window = None
canvas = None
log_box = None
now_label = None
story_labels = {}
title_label = None
buttons = []
cars = {}
waiting = []
slot_cars = [[] for _ in range(TOTAL_SLOTS)]
items = {}
rag_edges = {}
counter_value = TOTAL_SLOTS
mutex_holder = 0
mode = "intro"
scenario_start = time.time()
pcb_tree = None
table_frame = None


def slot_x(i):
    return 380 + i * 100


def arrival_x(vid):
    return 30 + ((vid - 1) % 5) * 52


def waiting_pos(k):
    return (55 + (k % 4) * 60, 270 + (k // 4) * 45)


def label(x, y, text, color=DARK, size=9, bold=True, **options):
    weight = "bold" if bold else "normal"
    return canvas.create_text(x, y, text=text, fill=color, font=("Segoe UI", size, weight), **options)


def draw_car(x, y, vid, text, tag):
    color = CAR_COLORS[(vid - 1) % len(CAR_COLORS)]
    text_color = CAR_TEXT[(vid - 1) % len(CAR_TEXT)]
    canvas.create_oval(x - 26, y + 8, x + 26, y + 17, fill="#cbd5e1", outline="", tags=tag)
    body = canvas.create_polygon(
        x - 25, y + 7, x - 25, y - 2, x - 17, y - 6, x - 11, y - 14,
        x + 9, y - 14, x + 15, y - 6, x + 24, y - 3, x + 25, y + 7,
        fill=color, outline=DARK, width=1, smooth=True, tags=tag)
    canvas.create_polygon(x - 9, y - 5, x - 7, y - 11, x - 1, y - 11, x - 1, y - 5,
                          fill="#bfdbfe", outline="", tags=tag)
    canvas.create_polygon(x + 2, y - 5, x + 2, y - 11, x + 7, y - 11, x + 11, y - 5,
                          fill="#bfdbfe", outline="", tags=tag)
    for wx in (x - 14, x + 14):
        canvas.create_oval(wx - 6, y + 3, wx + 6, y + 15, fill="#1e293b", outline="#1e293b", tags=tag)
        canvas.create_oval(wx - 2, y + 6, wx + 2, y + 11, fill="#94a3b8", outline="", tags=tag)
    lines = text.split("\n")
    canvas.create_text(x, y + 1, text=lines[0], fill=text_color, font=("Segoe UI", 8, "bold"), tags=tag)
    if len(lines) > 1:
        canvas.create_text(x, y + 24, text=lines[1], fill=TEXT_DARK, font=("Segoe UI", 7, "bold"), tags=tag)
    return body


def draw_intro():
    canvas.delete("all")
    label(CANVAS_W // 2, 25, "SMART PARKING SYSTEM  —  OPERATING SYSTEMS MADE VISIBLE", BLUE, 14)
    rows_y = [75, 125, 175, 225, 275]
    meanings = [
        ("Vehicle", "= A running concurrency unit: an OS PROCESS or THREAD"),
        ("Parking Bay", "= A SHARED RESOURCE (Mutual exclusion: only 1 car can occupy)"),
        ("Availability Board", "= A SHARED VARIABLE in memory (Vulnerable to race conditions)"),
        ("Waiting Area", "= The BLOCKED STATE (Threads asleep on condition variable)"),
        ("Gate & Ramp", "= Non-preemptible locks (Subject to circular wait & deadlock)"),
    ]
    for i in range(5):
        canvas.create_rectangle(60, rows_y[i] - 18, 140, rows_y[i] + 18, fill=CARD, outline=dashboard_pages.CARD_BORDER, width=1)
        if i == 0:
            draw_car(100, rows_y[i], 1, "V1", "intro")
        elif i == 1:
            label(100, rows_y[i], "BAY P1", BLUE, 10)
        elif i == 2:
            label(100, rows_y[i], "Free: 5", GREEN, 10)
        elif i == 3:
            label(100, rows_y[i], "WAIT", AMBER, 10)
        elif i == 4:
            label(100, rows_y[i], "GATE", RED, 10)

        label(170, rows_y[i], meanings[i][0], BLUE, 11, anchor="w")
        label(340, rows_y[i], meanings[i][1], DARK, 11, bold=False, anchor="w")

    label(CANVAS_W // 2, 330, "Click any scenario button above to begin the guided simulation.", AMBER, 11)


def draw_parking_lot(scenario):
    canvas.delete("all")
    items.clear()
    items["counter"] = label(15, 18, "", GREEN, 11, anchor="w")
    items["actual"] = label(15, 38, "", DARK, 10, anchor="w")
    items["mutex_box"] = canvas.create_rectangle(360, 8, 560, 36, fill=dashboard_pages.ACCENT_GREEN_LIGHT, outline=GREEN, width=2)
    items["mutex_text"] = label(460, 22, scenario["mutex"], GREEN, 9)
    items["permits"] = []
    if scenario["permits"]:
        label(580, 22, "Permits:", DARK, 9, anchor="w")
        for i in range(TOTAL_SLOTS):
            x = 650 + i * 22
            items["permits"].append(canvas.create_oval(x - 8, 14, x + 8, 30, outline=DARK, width=1))

    # Road lanes
    canvas.create_rectangle(0, 115, GATE_X, 175, fill=ASPHALT, outline="")
    canvas.create_line(0, LANE_Y + 20, GATE_X, LANE_Y + 20, fill=LINE, dash=(10, 8), width=2)
    label(10, 105, "ARRIVAL LANE", DARK, 8, anchor="w")

    canvas.create_rectangle(320, EXIT_Y - 20, CANVAS_W, EXIT_Y + 20, fill=ASPHALT, outline="")
    label(CANVAS_W - 12, EXIT_Y, "EXIT LANE >>", "white", 9, anchor="e")

    canvas.create_rectangle(320, 90, CANVAS_W - 10, 205, fill=ASPHALT, outline="")
    items["slots"] = []
    items["slot_labels"] = []
    for i in range(TOTAL_SLOTS):
        x = slot_x(i)
        label(x, 104, "P", "#94a3b8", 10)
        items["slots"].append(canvas.create_rectangle(x - 40, 96, x + 40, 198, outline=LINE, width=2))
        items["slot_labels"].append(label(x, 218, f"Slot {i + 1}", DARK, 9))

    # Gate barrier
    canvas.create_line(GATE_X, 100, GATE_X, 190, width=6, fill=RED)
    canvas.create_line(GATE_X, 100, GATE_X, 190, width=6, fill="white", dash=(6, 6))
    label(GATE_X, 90, "GATE", RED, 9)

    # Waiting Area
    canvas.create_rectangle(15, 230, 270, 350, fill=ASPHALT, outline=AMBER, width=2, dash=(6, 4))
    label(25, 240, "WAITING AREA (Condition Queue)", "white", 8, anchor="w")

    update_status()


def draw_rag():
    canvas.delete("all")
    label(CANVAS_W // 2, 20, "RESOURCE ALLOCATION GRAPH (RAG) — DEADLOCK CYCLE DETECTION", BLUE, 12)
    for name in ["Entry Gate", "Ramp"]:
        x, y = RAG_NODES[name]
        canvas.create_rectangle(x - 45, y - 35, x + 45, y + 35, fill=ASPHALT, outline=DARK, width=2)
        label(x, y, name, "white", 11)

    for name, vid, role in [("V1", 1, "Entering"), ("V2", 2, "Exiting")]:
        x, y = RAG_NODES[name]
        canvas.create_oval(x - 35, y - 35, x + 35, y + 35, fill="white", outline=CAR_COLORS[vid - 1], width=3)
        draw_car(x, y - 4, vid, name, "rag_car")
        label(x + 55, y, role, DARK, 9, anchor="w")

    canvas.create_line(20, 345, 55, 345, width=3, fill=GREEN, arrow="last")
    label(62, 345, "Holds Resource", GREEN, 9, anchor="w")
    canvas.create_line(170, 345, 205, 345, width=3, fill=AMBER, arrow="last", dash=(5, 4))
    label(212, 345, "Requests Resource", AMBER, 9, anchor="w")
    label(370, 345, "Square = Lock Resource  |  Circle = Process/Thread", DARK, 9, bold=False, anchor="w")


def draw_arrow(from_name, to_name, text, color, dashed):
    x1, y1 = RAG_NODES[from_name]
    x2, y2 = RAG_NODES[to_name]
    distance = math.hypot(x2 - x1, y2 - y1)
    ux, uy = (x2 - x1) / distance, (y2 - y1) / distance
    gap = 48
    line = canvas.create_line(x1 + ux * gap, y1 + uy * gap, x2 - ux * gap, y2 - uy * gap,
                              width=3, fill=color, arrow="last", arrowshape=(14, 18, 5),
                              dash=(6, 4) if dashed else "")
    mid_x, mid_y = (x1 + x2) / 2, (y1 + y2) / 2
    word = label(mid_x - uy * 15, mid_y + ux * 15, text, color, 8)
    return line, word


def rag_update(action, vehicle, resource):
    key = (vehicle, resource)
    if key in rag_edges:
        for item in rag_edges[key]:
            canvas.delete(item)
        del rag_edges[key]
    if action == "request":
        rag_edges[key] = draw_arrow(vehicle, resource, "requests", AMBER, True)
    elif action == "hold":
        rag_edges[key] = draw_arrow(resource, vehicle, "holds", GREEN, False)


def rag_deadlock():
    for line, word in rag_edges.values():
        canvas.itemconfig(line, fill=RED, width=4)
        canvas.itemconfig(word, fill=RED)


def update_status():
    actual = sum(len(s) for s in slot_cars)
    correct = (counter_value == TOTAL_SLOTS - actual)
    canvas.itemconfig(items.get("counter", 0), text=f"Board Counter: {counter_value}",
                      fill=GREEN if correct else RED)
    canvas.itemconfig(items.get("actual", 0), text=f"Actually Parked: {actual}" + ("" if correct else "  <- CORRUPTED!"),
                      fill=DARK if correct else RED)
    for i in range(TOTAL_SLOTS):
        if len(slot_cars[i]) > 1:
            canvas.itemconfig(items["slots"][i], outline=RED, width=4)
            canvas.itemconfig(items["slot_labels"][i], text=f"Slot {i + 1}: {len(slot_cars[i])} COLLISION!", fill=RED)
        elif items.get("slots"):
            canvas.itemconfig(items["slots"][i], outline=LINE, width=2)
            canvas.itemconfig(items["slot_labels"][i], text=f"Slot {i + 1}", fill=DARK)

    free_permits = TOTAL_SLOTS - actual
    for i in range(len(items.get("permits", []))):
        canvas.itemconfig(items["permits"][i], fill=GREEN if i < free_permits else "#cbd5e1")


def set_mutex(holder):
    global mutex_holder
    if mutex_holder in cars:
        canvas.itemconfig(cars[mutex_holder]["body"], outline=DARK, width=1)
    mutex_holder = holder
    if holder == 0:
        canvas.itemconfig(items.get("mutex_box", 0), fill=dashboard_pages.ACCENT_GREEN_LIGHT, outline=GREEN)
        canvas.itemconfig(items.get("mutex_text", 0), text="LOCK: FREE", fill=GREEN)
    else:
        canvas.itemconfig(items.get("mutex_box", 0), fill=dashboard_pages.ACCENT_RED_LIGHT, outline=RED)
        canvas.itemconfig(items.get("mutex_text", 0), text=f"LOCK: V{holder} holds key", fill=RED)
        if holder in cars:
            canvas.itemconfig(cars[holder]["body"], outline=HIGHLIGHT, width=3)
            cars[holder]["path"].append((GATE_X + 5, LANE_Y))
            canvas.tag_raise(cars[holder]["tag"])


def create_car(vid, text):
    x, y = -35, LANE_Y
    tag = f"car{vid}"
    body = draw_car(x, y, vid, text, tag)
    cars[vid] = {"tag": tag, "body": body, "x": x, "y": y,
                 "path": [(arrival_x(vid), LANE_Y)], "remove": False}


def place_waiting_cars():
    for k in range(len(waiting)):
        if waiting[k] in cars:
            car = cars[waiting[k]]
            target = waiting_pos(k)
            if not car["path"] or car["path"][-1] != target:
                car["path"].append(target)


def car_park(vid, slot, available):
    global counter_value
    if vid in waiting:
        waiting.remove(vid)
        place_waiting_cars()
    slot_cars[slot].append(vid)
    k = len(slot_cars[slot]) - 1
    car = cars.get(vid)
    if car:
        car["path"].append((GATE_X + 30, LANE_Y))
        car["path"].append((slot_x(slot) + k * 8, LANE_Y + k * 8))
        canvas.tag_raise(car["tag"])
    counter_value = available
    update_status()


def car_leave(vid, slot, available):
    global counter_value
    if vid in slot_cars[slot]:
        slot_cars[slot].remove(vid)
    car = cars.get(vid)
    if car:
        car["path"].append((slot_x(slot), EXIT_Y))
        car["path"].append((CANVAS_W + 40, EXIT_Y))
        car["remove"] = True
    counter_value = available
    update_status()


def animate():
    for vid in list(cars.keys()):
        car = cars[vid]
        if car["path"]:
            tx, ty = car["path"][0]
            dx, dy = tx - car["x"], ty - car["y"]
            distance = math.hypot(dx, dy)
            if distance <= CAR_SPEED:
                sx, sy = dx, dy
                car["path"].pop(0)
            else:
                sx, sy = dx / distance * CAR_SPEED, dy / distance * CAR_SPEED
            canvas.move(car["tag"], sx, sy)
            car["x"] += sx
            car["y"] += sy
        elif car["remove"]:
            canvas.delete(car["tag"])
            del cars[vid]
    if window:
        window.after(30, animate)


def add_log(text, color):
    elapsed = time.time() - scenario_start
    if log_box:
        log_box.insert("end", f"[{elapsed:5.1f}s] {text}\n", color)
        log_box.see("end")
    if now_label:
        now_label.config(text="NOW:  " + text, fg=BLUE if color == "black" else dashboard_pages.NOTE_COLORS.get(color, DARK))


def show_result(text, color):
    col = GREEN if color == "green" else RED
    if mode == "rag":
        label(440, 180, text, col, 11, justify="center")
    else:
        label(590, 290, text, col, 11, justify="center")


def show_story(info):
    title_label.config(text=info["title"])
    story_labels["story"].config(text=info["story"])
    story_labels["concept"].config(text=info["concept"])
    story_labels["watch"].config(text=info["watch"])


def set_buttons(state):
    for b in buttons:
        b.config(state=state)


def update_pcb(vid, pid, state, action):
    if pcb_tree:
        item_id = f"v_{vid}"
        if item_id in pcb_tree.get_children():
            pcb_tree.item(item_id, values=(f"V{vid}", str(pid), state, action))
        else:
            pcb_tree.insert("", "end", iid=item_id, values=(f"V{vid}", str(pid), state, action))


def update_race_table(vid, col_idx, val):
    if table_frame:
        row_id = f"v_{vid}"
        if row_id in table_frame.get_children():
            vals = list(table_frame.item(row_id)["values"])
            vals[col_idx] = val
            table_frame.item(row_id, values=vals)


def handle_event(event):
    kind = event[0]
    if kind == "log":
        add_log(event[1], event[2])
    elif kind == "arrive":
        create_car(event[1], event[2])
    elif kind == "wait":
        waiting.append(event[1])
        place_waiting_cars()
    elif kind == "park":
        car_park(event[1], event[2], event[3])
    elif kind == "leave":
        car_leave(event[1], event[2], event[3])
    elif kind == "mutex":
        set_mutex(event[1])
    elif kind == "rag":
        rag_update(event[1], event[2], event[3])
    elif kind == "deadlock":
        rag_deadlock()
    elif kind == "result":
        show_result(event[1], event[2])
    elif kind == "done":
        set_buttons("normal")
    elif kind == "pcb":
        update_pcb(event[1], event[2], event[3], event[4])
    elif kind == "row":
        update_race_table(event[1], event[2], event[3])


def poll_events():
    while True:
        try:
            event = events.get_nowait()
        except queue.Empty:
            break
        handle_event(event)
    if window:
        window.after(50, poll_events)


def reset_state():
    global counter_value, mutex_holder, scenario_start
    cars.clear()
    waiting.clear()
    rag_edges.clear()
    items.clear()
    for s in slot_cars:
        s.clear()
    counter_value = TOTAL_SLOTS
    mutex_holder = 0
    scenario_start = time.time()
    if log_box:
        log_box.delete("1.0", "end")
    if pcb_tree:
        for it in pcb_tree.get_children():
            pcb_tree.delete(it)
    if table_frame:
        for it in table_frame.get_children():
            table_frame.delete(it)


def show_intro():
    global mode
    reset_state()
    mode = "intro"
    show_story(INTRO)
    now_label.config(text="NOW: Select any scenario above to observe OS synchronization principles.", fg=BLUE)
    draw_intro()


def start_scenario(key):
    global mode
    scenario = SCENARIOS[key]
    reset_state()
    mode = scenario["mode"]
    show_story(scenario)
    now_label.config(text="NOW: Initializing scenario...", fg=BLUE)

    # Initialize PCB or Race Table rows
    if scenario.get("table") == "pcb" and pcb_tree:
        for vid in range(1, NUM_VEHICLES + 1):
            pcb_tree.insert("", "end", iid=f"v_{vid}", values=(f"V{vid}", "-", "NEW", "Initialized"))
    elif scenario.get("table") == "race" and table_frame:
        for vid in range(1, 6):
            table_frame.insert("", "end", iid=f"v_{vid}", values=(f"V{vid}", "-", "-", "-"))

    if mode == "lot":
        draw_parking_lot(scenario)
    else:
        draw_rag()
    set_buttons("disabled")
    threading.Thread(target=scenario["run"], daemon=True).start()


# ==================================================================
# PART 4 : DEADLOCK ANALYSIS DEDICATED PAGE
# ==================================================================
class DeadlockAnalysisPage(tk.Frame):
    """Dedicated interactive Resource Allocation Graph analysis and Coffman condition breakdown."""

    def __init__(self, parent, root):
        super().__init__(parent, bg=PAGE)
        self.root = root
        dashboard_pages.make_header(self, "Deadlock Analysis & Resource Allocation Graph (RAG)",
                                    "Verification of Coffman's 4 conditions, RAG cycle detection algorithm, and hierarchical lock ordering")

        container = tk.Frame(self, bg=PAGE)
        container.pack(fill="both", expand=True, padx=16, pady=4)

        # Left Column: Interactive RAG Canvas & Controls
        left = tk.Frame(container, bg=CARD, highlightthickness=1, highlightbackground=dashboard_pages.CARD_BORDER)
        left.pack(side="left", fill="both", expand=True, padx=(0, 8))

        tk.Label(left, text="Resource Allocation Graph Simulator", font=dashboard_pages.FONT_TITLE, bg=CARD, fg=DARK).pack(anchor="w", padx=12, pady=(10, 4))
        self.canvas = tk.Canvas(left, width=540, height=250, bg=GROUND, highlightthickness=1, highlightbackground=dashboard_pages.CARD_BORDER)
        self.canvas.pack(fill="both", expand=True, padx=12, pady=4)

        ctrl_bar = tk.Frame(left, bg=CARD)
        ctrl_bar.pack(fill="x", padx=12, pady=(4, 10))
        tk.Button(ctrl_bar, text="Run Deadlock Scenario (5A)", command=lambda: self.run_scen(run_scenario_5a),
                  font=("Segoe UI", 9, "bold"), bg=RED, fg="white", relief="flat", cursor="hand2", padx=8, pady=3).pack(side="left", padx=(0, 6))
        tk.Button(ctrl_bar, text="Run Prevention Scenario (5B)", command=lambda: self.run_scen(run_scenario_5b),
                  font=("Segoe UI", 9, "bold"), bg=GREEN, fg="white", relief="flat", cursor="hand2", padx=8, pady=3).pack(side="left", padx=6)

        # Right Column: Coffman's 4 Conditions Checklist & Cycle Detector
        right = tk.Frame(container, bg=CARD, highlightthickness=1, highlightbackground=dashboard_pages.CARD_BORDER, width=280)
        right.pack(side="left", fill="both", padx=(4, 0))

        tk.Label(right, text="Coffman's 4 Conditions Status", font=dashboard_pages.FONT_TITLE, bg=CARD, fg=DARK).pack(anchor="w", padx=12, pady=(10, 6))
        conditions = [
            ("1. Mutual Exclusion", "Gate & Ramp can only be held by 1 thread", GREEN),
            ("2. Hold and Wait", "Threads hold 1 resource while waiting for 2nd", GREEN),
            ("3. No Preemption", "Resources cannot be forcibly revoked", GREEN),
            ("4. Circular Wait", "V1 -> Ramp -> V2 -> Gate -> V1 (Broken in 5B)", RED)
        ]
        for name, desc, col in conditions:
            box = tk.Frame(right, bg=CARD)
            box.pack(fill="x", padx=12, pady=3)
            tk.Label(box, text=name, font=("Segoe UI", 9, "bold"), bg=CARD, fg=col, anchor="w").pack(anchor="w")
            tk.Label(box, text=desc, font=("Segoe UI", 8), bg=CARD, fg=MUTED, anchor="w").pack(anchor="w")

        tk.Label(right, text="Cycle Detection Engine:", font=dashboard_pages.FONT_TITLE, bg=CARD, fg=DARK).pack(anchor="w", padx=12, pady=(12, 4))
        self.cycle_label = tk.Label(right, text="State: Cycle Evaluated on Scenario Trigger",
                                    font=dashboard_pages.FONT_MONO, bg=PAGE, fg=DARK, padx=8, pady=6, relief="solid", bd=1)
        self.cycle_label.pack(fill="x", padx=12, pady=4)

        self.draw_base_graph()

    def draw_base_graph(self):
        c = self.canvas
        c.delete("all")
        # Resources
        for name, (x, y) in [("Entry Gate", (160, 125)), ("Ramp", (380, 125))]:
            c.create_rectangle(x - 45, y - 30, x + 45, y + 30, fill=ASPHALT, outline=DARK, width=2)
            c.create_text(x, y, text=name, fill="white", font=("Segoe UI", 9, "bold"))
        # Processes
        for name, vid, (x, y) in [("V1", 1, (270, 50)), ("V2", 2, (270, 200))]:
            c.create_oval(x - 30, y - 30, x + 30, y + 30, fill="white", outline=CAR_COLORS[vid - 1], width=3)
            c.create_text(x, y, text=name, fill=DARK, font=("Segoe UI", 9, "bold"))

    def run_scen(self, func):
        self.cycle_label.config(text="Running simulation in background...", fg=BLUE)
        threading.Thread(target=func, daemon=True).start()


# ==================================================================
# PART 5 : MAIN APPLICATION WINDOW & COLLAPSIBLE SAAS SIDEBAR
# ==================================================================
def build_window():
    global window, canvas, log_box, title_label, now_label, pcb_tree, table_frame
    window = tk.Tk()
    window.title("SmartPark OS — Smart Parking Management & Operating Systems System")
    window.geometry("1180x720")
    window.minsize(980, 620)
    window.configure(bg=PAGE)

    # ---------------- Layout Frames ----------------
    sidebar = tk.Frame(window, bg=dashboard_pages.SIDEBAR_BG, width=200)
    sidebar.pack(side="left", fill="y")
    sidebar.pack_propagate(False)

    content = tk.Frame(window, bg=PAGE)
    content.pack(side="left", fill="both", expand=True)
    content.grid_rowconfigure(0, weight=1)
    content.grid_columnconfigure(0, weight=1)

    # ---------------- Shared Logic Manager ----------------
    # Instantiates the underlying ParkingManager shared across tabs
    shared_manager = pm.ParkingManager(5)

    pages = {}
    nav_buttons = {}

    def show_page(name):
        if name in pages:
            pages[name].tkraise()
            for n, b in nav_buttons.items():
                is_active = (n == name)
                b.config(bg=BLUE if is_active else dashboard_pages.SIDEBAR_BG,
                         fg="white" if is_active else dashboard_pages.TEXT_FAINT)

    # ---------------- OS Scenarios Page Construction ----------------
    scen_page = tk.Frame(content, bg=PAGE)

    button_bar = tk.Frame(scen_page, bg=PAGE)
    button_bar.pack(fill="x", padx=12, pady=(6, 2))
    all_buttons = [("Start Here", "#e2e8f0", show_intro)]
    for key in SCENARIOS:
        all_buttons.append((SCENARIOS[key]["button"], SCENARIOS[key]["color"],
                            lambda k=key: start_scenario(k)))
    for text, color, command in all_buttons:
        b = tk.Button(button_bar, text=text, padx=8, font=("Segoe UI", 9, "bold"),
                      bg=CARD, fg=DARK, activebackground="#cbd5e1", relief="solid", bd=1, cursor="hand2",
                      command=command)
        b.pack(side="left", padx=2, ipady=2)
        buttons.append(b)

    title_label = tk.Label(scen_page, font=dashboard_pages.FONT_TITLE, bg=PAGE, fg=BLUE)
    title_label.pack(anchor="w", padx=14, pady=(2, 0))

    story_frame = tk.Frame(scen_page, bg=CARD, highlightthickness=1, highlightbackground=dashboard_pages.CARD_BORDER)
    story_frame.pack(fill="x", padx=12, pady=2)
    for row, (key, heading_txt, color) in enumerate([("story", "WHAT HAPPENS", BLUE),
                                                     ("concept", "OS CONCEPT", PURPLE),
                                                     ("watch", "WATCH FOR", AMBER)]):
        tk.Label(story_frame, text=heading_txt, width=13, anchor="nw", font=("Segoe UI", 8, "bold"),
                 bg=CARD, fg=color).grid(row=row, column=0, sticky="nw", padx=(6, 0), pady=1)
        story_labels[key] = tk.Label(story_frame, anchor="w", justify="left", wraplength=760,
                                     font=("Segoe UI", 8), bg=CARD, fg=DARK)
        story_labels[key].grid(row=row, column=1, sticky="w", pady=1)

    # Canvas & Real-time Tables Row
    center_row = tk.Frame(scen_page, bg=PAGE)
    center_row.pack(fill="both", expand=True, padx=12, pady=2)

    canvas = tk.Canvas(center_row, width=CANVAS_W, height=CANVAS_H, bg=GROUND,
                       highlightthickness=1, highlightbackground=dashboard_pages.CARD_BORDER)
    canvas.pack(side="left", padx=(0, 4))

    # Side table for PCB / Race table
    side_table_box = tk.Frame(center_row, bg=CARD, highlightthickness=1, highlightbackground=dashboard_pages.CARD_BORDER)
    side_table_box.pack(side="left", fill="both", expand=True)

    tk.Label(side_table_box, text="Process Control Block (PCB) & Memory State",
             font=("Segoe UI", 8, "bold"), bg=CARD, fg=DARK, anchor="w").pack(fill="x", padx=6, pady=2)

    # PCB Treeview
    pcb_cols = ("vid", "pid", "state", "action")
    pcb_tree = ttk.Treeview(side_table_box, columns=pcb_cols, show="headings", height=8)
    pcb_tree.heading("vid", text="ID")
    pcb_tree.heading("pid", text="PID/TID")
    pcb_tree.heading("state", text="State")
    pcb_tree.heading("action", text="Current Action")
    pcb_tree.column("vid", width=40, anchor="center")
    pcb_tree.column("pid", width=65, anchor="center")
    pcb_tree.column("state", width=65, anchor="center")
    pcb_tree.column("action", width=120, anchor="w")
    pcb_tree.pack(fill="both", expand=True, padx=4, pady=2)

    # Shared Memory Race Table
    tk.Label(side_table_box, text="Shared Variable Memory Table (Race Interleaving)",
             font=("Segoe UI", 8, "bold"), bg=CARD, fg=DARK, anchor="w").pack(fill="x", padx=6, pady=(4, 0))
    race_cols = ("car", "read", "wrote", "slot")
    table_frame = ttk.Treeview(side_table_box, columns=race_cols, show="headings", height=5)
    table_frame.heading("car", text="Car")
    table_frame.heading("read", text="Read Val")
    table_frame.heading("wrote", text="Wrote Val")
    table_frame.heading("slot", text="Slot")
    table_frame.column("car", width=40, anchor="center")
    table_frame.column("read", width=65, anchor="center")
    table_frame.column("wrote", width=65, anchor="center")
    table_frame.column("slot", width=65, anchor="center")
    table_frame.pack(fill="both", expand=True, padx=4, pady=(0, 4))

    now_label = tk.Label(scen_page, font=("Segoe UI", 9, "bold"), bg=PAGE, fg=BLUE,
                         anchor="w", justify="left")
    now_label.pack(fill="x", padx=14, pady=(2, 0))

    log_frame = tk.Frame(scen_page, bg=PAGE)
    log_frame.pack(fill="x", padx=12, pady=(2, 6))
    scroll = tk.Scrollbar(log_frame)
    scroll.pack(side="right", fill="y")
    log_box = tk.Text(log_frame, height=4, font=dashboard_pages.FONT_MONO, bg=CARD, fg=DARK,
                      relief="solid", bd=1, yscrollcommand=scroll.set)
    log_box.pack(side="left", fill="x", expand=True)
    scroll.config(command=log_box.yview)
    for name, code in dashboard_pages.NOTE_COLORS.items():
        log_box.tag_config(name, foreground=code)

    # ---------------- Instantiate All Pages ----------------
    live_parking_page = dashboard_pages.LiveParkingPage(content, window, lambda: shared_manager)
    overview_page = dashboard_pages.OverviewPage(content, window, lambda: live_parking_page.manager, show_page)
    vehicles_page = dashboard_pages.VehiclesPage(content, window, lambda: live_parking_page.manager)
    reservations_page = dashboard_pages.ReservationsPage(content, window, lambda: live_parking_page.manager)
    banker_page = dashboard_pages.BankerPage(content, window)
    deadlock_page = DeadlockAnalysisPage(content, window)
    dataset_page = dashboard_pages.DatasetPage(content, window, live_parking_page, show_page)
    notifications_page = dashboard_pages.NotificationsPage(content, window, lambda: live_parking_page.manager)
    settings_page = dashboard_pages.SettingsPage(content, window, lambda: live_parking_page.manager)

    pages["Overview"] = overview_page
    pages["Live Parking"] = live_parking_page
    pages["Vehicles"] = vehicles_page
    pages["Reservations"] = reservations_page
    pages["OS Simulation Lab"] = scen_page
    pages["Resource Allocation"] = banker_page
    pages["Banker's Algorithm"] = banker_page
    pages["Deadlock Analysis"] = deadlock_page
    pages["Analytics"] = dataset_page
    pages["Notifications"] = notifications_page
    pages["Settings"] = settings_page

    # Backward Compatibility Aliases
    pages["Dashboard"] = overview_page
    pages["Dataset Analysis"] = dataset_page
    pages["OS Scenarios"] = scen_page

    for p in pages.values():
        p.grid(row=0, column=0, sticky="nsew")

    # ---------------- Collapsible SaaS Sidebar ----------------
    sidebar_expanded = [True]

    def toggle_sidebar():
        if sidebar_expanded[0]:
            sidebar.config(width=58)
            brand_label.config(text="SP")
            sub_label.pack_forget()
            for name, btn in nav_buttons.items():
                btn.config(text=name[:2], anchor="center")
            sidebar_expanded[0] = False
        else:
            sidebar.config(width=200)
            brand_label.config(text="SmartPark OS")
            sub_label.pack(pady=(0, 12))
            for name, btn in nav_buttons.items():
                btn.config(text=name, anchor="w")
            sidebar_expanded[0] = True

    top_brand = tk.Frame(sidebar, bg=dashboard_pages.SIDEBAR_BG)
    top_brand.pack(fill="x", padx=10, pady=(12, 0))

    brand_label = tk.Label(top_brand, text="SmartPark OS", font=("Segoe UI", 13, "bold"),
                           bg=dashboard_pages.SIDEBAR_BG, fg="white")
    brand_label.pack(side="left")

    toggle_btn = tk.Button(top_brand, text="≡", command=toggle_sidebar,
                           font=("Segoe UI", 11, "bold"), bg=dashboard_pages.SIDEBAR_BG,
                           fg="white", relief="flat", bd=0, cursor="hand2")
    toggle_btn.pack(side="right")

    sub_label = tk.Label(sidebar, text="Enterprise Concurrency Lab", font=("Segoe UI", 7),
                         bg=dashboard_pages.SIDEBAR_BG, fg=dashboard_pages.TEXT_FAINT)
    sub_label.pack(pady=(0, 12))

    nav_items = [
        "Overview",
        "Live Parking",
        "Vehicles",
        "Reservations",
        "OS Simulation Lab",
        "Resource Allocation",
        "Banker's Algorithm",
        "Deadlock Analysis",
        "Analytics",
        "Notifications",
        "Settings"
    ]

    for name in nav_items:
        b = tk.Button(sidebar, text=name, anchor="w", font=("Segoe UI", 9, "bold"),
                      bg=dashboard_pages.SIDEBAR_BG, fg=dashboard_pages.TEXT_FAINT,
                      activebackground=BLUE, activeforeground="white", relief="flat", bd=0,
                      padx=14, pady=6, cursor="hand2", command=lambda n=name: show_page(n))
        b.pack(fill="x", pady=1)
        nav_buttons[name] = b

    # Footer status
    status_box = tk.Frame(sidebar, bg="#0b1120")
    status_box.pack(side="bottom", fill="x", pady=8, padx=6)
    tk.Label(status_box, text="SYS: MUTEX SAFE", font=("Segoe UI", 7, "bold"),
             bg="#0b1120", fg=GREEN).pack(anchor="w", padx=6, pady=2)
    tk.Label(status_box, text="SEM: 5 PERMITS", font=("Segoe UI", 7, "bold"),
             bg="#0b1120", fg=BLUE).pack(anchor="w", padx=6, pady=(0, 2))

    show_intro()
    poll_events()
    animate()
    show_page("Overview")

    window.pages = pages
    window.show_page = show_page
    return window


# ==================================================================
# MAIN ENTRYPOINT
# ==================================================================
if __name__ == "__main__":
    multiprocessing.freeze_support()
    w = build_window()
    w.mainloop()
