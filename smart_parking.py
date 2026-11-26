"""
SMART PARKING SYSTEM - Operating Systems Case Study 3
=====================================================
Demonstrates:
  Scenario 1 : Processes        (multiprocessing.Process, shared memory)
  Scenario 2 : Race condition   (threads, NO lock)
  Scenario 3 : Mutex lock       (threading.Lock)
  Scenario 4 : Semaphore        (threading.Semaphore + threading.Lock)
  Scenario 5 : Deadlock         (two locks, circular wait) + prevention

How to run:   python smart_parking.py
Only Python's built-in libraries are used.
"""

import multiprocessing
import threading
import time
import os

# ------------------------------------------------------------------
# Common settings (assumptions)
# ------------------------------------------------------------------
TOTAL_SLOTS = 5      # parking capacity
NUM_VEHICLES = 8     # vehicles V1 .. V8
ARRIVAL_GAP = 0.3    # a new vehicle arrives every 0.3 seconds

# Fixed parking time (seconds) for each vehicle, so every run behaves the same.
PARK_TIME = {1: 4.0, 2: 3.0, 3: 5.0, 4: 3.5, 5: 4.8, 6: 1.0, 7: 1.0, 8: 1.0}


# ------------------------------------------------------------------
# Small helper functions
# ------------------------------------------------------------------
def heading(title):
    print("\n" + "=" * 70)
    print(title)
    print("=" * 70)


def log(start, message):
    # Print a message with the time (in seconds) since the scenario started
    elapsed = time.time() - start
    print(f"[{elapsed:4.1f}s] {message}", flush=True)


def find_free_slot(slots):
    # Return the index of the first free slot (0 means free), or -1 if none
    for i in range(TOTAL_SLOTS):
        if slots[i] == 0:
            return i
    return -1


def slot_picture(slots):
    # Show the parking area, e.g.  [V1] [V2] [--] [--] [--]
    picture = ""
    for s in slots:
        if s == 0:
            picture += "[--] "
        else:
            picture += f"[V{s}] "
    return picture


def result(check_name, passed):
    status = "PASS" if passed else "FAIL"
    print(f"  {status} : {check_name}")


# ==================================================================
# SCENARIO 1 : NORMAL PARKING USING SEPARATE PROCESSES
# ==================================================================
# Each vehicle is a separate OS process with its own PID and memory.
# Normal Python variables are NOT shared between processes, so we use
# multiprocessing shared memory (Value, Array) and multiprocessing
# Lock / Semaphore, which work across processes.

def vehicle_process(vid, parking_sem, slot_lock, slots, available, peak, start):
    pid = os.getpid()
    log(start, f"V{vid} (PID {pid}) arrived at the gate")

    # Ask for a parking permit. block=False means "don't wait, just try".
    if not parking_sem.acquire(block=False):
        log(start, f"V{vid} (PID {pid}) WAITING - parking full")
        parking_sem.acquire()                 # now wait until someone exits

    # ---- critical section: choose a slot and update shared data ----
    with slot_lock:
        slot = find_free_slot(slots)
        slots[slot] = vid
        available.value -= 1
        occupied = TOTAL_SLOTS - available.value
        if occupied > peak.value:
            peak.value = occupied
        log(start, f"V{vid} (PID {pid}) PARKED in Slot {slot + 1}   | available = {available.value}")

    time.sleep(PARK_TIME[vid])                # vehicle stays parked

    # ---- critical section: free the slot ----
    with slot_lock:
        slots[slot] = 0
        available.value += 1
        log(start, f"V{vid} (PID {pid}) EXITED Slot {slot + 1}      | available = {available.value}")

    parking_sem.release()                     # give the permit back


def scenario_1_processes():
    heading("SCENARIO 1: NORMAL PARKING - EACH VEHICLE IS A SEPARATE PROCESS")
    print(f"Main program PID = {os.getpid()}")
    print(f"Capacity = {TOTAL_SLOTS} slots, Vehicles = {NUM_VEHICLES}\n")

    # Shared memory that all vehicle processes can see
    available = multiprocessing.Value("i", TOTAL_SLOTS)   # free slot counter
    slots = multiprocessing.Array("i", TOTAL_SLOTS)        # 0 = free slot
    peak = multiprocessing.Value("i", 0)                   # highest occupancy seen

    parking_sem = multiprocessing.Semaphore(TOTAL_SLOTS)   # max 5 vehicles inside
    slot_lock = multiprocessing.Lock()                     # protects slot table

    start = time.time()
    processes = []
    for vid in range(1, NUM_VEHICLES + 1):
        p = multiprocessing.Process(
            target=vehicle_process,
            args=(vid, parking_sem, slot_lock, slots, available, peak, start))
        processes.append(p)
        p.start()                     # the OS creates a new process here
        time.sleep(ARRIVAL_GAP)

    for p in processes:
        p.join()                      # wait for every vehicle process to finish

    print("\nChecks:")
    result(f"Peak occupancy {peak.value} never exceeded capacity {TOTAL_SLOTS}", peak.value <= TOTAL_SLOTS)
    result(f"Available slots back to {available.value} (expected {TOTAL_SLOTS})", available.value == TOTAL_SLOTS)
    result("All slots are free at the end", list(slots) == [0] * TOTAL_SLOTS)


# ==================================================================
# SCENARIO 2 : RACE CONDITION (THREADS, NO LOCK)
# ==================================================================
# Threads live inside ONE process (the Parking Management System) and
# share its memory, so they all update the same 'parking' dictionary.

def unsafe_enter(vid, parking):
    # Step 1: READ shared data
    count = parking["available"]
    slot = find_free_slot(parking["slots"])

    # Step 2: small delay. Other threads run now and read the SAME old values.
    # This delay makes the race condition happen every time, not by chance.
    time.sleep(0.1)

    # Step 3: WRITE shared data, based on the old (stale) values
    parking["slots"][slot] = vid
    parking["available"] = count - 1
    print(f"  V{vid}: read available = {count}, took Slot {slot + 1}, wrote available = {count - 1}")


def scenario_2_race_condition():
    heading("SCENARIO 2: RACE CONDITION - 5 THREADS UPDATE SHARED DATA WITHOUT A LOCK")
    parking = {"available": TOTAL_SLOTS, "slots": [0] * TOTAL_SLOTS}
    print(f"Before: available = {parking['available']}, slots = {slot_picture(parking['slots'])}\n")

    threads = []
    for vid in range(1, 6):                       # 5 vehicles enter at the same time
        t = threading.Thread(target=unsafe_enter, args=(vid, parking))
        threads.append(t)
        t.start()
    for t in threads:
        t.join()

    print(f"\nAfter : available = {parking['available']}, slots = {slot_picture(parking['slots'])}")
    print(f"\nExpected available = 0 (5 vehicles entered). Actual = {parking['available']}")
    print("All 5 vehicles were told they got Slot 1, but Slot 1 only holds the last writer.")
    print("Lost updates: the counter and slot table are WRONG. This is a RACE CONDITION.")


# ==================================================================
# SCENARIO 3 : MUTEX LOCK (threading.Lock)
# ==================================================================

def safe_enter(vid, parking, lock):
    # Only ONE thread at a time can be inside this 'with lock' block
    with lock:
        count = parking["available"]
        slot = find_free_slot(parking["slots"])
        time.sleep(0.1)                           # same delay as Scenario 2
        parking["slots"][slot] = vid
        parking["available"] = count - 1
        print(f"  V{vid}: read available = {count}, took Slot {slot + 1}, wrote available = {count - 1}")


def scenario_3_mutex():
    heading("SCENARIO 3: MUTEX LOCK - SAME CODE, CRITICAL SECTION PROTECTED")
    parking = {"available": TOTAL_SLOTS, "slots": [0] * TOTAL_SLOTS}
    lock = threading.Lock()                       # the mutex
    print(f"Before: available = {parking['available']}, slots = {slot_picture(parking['slots'])}\n")

    threads = []
    for vid in range(1, 6):
        t = threading.Thread(target=safe_enter, args=(vid, parking, lock))
        threads.append(t)
        t.start()
    for t in threads:
        t.join()

    print(f"\nAfter : available = {parking['available']}, slots = {slot_picture(parking['slots'])}")
    print("\nChecks:")
    result(f"Available = {parking['available']} (expected 0)", parking["available"] == 0)
    used = [s for s in parking["slots"] if s != 0]
    result("Every vehicle got a different slot", len(used) == 5 and len(set(used)) == 5)


# ==================================================================
# SCENARIO 4 : SEMAPHORE (threading.Semaphore) + MUTEX
# ==================================================================
# Semaphore(5) = 5 parking permits -> controls HOW MANY vehicles are inside.
# Lock         = 1 key             -> controls WHO edits the slot table.

def vehicle_thread(vid, parking, parking_sem, lock, start):
    log(start, f"V{vid} arrived at the gate")

    # blocking=False means "try once, don't wait"
    if not parking_sem.acquire(blocking=False):
        log(start, f"V{vid} WAITING - parking full")
        parking_sem.acquire()                 # wait for a permit

    with lock:                                # critical section: allocate slot
        slot = find_free_slot(parking["slots"])
        parking["slots"][slot] = vid
        parking["available"] -= 1
        occupied = TOTAL_SLOTS - parking["available"]
        parking["peak"] = max(parking["peak"], occupied)
        log(start, f"V{vid} PARKED in Slot {slot + 1}   | available = {parking['available']} | {slot_picture(parking['slots'])}")

    time.sleep(PARK_TIME[vid])

    with lock:                                # critical section: release slot
        parking["slots"][slot] = 0
        parking["available"] += 1
        log(start, f"V{vid} EXITED Slot {slot + 1}      | available = {parking['available']} | {slot_picture(parking['slots'])}")

    parking_sem.release()                     # give permit back -> a waiting vehicle can enter


def scenario_4_semaphore():
    heading("SCENARIO 4: SEMAPHORE - CAPACITY LIMITED TO 5, EXTRA VEHICLES WAIT")
    parking = {"available": TOTAL_SLOTS, "slots": [0] * TOTAL_SLOTS, "peak": 0}
    parking_sem = threading.Semaphore(TOTAL_SLOTS)
    lock = threading.Lock()

    start = time.time()
    threads = []
    for vid in range(1, NUM_VEHICLES + 1):
        t = threading.Thread(target=vehicle_thread, args=(vid, parking, parking_sem, lock, start))
        threads.append(t)
        t.start()
        time.sleep(ARRIVAL_GAP)
    for t in threads:
        t.join()

    print("\nChecks:")
    result(f"Peak occupancy {parking['peak']} never exceeded capacity {TOTAL_SLOTS}", parking["peak"] <= TOTAL_SLOTS)
    result(f"Available slots back to {parking['available']} (expected {TOTAL_SLOTS})", parking["available"] == TOTAL_SLOTS)
    result("All slots are free at the end", parking["slots"] == [0] * TOTAL_SLOTS)


# ==================================================================
# SCENARIO 5 : DEADLOCK AND PREVENTION
# ==================================================================
# Two resources, each can be used by only ONE vehicle at a time:
#   Entry Gate  and  single-lane Ramp
# V1 (entering) needs: Gate, then Ramp
# V2 (exiting)  needs: Ramp, then Gate   <- opposite order -> deadlock

def vehicle_needs_two(name, first, first_name, second, second_name, start):
    log(start, f"{name} requests the {first_name}")
    with first:
        log(start, f"{name} HOLDS the {first_name}")
        time.sleep(0.5)                       # gives the other vehicle time to grab its first resource
        log(start, f"{name} requests the {second_name} (still holding the {first_name})")
        with second:
            log(start, f"{name} HOLDS {first_name} + {second_name} -> moving through")
            time.sleep(0.5)
    log(start, f"{name} released both resources and FINISHED")


def print_rag():
    print("""
  Resource Allocation Graph (RAG)
  Resource -> Vehicle = resource is HELD by the vehicle
  Vehicle  -> Resource = vehicle is REQUESTING the resource

            held by                requests
   [Entry Gate] ------> (V1) ------------------> [Ramp]
        ^                                           |
        |  requests                       held by   |
        +--------------- (V2) <---------------------+

  Cycle: Entry Gate -> V1 -> Ramp -> V2 -> Entry Gate
  Every resource has only one instance, so this cycle means DEADLOCK.
""")


def print_four_conditions():
    print("""
  The four necessary conditions (all are present here):
  1. Mutual Exclusion : the Gate and the Ramp can be used by only one vehicle at a time.
  2. Hold and Wait    : V1 holds the Gate while waiting for the Ramp;
                        V2 holds the Ramp while waiting for the Gate.
  3. No Preemption    : a lock cannot be taken away; only its holder can release it.
  4. Circular Wait    : V1 waits for V2, and V2 waits for V1.
""")


def scenario_5_deadlock():
    heading("SCENARIO 5A: DEADLOCK - VEHICLES TAKE RESOURCES IN OPPOSITE ORDER")
    gate = threading.Lock()
    ramp = threading.Lock()
    start = time.time()

    # daemon=True lets the program end even if these threads stay stuck forever
    v1 = threading.Thread(target=vehicle_needs_two,
                          args=("V1 (entering)", gate, "Entry Gate", ramp, "Ramp", start), daemon=True)
    v2 = threading.Thread(target=vehicle_needs_two,
                          args=("V2 (exiting) ", ramp, "Ramp", gate, "Entry Gate", start), daemon=True)
    v1.start()
    v2.start()

    # The main program acts as a watchdog: give both vehicles 3 seconds to finish
    time.sleep(3)

    if v1.is_alive() and v2.is_alive():
        log(start, "Watchdog: both vehicles are still blocked after 3 s -> DEADLOCK DETECTED")
        print("  (They would wait forever. We leave them stuck and continue with the demo.)")
    else:
        log(start, "Watchdog: no deadlock this time")

    print_rag()
    print_four_conditions()

    heading("SCENARIO 5B: PREVENTION - FIXED ORDER: ALWAYS ENTRY GATE FIRST, THEN RAMP")
    print("Rule: every vehicle must acquire the Entry Gate before the Ramp.")
    print("This removes CIRCULAR WAIT, so a cycle in the RAG can never form.\n")
    gate = threading.Lock()                   # fresh resources for the second run
    ramp = threading.Lock()
    start = time.time()

    v1 = threading.Thread(target=vehicle_needs_two,
                          args=("V1 (entering)", gate, "Entry Gate", ramp, "Ramp", start))
    v2 = threading.Thread(target=vehicle_needs_two,
                          args=("V2 (exiting) ", gate, "Entry Gate", ramp, "Ramp", start))
    v1.start()
    time.sleep(0.05)                          # V1 arrives slightly first
    v2.start()
    v1.join(timeout=5)
    v2.join(timeout=5)

    print("\nChecks:")
    result("Both vehicles finished - no deadlock", not v1.is_alive() and not v2.is_alive())


# ==================================================================
# SCENARIO 6 : BANKER'S ALGORITHM (DEADLOCK AVOIDANCE FOR FLEET BOOKINGS)
# ==================================================================
def scenario_6_bankers_algorithm():
    import parking_manager as pm

    heading("SCENARIO 6: BANKER'S ALGORITHM - DEADLOCK AVOIDANCE FOR FLEET BOOKINGS")
    print("Resources: Parking Slots (5 total), EV Fast Chargers (2 total)\n")

    available = [1, 1]
    maximum = {"Taxi fleet": [3, 1], "Delivery vans": [2, 1], "Hospital shuttle": [3, 2]}
    allocation = {"Taxi fleet": [2, 0], "Delivery vans": [1, 1], "Hospital shuttle": [1, 0]}

    need = pm.compute_need(maximum, allocation)

    print(f"{'Fleet':18s} {'Allocation':14s} {'Maximum':14s} {'Need (Max-Alloc)':18s}")
    print("-" * 68)
    for f in maximum:
        print(f"{f:18s} {str(allocation[f]):14s} {str(maximum[f]):14s} {str(need[f]):18s}")
    print("-" * 68)
    print(f"Available Resources: {available}\n")

    # Safety check on starting state
    safe, sequence, steps = pm.bankers_safety(available, maximum, allocation)
    result(f"Starting state is SAFE: {' -> '.join(sequence)}", safe)

    # Test 1: Unsafe request
    print("\nTest 1: Hospital shuttle requests [1 Slot, 1 Charger]")
    granted, msg, req_steps = pm.bankers_request("Hospital shuttle", [1, 1], list(available), maximum, allocation)
    result("Unsafe request is REFUSED (Deadlock avoided)", not granted)
    print(f"  System Message: {msg}")

    # Test 2: Safe request
    print("\nTest 2: Delivery vans request [1 Slot, 0 Chargers]")
    granted, msg, req_steps = pm.bankers_request("Delivery vans", [1, 0], available, maximum, allocation)
    result("Safe request is GRANTED", granted)
    print(f"  System Message: {msg}")
    print(f"  Available now  : {available}")


# ==================================================================
# MAIN PROGRAM
# ==================================================================
if __name__ == "__main__":
    print("SMART PARKING SYSTEM - OPERATING SYSTEMS SIMULATION")
    print(f"Capacity: {TOTAL_SLOTS} slots | Vehicles: {NUM_VEHICLES}")

    scenario_1_processes()
    scenario_2_race_condition()
    scenario_3_mutex()
    scenario_4_semaphore()
    scenario_5_deadlock()
    scenario_6_bankers_algorithm()

    heading("ALL SCENARIOS COMPLETED")
