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


def average_duration(data):
    """Computes average parking duration in minutes across all vehicles with complete trips."""
    durations = [v["duration"] for v in data["vehicles"] if "duration" in v]
    return (sum(durations) / len(durations)) if durations else 0.0


def hourly_analytics(data):
    """Groups arrivals and occupancy by hour to identify peak parking hours."""
    from datetime import timedelta
    first = data["first"]
    hourly = {}
    for v in data["vehicles"]:
        arr_min = v.get("arrival", 0)
        dt = first + timedelta(minutes=arr_min)
        hour_key = dt.strftime("%H:00")
        hourly.setdefault(hour_key, {"arrivals": 0, "emergency": 0, "total_wait": 0, "count_wait": 0})
        hourly[hour_key]["arrivals"] += 1
        if v.get("priority") == "Emergency":
            hourly[hour_key]["emergency"] += 1
        if "wait" in v:
            hourly[hour_key]["total_wait"] += v["wait"]
            hourly[hour_key]["count_wait"] += 1

    timeline_hours = {}
    for minute, occ, wait in data["timeline"]:
        dt = first + timedelta(minutes=minute)
        hour_key = dt.strftime("%H:00")
        timeline_hours.setdefault(hour_key, {"occ_samples": [], "wait_samples": []})
        timeline_hours[hour_key]["occ_samples"].append(occ)
        timeline_hours[hour_key]["wait_samples"].append(wait)

    result = []
    all_hours = sorted(set(list(hourly.keys()) + list(timeline_hours.keys())))
    for h in all_hours:
        arr = hourly.get(h, {}).get("arrivals", 0)
        em = hourly.get(h, {}).get("emergency", 0)
        t_data = timeline_hours.get(h, {"occ_samples": [0], "wait_samples": [0]})
        occ_samples = t_data["occ_samples"] or [0]
        wait_samples = t_data["wait_samples"] or [0]
        avg_occ = sum(occ_samples) / len(occ_samples)
        max_occ = max(occ_samples)
        max_wait = max(wait_samples)
        result.append({
            "hour": h,
            "arrivals": arr,
            "emergency": em,
            "avg_occupancy": round(avg_occ, 1),
            "peak_occupancy": max_occ,
            "peak_queue": max_wait
        })
    return result


def slot_utilization(data, total_slots=5):
    """Calculates percentage of time each slot was occupied over the timeline."""
    total_minutes = data["timeline"][-1][0] if data["timeline"] else 1
    slot_minutes = {f"S{i}": 0 for i in range(1, total_slots + 1)}
    for v in data["vehicles"]:
        slot = v.get("slot")
        if slot and slot in slot_minutes and "duration" in v:
            slot_minutes[slot] += v["duration"]

    utilization = {}
    for s, mins in slot_minutes.items():
        pct = (mins / total_minutes * 100) if total_minutes else 0.0
        utilization[s] = {
            "minutes": mins,
            "total_minutes": total_minutes,
            "percentage": round(min(100.0, pct), 1)
        }
    return utilization


def export_report_text(data):
    """Generates an executive analytical report string from dataset records."""
    d = data
    vehicles = [v for v in d["vehicles"] if "duration" in v]
    emergencies = [v["vid"] for v in vehicles if v.get("priority") == "Emergency"]
    checks = quality_checks(d)
    comp = compare(d)
    hourly = hourly_analytics(d)
    util = slot_utilization(d)

    lines = [
        "=" * 72,
        "SMART PARKING MANAGEMENT SYSTEM — ANALYTICAL AUDIT REPORT",
        "=" * 72,
        f"Dataset File        : {d.get('path', 'smart_parking_dataset.csv')}",
        f"Total Event Records : {len(d['rows'])} rows",
        f"Total Vehicles      : {len(vehicles)} vehicles ({len(emergencies)} emergency)",
        f"Time Span           : {clock(d, 0)} to {clock(d, d['timeline'][-1][0])}",
        f"Average Duration    : {average_duration(d):.1f} minutes",
        "-" * 72,
        "1. DATA INTEGRITY AUDIT",
    ]
    for check_name, passed, detail in checks:
        lines.append(f"  [{'PASS' if passed else 'FAIL'}] {check_name:40s} : {detail}")

    lines.extend([
        "-" * 72,
        "2. SCHEDULING COMPARISON (FIFO vs OS PRIORITY SCHEDULER)",
        f"{'Policy':32s} {'Avg Wait':10s} {'Norm Avg':10s} {'Max Wait':10s} {'Peak Queue':10s}"
    ])
    for name, s, q in comp["rows"]:
        lines.append(f"{name:32s} {s['avg']:8.1f}m {s['normal_avg']:8.1f}m {s['max']:8d}m {q:8d}")

    lines.append("\n  Emergency Vehicle Response Time Impact:")
    rec_em = comp["rows"][0][1]["emergency"]
    prio_em = comp["rows"][2][1]["emergency"]
    for e in emergencies:
        r_w, p_w = rec_em.get(e, 0), prio_em.get(e, 0)
        saved = r_w - p_w
        pct = (saved / r_w * 100) if r_w else 0
        lines.append(f"    - {e}: FIFO {r_w} min -> Priority {p_w} min (Saved {saved} min, -{pct:.0f}%)")

    lines.extend([
        "-" * 72,
        "3. HOURLY TRAFFIC & PEAK ANALYSIS",
        f"{'Hour':8s} {'Arrivals':10s} {'Emergency':12s} {'Avg Occ':10s} {'Peak Occ':10s} {'Peak Queue':10s}"
    ])
    for h in hourly:
        lines.append(f"{h['hour']:8s} {h['arrivals']:8d}   {h['emergency']:8d}     {h['avg_occupancy']:6.1f}/5    {h['peak_occupancy']:6d}/5    {h['peak_queue']:6d}")

    lines.extend([
        "-" * 72,
        "4. SLOT UTILIZATION BREAKDOWN",
    ])
    for s, info in util.items():
        lines.append(f"  {s}: {info['minutes']} minutes occupied ({info['percentage']}%)")

    lines.append("=" * 72)
    return "\n".join(lines)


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
