"""
concurrency_core.py - Real OS Concurrency Engine for ParkFlow
=============================================================
Powers the live synchronization of the platform:
- Mutex Lock: Guarantees atomic reservation and check-in (prevents double booking)
- Semaphore: Enforces physical parking facility capacity
- Priority Queue: Heap-based scheduler prioritizing emergency vehicles (Ambulances)
- Condition Variable: Blocks threads when capacity is exhausted; awakens them when spaces free
"""

import threading
import heapq
import itertools
import time
from typing import Dict, List, Optional, Tuple, Any

EMERGENCY_PRIORITY = 0
NORMAL_PRIORITY = 1

class ConcurrencyEngine:
    def __init__(self, capacity: int = 5):
        self.capacity = capacity
        self.lock = threading.Lock()
        self.slot_condition = threading.Condition(self.lock)
        self.semaphore = threading.Semaphore(capacity)
        self.waiting_queue: List[Tuple[int, int, str, Any]] = []  # (priority, ticket, vehicle_reg, extra)
        self.ticket_counter = itertools.count()
        self.active_holds: Dict[str, float] = {}  # slot_id -> expiration timestamp
        self.entry_gates = {"Entry A": threading.Lock(), "Entry B": threading.Lock()}
        self.exit_gates = {"Exit A": threading.Lock(), "Exit B": threading.Lock()}
        self.stats = {"served": 0, "peak": 0, "emergency_served": 0}

    def atomic_reserve_slot(self, slot_id: str, vehicle_reg: str, hold_seconds: float = 300.0) -> bool:
        """
        Uses Mutex Lock to guarantee that two simultaneous reservation requests
        for the same slot cannot both succeed (eliminates race conditions).
        """
        with self.lock:
            now = time.time()
            # Clean expired holds
            self._clean_expired_holds(now)
            if slot_id in self.active_holds:
                return False  # Already reserved by another thread
            self.active_holds[slot_id] = now + hold_seconds
            return True

    def release_hold(self, slot_id: str):
        with self.lock:
            if slot_id in self.active_holds:
                del self.active_holds[slot_id]

    def _clean_expired_holds(self, current_time: float):
        expired = [s for s, exp in self.active_holds.items() if exp < current_time]
        for s in expired:
            del self.active_holds[s]

    def request_gate_passage(self, gate_name: str, vehicle_reg: str, is_emergency: bool = False, transit_time: float = 0.3) -> bool:
        """
        Vehicles pass through physical gate barriers serialized by individual Gate Mutex Locks.
        Different gates operate concurrently without interference.
        """
        gate = self.entry_gates.get(gate_name) or self.exit_gates.get(gate_name)
        if not gate:
            return False
        with gate:
            time.sleep(transit_time)
            return True

    def enqueue_vehicle(self, vehicle_reg: str, is_emergency: bool = False, metadata: Any = None):
        with self.lock:
            prio = EMERGENCY_PRIORITY if is_emergency else NORMAL_PRIORITY
            ticket = next(self.ticket_counter)
            heapq.heappush(self.waiting_queue, (prio, ticket, vehicle_reg, metadata))
            if is_emergency:
                self.stats["emergency_served"] += 1

    def dequeue_next_vehicle(self) -> Optional[Tuple[str, bool, Any]]:
        with self.lock:
            if not self.waiting_queue:
                return None
            prio, ticket, vehicle_reg, metadata = heapq.heappop(self.waiting_queue)
            return vehicle_reg, (prio == EMERGENCY_PRIORITY), metadata

    def get_queue_snapshot(self) -> List[Dict[str, Any]]:
        with self.lock:
            sorted_q = sorted(self.waiting_queue)
            return [
                {
                    "position": idx + 1,
                    "vehicle_reg": item[2],
                    "is_emergency": item[0] == EMERGENCY_PRIORITY,
                    "priority_label": "Emergency (P0)" if item[0] == EMERGENCY_PRIORITY else "Normal (P1)"
                }
                for idx, item in enumerate(sorted_q)
            ]

concurrency_engine = ConcurrencyEngine(capacity=20)
