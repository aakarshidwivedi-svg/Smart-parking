"""
dataset_replay.py - loads the recorded parking log (smart_parking_dataset.csv),
checks it, and compares the recorded first-come-first-served (FIFO) queue with
our emergency-priority scheduler.

Nothing here is invented: arrivals, parking durations and priorities all come
from the CSV. The comparison uses a deterministic, minute-by-minute event
simulation, so it gives exactly the same numbers on every run.
"""

import csv
from datetime import datetime

REQUIRED_COLUMNS = ["timestamp", "event_type", "vehicle_id", "slot_id", "slot_status",
                    "occupied_slots", "available_slots", "waiting_vehicles", "priority", "sensor_id"]


def load_dataset(path):
    """Read the CSV and build one record per vehicle. Times are in minutes from the first event."""
    with open(path, newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        missing = [c for c in REQUIRED_COLUMNS if c not in (reader.fieldnames or [])]
        if missing:
            raise ValueError(f"Missing columns: {missing}")
        rows = list(reader)
    if not rows:
        raise ValueError("The file has no data rows")

    first = datetime.strptime(rows[0]["timestamp"], "%Y-%m-%d %H:%M:%S")
    vehicles, timeline = {}, []
    for row in rows:
        t = datetime.strptime(row["timestamp"], "%Y-%m-%d %H:%M:%S")
        minute = int((t - first).total_seconds() // 60)
        row["minute"] = minute
        timeline.append((minute, int(row["occupied_slots"]), int(row["waiting_vehicles"])))
        v = vehicles.setdefault(row["vehicle_id"], {"vid": row["vehicle_id"], "order": len(vehicles)})
        kind = row["event_type"]
        if kind == "ARRIVAL":
            v.update(arrival=minute, priority=row["priority"], sensor=row["sensor_id"])
        elif kind in ("PARKED", "ASSIGNED_FROM_WAITLIST"):
            v.update(start=minute, slot=row["slot_id"])
        elif kind == "EXIT":
            v.update(end=minute)
    for v in vehicles.values():
        if all(k in v for k in ("arrival", "start", "end")):
            v["duration"] = v["end"] - v["start"]
            v["wait"] = v["start"] - v["arrival"]
    return {"path": path, "rows": rows, "first": first,
            "vehicles": sorted(vehicles.values(), key=lambda v: (v.get("arrival", 0), v["order"])),
            "timeline": timeline}


def quality_checks(data):
    """Checks that the recorded log is consistent. Returns a list of (check, passed, detail)."""
    rows, vehicles = data["rows"], data["vehicles"]
    checks = []
    total = {int(r["occupied_slots"]) + int(r["available_slots"]) for r in rows}
    checks.append(("Occupied + available is constant", len(total) == 1, f"always {sorted(total)}"))
    capacity = max(total)
    peak = max(int(r["occupied_slots"]) for r in rows)
    checks.append(("Capacity never exceeded", peak <= capacity, f"peak {peak} of {capacity}"))
    complete = [v for v in vehicles if "duration" in v]
    checks.append(("Every vehicle arrives, parks and exits", len(complete) == len(vehicles),
                   f"{len(complete)} of {len(vehicles)}"))
    holder, double = {}, 0
    for r in rows:
        if r["event_type"] in ("PARKED", "ASSIGNED_FROM_WAITLIST"):
            double += r["slot_id"] in holder
            holder[r["slot_id"]] = r["vehicle_id"]
        elif r["event_type"] == "EXIT":
            holder.pop(r["slot_id"], None)
    checks.append(("No slot given to two vehicles", double == 0, f"{double} double bookings"))
    return checks


def simulate(vehicles, policy, total_slots=5):
    """Replays the recorded arrivals and parking durations minute by minute.
    policy = "fifo"     : the waiting queue is first-come-first-served (like the recorded log)
    policy = "priority" : emergency vehicles go first, FIFO among equal priority
    Returns {vid: start_minute} and the largest queue length."""
    rank = lambda v: (0 if v["priority"] == "Emergency" else 1, v["order"])
    pending = list(vehicles)                     # already sorted by arrival
    queue, parked, start = [], [], {}            # parked: list of (end_minute, slot)
    free = [f"S{i}" for i in range(1, total_slots + 1)]
    t, max_queue = 0, 0

    def assign():
        while free and queue:
            car = queue[0] if policy == "fifo" else min(queue, key=rank)
            queue.remove(car)
            slot = min(free)
            free.remove(slot)
            start[car["vid"]] = t
            parked.append((t + car["duration"], slot))

    while pending or queue or parked:
        for item in [p for p in parked if p[0] == t]:       # 1. cars whose time is up leave
            parked.remove(item)
            free.append(item[1])
        assign()                                            # 2. waiting cars take freed slots
        while pending and pending[0]["arrival"] == t:       # 3. new arrivals
            car = pending.pop(0)
            if free and not queue:
                queue.append(car)
                assign()
            else:
                queue.append(car)
        max_queue = max(max_queue, len(queue))
        t += 1
    return start, max_queue


def summarise(vehicles, start):
    waits = {v["vid"]: start[v["vid"]] - v["arrival"] for v in vehicles}
    normal = [waits[v["vid"]] for v in vehicles if v["priority"] != "Emergency"]
    return {"avg": sum(waits.values()) / len(waits), "max": max(waits.values()),
            "waited": sum(1 for w in waits.values() if w > 0),
            "normal_avg": sum(normal) / len(normal) if normal else 0,
            "emergency": {v["vid"]: waits[v["vid"]] for v in vehicles if v["priority"] == "Emergency"}}


def compare(data, total_slots=5):
    """Recorded log vs our FIFO model vs our priority scheduler."""
    vehicles = [v for v in data["vehicles"] if "duration" in v]
    recorded = {v["vid"]: v["start"] for v in vehicles}
    fifo, fifo_q = simulate(vehicles, "fifo", total_slots)
    prio, prio_q = simulate(vehicles, "priority", total_slots)
    matches = sum(1 for v in vehicles if fifo[v["vid"]] == recorded[v["vid"]])
    rec_q = max(w for _, _, w in data["timeline"])
    return {
        "rows": [("Recorded in dataset (FIFO)", summarise(vehicles, recorded), rec_q),
                 ("Our model, FIFO", summarise(vehicles, fifo), fifo_q),
                 ("Our model, emergency priority", summarise(vehicles, prio), prio_q)],
        "fifo_matches": matches, "vehicles": len(vehicles),
    }


def clock(data, minute):
    """Turns a minute offset back into a clock time string like 09:43."""
    from datetime import timedelta
    return (data["first"] + timedelta(minutes=minute)).strftime("%H:%M")


if __name__ == "__main__":
    # Quick text report: py -3 dataset_replay.py
    import os
    d = load_dataset(os.path.join(os.path.dirname(os.path.abspath(__file__)), "smart_parking_dataset.csv"))
    for name, ok, detail in quality_checks(d):
        print(f"{'PASS' if ok else 'FAIL'}  {name}: {detail}")
    c = compare(d)
    print(f"Our FIFO model reproduces the recorded start time of {c['fifo_matches']}/{c['vehicles']} vehicles")
    for name, s, q in c["rows"]:
        em = ", ".join(f"{k} {w} min" for k, w in s["emergency"].items())
        print(f"{name:32s} avg {s['avg']:6.1f}  normal avg {s['normal_avg']:6.1f}  max {s['max']:4d}  "
              f"max queue {q:3d}  emergency: {em}")
