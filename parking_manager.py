"""
parking_manager.py - the Operating Systems core of the Smart Parking Management System

This file has NO window code. It only contains the shared parking data and the
rules that keep it safe when many vehicle THREADS use it at the same time.

OS concepts implemented here (all of them really run, they are not just text):
  * Mutex lock ............ self.lock protects every piece of shared parking data
  * Condition variable .... waiting cars sleep on self.slot_freed until a slot is free
  * Priority scheduling ... the waiting queue is a priority queue: emergency first,
                            then first-come-first-served among equal priority
  * Gates as resources .... each entry/exit gate is a Lock: one car through a gate
                            at a time, but different gates work concurrently
  * Deadlock prevention ... fixed lock ORDER: a car takes a gate lock first and the
                            slot lock afterwards, never the other way round; and a car
                            never holds a gate while it waits for a slot
  * Timer thread .......... a reservation is released automatically after a timeout
  * Banker's algorithm .... deadlock AVOIDANCE for fleet bookings (bottom of the file)
"""

import threading
import heapq
import itertools
import time

EMERGENCY = 0                # smaller number = higher priority
NORMAL = 1
PRIORITY_NAME = {EMERGENCY: "Emergency", NORMAL: "Normal"}


class ParkingManager:
    """All shared parking data plus the synchronization that protects it.
    (A class is used here because many threads must share ONE set of data and locks.)"""

    def __init__(self, total_slots=5, notify=None, gate_time=0.4):
        self.total = total_slots
        self.slot_ids = [f"S{i}" for i in range(1, total_slots + 1)]
        # each slot: state is "free", "occupied" or "reserved"
        self.slots = {s: {"state": "free", "vehicle": None, "expires": None, "timer": None}
                      for s in self.slot_ids}
        self.lock = threading.Lock()                       # MUTEX for all shared data below
        self.slot_freed = threading.Condition(self.lock)   # waiting cars sleep here
        self.queue = []                                    # heap of (priority, ticket, vehicle)
        self.tickets = itertools.count()                   # arrival order, for fair ties
        self.waiting_info = {}                             # vehicle -> priority, for the display
        self.entry_gates = {"Entry A": threading.Lock(), "Entry B": threading.Lock()}
        self.exit_gates = {"Exit A": threading.Lock(), "Exit B": threading.Lock()}
        self.gate_time = gate_time                         # seconds a car needs to pass a gate
        self._notify_cb = notify or (lambda *event: None)  # internal callback
        self.notify = self._intercept_notify               # sends events to the window & records log
        self.stats = {"served": 0, "peak": 0, "waits": [], "emergency_waits": []}
        # Real-world parking & IoT telemetry
        self.slot_sensors = {s: f"SENSOR_0{i+1}" for i, s in enumerate(self.slot_ids)}
        self.slot_parked_time = {s: None for s in self.slot_ids}
        self.slot_vehicle_type = {s: None for s in self.slot_ids}
        self.slot_reserved_time = {s: None for s in self.slot_ids}
        self.history = []                                  # completed vehicle parking trips
        self.vehicle_registry = {}                         # vid -> vehicle details
        self.notifications_log = []                        # in-app notification history

    def _intercept_notify(self, *event):
        if event and event[0] == "note":
            # format: ("note", kind, text)
            kind = event[1] if len(event) > 1 else "info"
            text = event[2] if len(event) > 2 else ""
            self.notifications_log.append({
                "time": time.strftime("%H:%M:%S"),
                "timestamp": time.time(),
                "kind": kind,
                "text": text
            })
            if len(self.notifications_log) > 200:
                self.notifications_log.pop(0)
        self._notify_cb(*event)

    # ---------------- helpers (call only while holding self.lock) ----------------
    def _free_slots(self):
        return [s for s in self.slot_ids if self.slots[s]["state"] == "free"]

    def _count(self, state):
        return sum(1 for s in self.slot_ids if self.slots[s]["state"] == state)

    def _can_park(self, vehicle):
        # A waiting car may park only if it is at the FRONT of the priority queue
        # and a free slot exists.
        return bool(self.queue) and self.queue[0][2] == vehicle and bool(self._free_slots())

    def _take_slot(self, slot, vehicle):
        self.slots[slot].update(state="occupied", vehicle=vehicle, expires=None, timer=None)
        self.stats["served"] += 1
        self.stats["peak"] = max(self.stats["peak"], self._count("occupied"))

    # ---------------- gates ----------------
    def _pass_gate(self, gate_lock, gate_name, vehicle, priority=NORMAL):
        # Only one car can be inside a gate at a time (mutual exclusion).
        # Cars at DIFFERENT gates pass at the same time (concurrency).
        if gate_name.startswith("Entry"):
            self.notify("arrive", vehicle, gate_name, priority)
        with gate_lock:
            self.notify("gate", gate_name, True, vehicle)
            time.sleep(self.gate_time)
            self.notify("gate", gate_name, False, vehicle)

    # ---------------- entering ----------------
    def park(self, vehicle, emergency=False, gate="Entry A"):
        """Called by a vehicle thread. Returns the slot the vehicle parked in.
        Lock order: gate lock first (released), THEN the slot lock. Never reversed."""
        priority = EMERGENCY if emergency else NORMAL
        self._pass_gate(self.entry_gates[gate], gate, vehicle, priority)
        return self._get_slot(vehicle, priority)

    def _get_slot(self, vehicle, priority):
        with self.lock:                                       # ---- critical section ----
            start = time.time()
            # 1. A car with a reservation goes straight to its reserved slot.
            for s in self.slot_ids:
                info = self.slots[s]
                if info["state"] == "reserved" and info["vehicle"] == vehicle:
                    if info["timer"]:
                        info["timer"].cancel()                # stop the timeout thread
                    self._take_slot(s, vehicle)
                    self.notify("park", vehicle, s)
                    self.notify("note", "success", f"{vehicle} arrived and took its reserved slot {s}")
                    self.notify("changed")
                    return s

            # 2. Everyone else joins the PRIORITY QUEUE.
            heapq.heappush(self.queue, (priority, next(self.tickets), vehicle))
            self.waiting_info[vehicle] = priority
            if not self._can_park(vehicle):
                self.notify("wait", vehicle)
                if priority == EMERGENCY:
                    self.notify("note", "alert", f"EMERGENCY {vehicle} moved to the FRONT of the waiting queue")
                elif not self._free_slots():
                    self.notify("note", "warn", f"Parking full - {vehicle} is waiting (position {len(self.queue)})")
                self.notify("changed")
                while not self._can_park(vehicle):
                    self.slot_freed.wait()                    # sleep; releases the lock while waiting

            # 3. This car is at the front and a slot is free: take it.
            heapq.heappop(self.queue)
            self.waiting_info.pop(vehicle, None)
            slot = self._free_slots()[0]
            self._take_slot(slot, vehicle)
            waited = time.time() - start
            self.stats["waits"].append(waited)
            if priority == EMERGENCY:
                self.stats["emergency_waits"].append(waited)
            self.notify("park", vehicle, slot)
            self.notify("note", "success", f"Slot {slot} assigned to {vehicle}")
            self.notify("changed")
            if self.queue and self._free_slots():
                self.slot_freed.notify_all()                  # let the next car check too
            return slot

    # ---------------- leaving ----------------
    def leave(self, vehicle, gate="Exit A"):
        with self.lock:                                       # ---- critical section ----
            slot = None
            for s in self.slot_ids:
                if self.slots[s]["state"] == "occupied" and self.slots[s]["vehicle"] == vehicle:
                    slot = s
            if slot is None:
                return None
            self.slots[slot].update(state="free", vehicle=None)
            self.notify("leave", vehicle, slot, gate)
            self.notify("note", "free", f"Slot {slot} is now AVAILABLE ({vehicle} left)")
            self.notify("changed")
            self.slot_freed.notify_all()                      # wake the waiting cars
        self._pass_gate(self.exit_gates[gate], gate, vehicle)  # gate taken AFTER the slot lock is released
        return slot

    # ---------------- reservations ----------------
    def reserve(self, slot, holder, timeout=15.0):
        """Book a free slot for 'holder'. Check-and-book happens inside ONE lock,
        so two simultaneous bookings can never both succeed (no double booking)."""
        with self.lock:                                       # ---- critical section ----
            info = self.slots[slot]
            if info["state"] != "free" or self.queue:
                self.notify("note", "warn", f"Booking refused for {holder}: {slot} is not free")
                return False
            timer = threading.Timer(timeout, self._expire, args=(slot, holder))
            timer.daemon = True
            info.update(state="reserved", vehicle=holder, expires=time.time() + timeout, timer=timer)
            timer.start()                                     # a separate timer THREAD
            self.notify("note", "info", f"{slot} reserved for {holder} ({timeout:.0f} s to arrive)")
            self.notify("changed")
            return True

    def _expire(self, slot, holder):
        # Runs in the Timer thread when the reservation time is over.
        with self.lock:
            info = self.slots[slot]
            if info["state"] == "reserved" and info["vehicle"] == holder:
                info.update(state="free", vehicle=None, expires=None, timer=None)
                self.notify("note", "warn", f"Reservation of {slot} by {holder} EXPIRED - slot released")
                self.notify("changed")
                self.slot_freed.notify_all()

    # ---------------- reading the state (for the dashboard and tests) ----------------
    def snapshot(self):
        with self.lock:
            now = time.time()
            slots = {}
            for s in self.slot_ids:
                info = self.slots[s]
                left = max(0, info["expires"] - now) if info["state"] == "reserved" else None
                slots[s] = {"state": info["state"], "vehicle": info["vehicle"], "seconds_left": left}
            queue = [(p, v) for p, t, v in sorted(self.queue)]
            return {"slots": slots, "queue": queue,
                    "total": self.total, "free": self._count("free"),
                    "occupied": self._count("occupied"), "reserved": self._count("reserved"),
                    "waiting": len(self.queue), "served": self.stats["served"],
                    "peak": self.stats["peak"]}

    def check_invariants(self):
        """Safety rules that must ALWAYS be true. Used by the tests."""
        with self.lock:
            cars = [self.slots[s]["vehicle"] for s in self.slot_ids if self.slots[s]["state"] != "free"]
            assert self._count("occupied") + self._count("reserved") + self._count("free") == self.total
            assert self.stats["peak"] <= self.total, "capacity exceeded"
            assert len(cars) == len(set(cars)), "one vehicle in two slots"
        return True


def vehicle_trip(manager, vehicle, emergency=False, entry="Entry A", exit_gate="Exit A",
                 stay=10.0, leave_now=None):
    """The whole life of one vehicle thread: enter -> park -> stay -> leave.
    'leave_now' is a threading.Event: setting it makes the car leave early."""
    manager.park(vehicle, emergency, entry)
    (leave_now or threading.Event()).wait(stay)              # park for 'stay' seconds, or until told to leave
    manager.leave(vehicle, exit_gate)


# ======================================================================
# BANKER'S ALGORITHM - deadlock AVOIDANCE for fleet bookings
# ======================================================================
# Single cars cannot deadlock (they never hold one resource while waiting for
# another). Fleets can: a taxi company may hold 2 slots and wait for a charger
# while another fleet holds the charger and waits for slots. The Banker's
# algorithm only grants a request if the system stays in a SAFE state, i.e.
# there is an order in which every fleet can still get its maximum and finish.

def bankers_safety(available, maximum, allocation):
    """Returns (is_safe, safe_sequence, steps). 'steps' explains each check."""
    names = list(maximum.keys())
    work = list(available)
    need = {n: [maximum[n][r] - allocation[n][r] for r in range(len(work))] for n in names}
    finished = {n: False for n in names}
    sequence, steps = [], []
    progress = True
    while progress:
        progress = False
        for n in names:
            if not finished[n] and all(need[n][r] <= work[r] for r in range(len(work))):
                steps.append(f"{n}: need {need[n]} <= work {work} -> can finish, returns {allocation[n]}")
                work = [work[r] + allocation[n][r] for r in range(len(work))]
                finished[n] = True
                sequence.append(n)
                progress = True
    safe = all(finished.values())
    if not safe:
        stuck = [n for n in names if not finished[n]]
        steps.append(f"No fleet among {stuck} can finish with work {work} -> UNSAFE")
    return safe, sequence, steps


def bankers_request(fleet, request, available, maximum, allocation):
    """Try to grant 'request' to 'fleet'. Returns (granted, message, steps).
    The state is changed ONLY if the request is granted."""
    need = [maximum[fleet][r] - allocation[fleet][r] for r in range(len(available))]
    if any(request[r] > need[r] for r in range(len(available))):
        return False, f"Refused: {fleet} asked for more than its declared maximum", []
    if any(request[r] > available[r] for r in range(len(available))):
        return False, f"{fleet} must WAIT: not enough resources available now", []
    # Pretend to grant, then check safety
    new_available = [available[r] - request[r] for r in range(len(available))]
    new_allocation = {n: list(a) for n, a in allocation.items()}
    new_allocation[fleet] = [allocation[fleet][r] + request[r] for r in range(len(available))]
    safe, sequence, steps = bankers_safety(new_available, maximum, new_allocation)
    if not safe:
        return False, f"Refused: granting {request} to {fleet} would make the system UNSAFE", steps
    available[:] = new_available
    allocation[fleet] = new_allocation[fleet]
    return True, f"Granted. Safe sequence: {' -> '.join(sequence)}", steps
