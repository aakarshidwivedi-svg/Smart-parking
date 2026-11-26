import io
import sys
import os
import subprocess
import threading
from typing import Dict, Any, List

# Ensure project root is in sys.path
PROJECT_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

import parking_manager as pm
import dataset_replay as dr
import smart_parking as sp

class OriginalOSAdapter:
    """
    Direct adapter wrapping original Python OS modules:
    - smart_parking.py (Scenarios 1-5)
    - parking_manager.py (Core engine, Banker's, Semaphores, Mutex)
    - dataset_replay.py (395-row CSV replay & FIFO vs Priority)
    - smart_parking_gui.py (Desktop Tkinter launcher)
    - test_parking.py (Automated tests)
    """

    def __init__(self):
        self.dataset_path = os.path.join(PROJECT_ROOT, "smart_parking_dataset.csv")

    def _capture_stdout(self, func, *args, **kwargs) -> str:
        """Runs a python function while capturing all stdout prints."""
        old_stdout = sys.stdout
        buf = io.StringIO()
        sys.stdout = buf
        try:
            func(*args, **kwargs)
        finally:
            sys.stdout = old_stdout
        return buf.getvalue()

    def launch_desktop_gui(self) -> Dict[str, Any]:
        """Launches the original smart_parking_gui.py desktop application in a background process."""
        gui_script = os.path.join(PROJECT_ROOT, "smart_parking_gui.py")
        if not os.path.exists(gui_script):
            return {"success": False, "message": f"Script not found at {gui_script}"}

        try:
            proc = subprocess.Popen([sys.executable, gui_script], cwd=PROJECT_ROOT)
            return {
                "success": True,
                "pid": proc.pid,
                "message": f"Original Python Tkinter GUI launched successfully (PID: {proc.pid})!"
            }
        except Exception as e:
            return {"success": False, "message": f"Failed to launch GUI: {str(e)}"}

    def run_scenario(self, scenario_id: int) -> Dict[str, Any]:
        """Executes one of the 5 authentic academic OS scenarios from smart_parking.py."""
        scenarios = {
            1: (sp.scenario_1_processes, "Scenario 1: Multiprocessing & Shared Memory"),
            2: (sp.scenario_2_race_condition, "Scenario 2: Race Condition (Unsynchronized Threads)"),
            3: (sp.scenario_3_mutex, "Scenario 3: Mutual Exclusion (threading.Lock)"),
            4: (sp.scenario_4_semaphore, "Scenario 4: Counting Semaphore (Capacity Control)"),
            5: (sp.scenario_5_deadlock, "Scenario 5: Deadlock (Circular Wait) & Prevention")
        }

        if scenario_id not in scenarios:
            return {"success": False, "message": f"Invalid scenario ID {scenario_id}. Choose 1 to 5."}

        func, title = scenarios[scenario_id]
        output = self._capture_stdout(func)

        return {
            "success": True,
            "scenario_id": scenario_id,
            "title": title,
            "output": output,
            "lines": [line for line in output.split("\n") if line.strip()]
        }

    def run_bankers_safety_analysis(self) -> Dict[str, Any]:
        """Runs Banker's algorithm detailed safety evaluation from parking_manager.py."""
        # Default production state: 3 resource types (Bays, Valets, EV Chargers)
        available = [3, 3, 2]
        maximum = {
            "Taxi Fleet": [7, 5, 3],
            "Delivery Fleet": [3, 2, 2],
            "Shuttle Fleet": [9, 0, 2],
            "Corporate Fleet": [2, 2, 2],
            "VIP Fleet": [4, 3, 3]
        }
        allocation = {
            "Taxi Fleet": [0, 1, 0],
            "Delivery Fleet": [2, 0, 0],
            "Shuttle Fleet": [3, 0, 2],
            "Corporate Fleet": [2, 1, 1],
            "VIP Fleet": [0, 0, 2]
        }

        trace = pm.bankers_detailed_trace(available, maximum, allocation)
        return trace

    def request_bankers_resources(self, fleet: str, request: List[int]) -> Dict[str, Any]:
        """Evaluates a dynamic Banker's resource request using parking_manager.bankers_request."""
        available = [3, 3, 2]
        maximum = {
            "Taxi Fleet": [7, 5, 3],
            "Delivery Fleet": [3, 2, 2],
            "Shuttle Fleet": [9, 0, 2],
            "Corporate Fleet": [2, 2, 2],
            "VIP Fleet": [4, 3, 3]
        }
        allocation = {
            "Taxi Fleet": [0, 1, 0],
            "Delivery Fleet": [2, 0, 0],
            "Shuttle Fleet": [3, 0, 2],
            "Corporate Fleet": [2, 1, 1],
            "VIP Fleet": [0, 0, 2]
        }

        if fleet not in maximum:
            fleet = "Taxi Fleet"

        granted, message, steps = pm.bankers_request(fleet, request, available, maximum, allocation)
        is_safe, sequence, _ = pm.bankers_safety(available, maximum, allocation)

        return {
            "granted": granted,
            "message": message,
            "steps": steps,
            "fleet": fleet,
            "request": request,
            "is_safe": is_safe,
            "safe_sequence": sequence,
            "new_available": available,
            "new_allocation": allocation
        }

    def run_dataset_replay_analysis(self) -> Dict[str, Any]:
        """Loads smart_parking_dataset.csv, runs quality checks, and compares FIFO vs Priority."""
        if not os.path.exists(self.dataset_path):
            return {"success": False, "message": "smart_parking_dataset.csv not found"}

        data = dr.load_dataset(self.dataset_path)
        checks = dr.quality_checks(data)
        cmp_result = dr.compare(data)
        profile = dr.traffic_profile(data)

        formatted_checks = [
            {"check": c[0], "passed": bool(c[1]), "detail": str(c[2])}
            for c in checks
        ]

        return {
            "success": True,
            "total_rows": len(data["rows"]),
            "total_vehicles": len(data["vehicles"]),
            "quality_checks": formatted_checks,
            "comparison": {
                "fifo_avg_wait_min": cmp_result["fifo"]["avg_wait"],
                "priority_avg_wait_min": cmp_result["priority"]["avg_wait"],
                "emergency_fifo_wait_min": cmp_result["fifo"]["emergency_wait"],
                "emergency_priority_wait_min": cmp_result["priority"]["emergency_wait"],
                "emergency_wait_reduction_pct": round(
                    ((cmp_result["fifo"]["emergency_wait"] - cmp_result["priority"]["emergency_wait"]) / max(1, cmp_result["fifo"]["emergency_wait"])) * 100, 1
                )
            },
            "traffic_profile": profile
        }

    def run_test_suite(self) -> Dict[str, Any]:
        """Executes test_parking.py and returns detailed PASS/FAIL test output."""
        test_script = os.path.join(PROJECT_ROOT, "test_parking.py")
        try:
            res = subprocess.run(
                [sys.executable, test_script],
                cwd=PROJECT_ROOT,
                capture_output=True,
                text=True,
                timeout=30
            )
            output = res.stdout + ("\n" + res.stderr if res.stderr else "")
            lines = [l for l in output.split("\n") if l.strip()]
            pass_count = sum(1 for l in lines if l.startswith("PASS"))
            fail_count = sum(1 for l in lines if l.startswith("FAIL"))

            return {
                "success": res.returncode == 0,
                "pass_count": pass_count,
                "fail_count": fail_count,
                "total_tests": pass_count + fail_count,
                "output": output,
                "lines": lines
            }
        except Exception as e:
            return {"success": False, "message": f"Test runner error: {str(e)}"}

# Global singleton adapter instance
original_os_adapter = OriginalOSAdapter()
