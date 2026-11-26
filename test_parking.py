"""
test_parking.py - automatic tests for the Smart Parking Management System.
Run on Windows:   py -3 test_parking.py
Every test prints PASS or FAIL. No extra libraries are needed.
"""

import os
import threading
import time

import parking_manager as pm
import dataset_replay as dr

results = []


def check(name, condition, detail=""):
    results.append(condition)
    print(f"{'PASS' if condition else 'FAIL'}  {name}" + (f"  ({detail})" if detail else ""))


def new_lot(log=None):
    return pm.ParkingManager(5, notify=(lambda *e: log.append(e)) if log is not None else None, gate_time=0.05)


# 1. Capacity and concurrency: 30 cars through 2 entry and 2 exit gates at once
def test_concurrency():
    m = new_lot()
    peak_seen = []
    threads = [threading.Thread(target=pm.vehicle_trip,
                                args=(m, f"V{i}", False, f"Entry {'AB'[i % 2]}", f"Exit {'AB'[i % 2]}", 0.1))
               for i in range(30)]
    stop = threading.Event()

    def monitor():                         # checks the safety rules while cars are moving
        while not stop.is_set():
            m.check_invariants()
            peak_seen.append(m.snapshot()["occupied"])
            time.sleep(0.005)
    mon = threading.Thread(target=monitor)
    mon.start()
    [t.start() for t in threads]
    [t.join(20) for t in threads]
    stop.set()
    mon.join()
    snap = m.snapshot()
    check("30 cars, 2 entry + 2 exit gates: never more than 5 parked", max(peak_seen) <= 5, f"peak {max(peak_seen)}")
    check("All 30 cars served and every slot free at the end (no deadlock)",
          snap["served"] == 30 and snap["free"] == 5 and not any(t.is_alive() for t in threads))


# 2. Gates really work in parallel
def test_gates_parallel():
    m = pm.ParkingManager(5, gate_time=0.5)
    start = time.time()
    a = threading.Thread(target=m.park, args=("GA", False, "Entry A"))
    b = threading.Thread(target=m.park, args=("GB", False, "Entry B"))
    a.start(); b.start(); a.join(); b.join()
    both = time.time() - start
    check("Two different gates are used at the same time", both < 0.9, f"2 cars in {both:.2f} s, one gate needs 0.5 s each")


# 3. Double booking: 20 users book the same slot at the same instant
def test_double_booking():
    m = new_lot()
    results_local, barrier = [], threading.Barrier(20)

    def user(n):
        barrier.wait()
        results_local.append(m.reserve("S3", f"U{n}", timeout=5))
    threads = [threading.Thread(target=user, args=(n,)) for n in range(20)]
    [t.start() for t in threads]
    [t.join() for t in threads]
    check("20 simultaneous bookings of S3: exactly 1 succeeds", results_local.count(True) == 1,
          f"{results_local.count(True)} succeeded")


# 4. Reservation timeout and reserved arrival
def test_reservations():
    m = new_lot()
    m.reserve("S2", "R1", timeout=0.3)
    time.sleep(0.6)
    check("Reservation is released automatically after the timeout", m.snapshot()["slots"]["S2"]["state"] == "free")
    m.reserve("S4", "R2", timeout=5)
    slot = m.park("R2")
    check("A car that arrives in time gets its reserved slot", slot == "S4")


# 5. Emergency priority scheduling
def test_priority():
    log = []
    m = new_lot(log)
    leave = {}
    for i in range(5):                                  # fill the lot
        leave[f"P{i}"] = threading.Event()
        threading.Thread(target=pm.vehicle_trip, args=(m, f"P{i}", False, "Entry A", "Exit A", 10, leave[f"P{i}"])).start()
    time.sleep(0.6)
    for vid, emergency in [("N1", False), ("N2", False), ("N3", False), ("AMB", True)]:
        leave[vid] = threading.Event()
        threading.Thread(target=pm.vehicle_trip, args=(m, vid, emergency, "Entry B", "Exit B", 10, leave[vid])).start()
        time.sleep(0.15)
    order = [v for p, v in m.snapshot()["queue"]]
    check("Ambulance arrived last but is first in the waiting queue", order[0] == "AMB", str(order))
    leave["P0"].set()
    time.sleep(0.4)
    parked = [e[1] for e in log if e[0] == "park"]
    check("When a slot frees, the ambulance gets it before earlier normal cars", parked[5] == "AMB", f"6th to park: {parked[5]}")
    leave["P1"].set()
    time.sleep(0.4)
    parked = [e[1] for e in log if e[0] == "park"]
    check("Normal cars keep first-come-first-served order", parked[6] == "N1", f"7th to park: {parked[6]}")
    for e in leave.values():
        e.set()


# 6. Banker's algorithm
def test_bankers():
    available = [1, 1]
    maximum = {"Taxi": [3, 1], "Delivery": [2, 1], "Shuttle": [3, 2]}
    allocation = {"Taxi": [2, 0], "Delivery": [1, 1], "Shuttle": [1, 0]}
    safe, sequence, _ = pm.bankers_safety(available, maximum, allocation)
    check("Banker's: starting state is safe", safe, " -> ".join(sequence))
    granted, _, _ = pm.bankers_request("Shuttle", [1, 1], available, maximum, allocation)
    check("Banker's: unsafe request is refused and nothing changes", not granted and available == [1, 1])
    granted, msg, _ = pm.bankers_request("Delivery", [1, 0], available, maximum, allocation)
    check("Banker's: safe request is granted", granted and available == [0, 1], msg)
    granted, msg, _ = pm.bankers_request("Taxi", [2, 0], available, maximum, allocation)
    check("Banker's: request above the declared maximum is refused", not granted, msg)


# 7. Dataset
def test_dataset():
    path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "smart_parking_dataset.csv")
    if not os.path.exists(path):
        check("Dataset file found", False, path)
        return
    data = dr.load_dataset(path)
    check("Dataset loads with all 10 columns", len(data["rows"]) > 0, f"{len(data['rows'])} rows")
    check("All dataset quality checks pass", all(ok for _, ok, _ in dr.quality_checks(data)))
    c = dr.compare(data)
    check("Our FIFO model reproduces the recorded log", c["fifo_matches"] == c["vehicles"],
          f"{c['fifo_matches']}/{c['vehicles']} vehicles")
    rec, pri = c["rows"][0][1]["emergency"], c["rows"][2][1]["emergency"]
    check("Priority scheduling cuts every emergency wait", all(pri[v] < rec[v] for v in rec),
          ", ".join(f"{v}: {rec[v]} -> {pri[v]} min" for v in rec))


if __name__ == "__main__":
    start = time.time()
    for test in [test_concurrency, test_gates_parallel, test_double_booking, test_reservations,
                 test_priority, test_bankers, test_dataset]:
        test()
    print(f"\n{results.count(True)} of {len(results)} checks passed in {time.time() - start:.1f} s")
