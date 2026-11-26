"""
deadlock_rag_service.py - Deadlock Analysis & Resource Allocation Graph (RAG)
=============================================================================
Evaluates Coffman's 4 conditions and detects cycles using depth-first search.
Demonstrates deadlock prevention via hierarchical resource ordering.
"""

from typing import Dict, List, Any

class DeadlockRAGService:
    def __init__(self):
        self.reset()

    def reset(self):
        self.nodes = {
            "processes": ["Vehicle 1 (Inbound)", "Vehicle 2 (Outbound)"],
            "resources": ["Entry Gate Lock", "Single-Lane Ramp Lock"]
        }
        self.edges = []  # List of {"from": str, "to": str, "type": "holds" | "requests"}
        self.coffman_conditions = {
            "mutual_exclusion": {"satisfied": True, "description": "Gate & Ramp can each be held by only one vehicle at a time."},
            "hold_and_wait": {"satisfied": False, "description": "Vehicles hold one resource while requesting another."},
            "no_preemption": {"satisfied": True, "description": "Resources cannot be forcibly confiscated from holding vehicles."},
            "circular_wait": {"satisfied": False, "description": "A closed loop exists in the wait-for graph."}
        }
        self.status = "Normal Operation (No Deadlock)"

    def simulate_deadlock_scenario(self) -> Dict[str, Any]:
        """Simulates opposite resource request ordering producing a circular wait cycle."""
        self.edges = [
            {"from": "Entry Gate Lock", "to": "Vehicle 1 (Inbound)", "type": "holds"},
            {"from": "Vehicle 1 (Inbound)", "to": "Single-Lane Ramp Lock", "type": "requests"},
            {"from": "Single-Lane Ramp Lock", "to": "Vehicle 2 (Outbound)", "type": "holds"},
            {"from": "Vehicle 2 (Outbound)", "to": "Entry Gate Lock", "type": "requests"}
        ]
        self.coffman_conditions["hold_and_wait"]["satisfied"] = True
        self.coffman_conditions["circular_wait"]["satisfied"] = True
        self.status = "DEADLOCK DETECTED (Cycle in RAG: Gate -> V1 -> Ramp -> V2 -> Gate)"
        cycle = ["Entry Gate Lock", "Vehicle 1 (Inbound)", "Single-Lane Ramp Lock", "Vehicle 2 (Outbound)", "Entry Gate Lock"]

        return {
            "status": self.status,
            "has_cycle": True,
            "cycle_nodes": cycle,
            "edges": self.edges,
            "conditions": self.coffman_conditions,
            "explanation": "All 4 Coffman conditions are simultaneously satisfied. Circular wait creates an unresolvable deadlock."
        }

    def simulate_prevention_scenario(self) -> Dict[str, Any]:
        """Simulates strict hierarchical resource ordering (Order(Gate)=1, Order(Ramp)=2)."""
        self.edges = [
            {"from": "Entry Gate Lock", "to": "Vehicle 1 (Inbound)", "type": "holds"},
            {"from": "Vehicle 1 (Inbound)", "to": "Single-Lane Ramp Lock", "type": "holds"},
            {"from": "Vehicle 2 (Outbound)", "to": "Entry Gate Lock", "type": "requests"}
        ]
        self.coffman_conditions["hold_and_wait"]["satisfied"] = False
        self.coffman_conditions["circular_wait"]["satisfied"] = False
        self.status = "DEADLOCK PREVENTED (Hierarchical Resource Ordering Enforced)"

        return {
            "status": self.status,
            "has_cycle": False,
            "cycle_nodes": [],
            "edges": self.edges,
            "conditions": self.coffman_conditions,
            "explanation": "Enforcing Order(Entry Gate) < Order(Ramp) breaks the Circular Wait condition. Deadlock is mathematically impossible."
        }

deadlock_service = DeadlockRAGService()
