"""
bankers_service.py - Banker's Algorithm (Deadlock Avoidance) for ParkFlow
========================================================================
Maintains Allocation, Maximum, and Need matrices with safety checks.
Used for multi-resource fleet reservations (e.g. VIP parking slots + EV fast-chargers).
"""

from typing import Dict, List, Tuple, Any

class BankersAlgorithmService:
    def __init__(self):
        self.resources = ["Parking Slots", "EV Fast-Chargers"]
        self.total = [10, 4]
        self.maximum = {
            "Taxi Fleet (Uber/Ola)": [4, 2],
            "Delivery Vans (Amazon/Blinkit)": [3, 1],
            "Hospital Ambulances": [3, 2]
        }
        self.allocation = {
            "Taxi Fleet (Uber/Ola)": [2, 1],
            "Delivery Vans (Amazon/Blinkit)": [2, 0],
            "Hospital Ambulances": [1, 1]
        }

    def get_available(self) -> List[int]:
        return [
            self.total[r] - sum(self.allocation[f][r] for f in self.allocation)
            for r in range(len(self.resources))
        ]

    def compute_need(self) -> Dict[str, List[int]]:
        return {
            f: [self.maximum[f][r] - self.allocation[f][r] for r in range(len(self.resources))]
            for f in self.maximum
        }

    def evaluate_safety(self, custom_available=None, custom_alloc=None) -> Dict[str, Any]:
        alloc = custom_alloc or self.allocation
        avail = custom_available or self.get_available()
        need = {f: [self.maximum[f][r] - alloc[f][r] for r in range(len(self.resources))] for f in self.maximum}
        work = list(avail)
        finished = {f: False for f in self.maximum}
        sequence = []
        steps = []
        iterations = []

        step_count = 1
        progress = True
        while progress:
            progress = False
            for f in self.maximum:
                if not finished[f] and all(need[f][r] <= work[r] for r in range(len(self.resources))):
                    work_before = list(work)
                    work_after = [work[r] + alloc[f][r] for r in range(len(self.resources))]
                    steps.append(
                        f"Step {step_count}: {f} Need {need[f]} <= Work {work_before} -> Executes safely. "
                        f"Releases {alloc[f]} -> New Work: {work_after}"
                    )
                    iterations.append({
                        "step": step_count,
                        "process": f,
                        "work_before": work_before,
                        "need": list(need[f]),
                        "allocation": list(alloc[f]),
                        "work_after": work_after
                    })
                    work = work_after
                    finished[f] = True
                    sequence.append(f)
                    progress = True
                    step_count += 1
                    break

        is_safe = all(finished.values())
        if not is_safe:
            unf = [f for f, done in finished.items() if not done]
            steps.append(f"UNSAFE STATE DETECTED: Fleets {unf} cannot proceed with available resources {work}. Deadlock danger.")

        return {
            "is_safe": is_safe,
            "sequence": sequence,
            "steps": steps,
            "iterations": iterations,
            "allocation": alloc,
            "maximum": self.maximum,
            "need": need,
            "available": avail,
            "total": self.total,
            "resources": self.resources
        }

    def request_resources(self, fleet: str, request: List[int]) -> Tuple[bool, str, Dict[str, Any]]:
        need = self.compute_need()
        avail = self.get_available()

        if fleet not in self.maximum:
            return False, "Unknown fleet process identifier", {}

        if any(request[r] > need[fleet][r] for r in range(len(self.resources))):
            return False, f"Refused: Request {request} exceeds declared maximum need {need[fleet]}", {}

        if any(request[r] > avail[r] for r in range(len(self.resources))):
            return False, f"Process Blocked: Requested {request} exceeds currently available {avail}", {}

        # Tentatively allocate
        new_avail = [avail[r] - request[r] for r in range(len(self.resources))]
        new_alloc = {f: list(a) for f, a in self.allocation.items()}
        new_alloc[fleet] = [new_alloc[fleet][r] + request[r] for r in range(len(self.resources))]

        safety = self.evaluate_safety(custom_available=new_avail, custom_alloc=new_alloc)
        if not safety["is_safe"]:
            return False, "Refused by Banker's Algorithm: Granting request would lead to an UNSAFE state (potential deadlock)", safety

        # Commit
        self.allocation = new_alloc
        return True, f"Request Granted. Safe Sequence: {' -> '.join(safety['sequence'])}", safety

    def release_fleet(self, fleet: str):
        if fleet in self.allocation:
            self.allocation[fleet] = [0] * len(self.resources)

    def reset(self):
        self.__init__()

bankers_service = BankersAlgorithmService()
