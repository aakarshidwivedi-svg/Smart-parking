"""
race_condition_service.py - Live Race Condition & Mutex Demonstration
=====================================================================
Shows what happens when 5 concurrent threads read and update a shared counter
with NO synchronization vs when protected by a Mutex Lock.
"""

import threading
import time
from typing import Dict, List, Any

class RaceConditionDemoService:
    def run_unsynchronized_race(self) -> Dict[str, Any]:
        """Runs 5 concurrent threads reading & overwriting shared slot counter without lock."""
        shared_state = {"available": 5, "slots": [0] * 5}
        thread_logs = []

        def worker(vid: int):
            count = shared_state["available"]
            slot = 0
            thread_logs.append({
                "thread_id": f"Thread-V{vid}",
                "read_value": count,
                "action": f"Read count={count}, picked Slot 1",
                "step": "read"
            })
            time.sleep(0.05)  # Force context switch
            shared_state["slots"][slot] = vid
            shared_state["available"] = count - 1
            thread_logs.append({
                "thread_id": f"Thread-V{vid}",
                "wrote_value": count - 1,
                "action": f"Wrote count={count - 1}, parked into Slot 1",
                "step": "write"
            })

        threads = [threading.Thread(target=worker, args=(i,)) for i in range(1, 6)]
        for t in threads: t.start()
        for t in threads: t.join()

        return {
            "mode": "race_condition (no lock)",
            "expected_available": 0,
            "actual_available": shared_state["available"],
            "lost_updates": 5 - (5 - shared_state["available"]),
            "is_corrupted": shared_state["available"] != 0,
            "logs": thread_logs,
            "conclusion": f"CRITICAL SECTION FAILURE: All 5 threads read stale value 5 and overwrote with 4. Final available = {shared_state['available']} instead of 0."
        }

    def run_mutex_protected(self) -> Dict[str, Any]:
        """Runs 5 concurrent threads with critical section serialized by threading.Lock."""
        shared_state = {"available": 5, "slots": [0] * 5}
        lock = threading.Lock()
        thread_logs = []

        def worker(vid: int):
            with lock:  # Mutual exclusion
                count = shared_state["available"]
                slot = 5 - count
                thread_logs.append({
                    "thread_id": f"Thread-V{vid}",
                    "read_value": count,
                    "action": f"Acquired Mutex Lock. Read count={count}, assigned Slot {slot + 1}",
                    "step": "read"
                })
                time.sleep(0.02)
                shared_state["slots"][slot] = vid
                shared_state["available"] = count - 1
                thread_logs.append({
                    "thread_id": f"Thread-V{vid}",
                    "wrote_value": count - 1,
                    "action": f"Wrote count={count - 1}, released Mutex Lock",
                    "step": "write"
                })

        threads = [threading.Thread(target=worker, args=(i,)) for i in range(1, 6)]
        for t in threads: t.start()
        for t in threads: t.join()

        return {
            "mode": "mutex_protected (threading.Lock)",
            "expected_available": 0,
            "actual_available": shared_state["available"],
            "lost_updates": 0,
            "is_corrupted": False,
            "logs": thread_logs,
            "conclusion": "MUTEX SUCCESS: threading.Lock serialized access to shared memory. Available = 0 and each vehicle received a distinct slot."
        }

race_service = RaceConditionDemoService()
