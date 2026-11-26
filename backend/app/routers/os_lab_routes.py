from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import List, Dict, Any
from ..os_engine.concurrency_core import concurrency_engine
from ..os_engine.bankers_service import bankers_service
from ..os_engine.deadlock_rag_service import deadlock_service
from ..os_engine.race_condition_service import race_service
from ..os_engine.original_os_adapter import original_os_adapter

router = APIRouter(prefix="/api/os-lab", tags=["Operating Systems Concurrency Lab"])

class BankerRequestPayload(BaseModel):
    fleet: str
    request: List[int]

class EmergencyPayload(BaseModel):
    vehicle_reg: str

# --- Original Python GUI & Scenario Execution Endpoints ---

@router.post("/launch-desktop-gui")
def launch_desktop_gui():
    """
    Launches the original smart_parking_gui.py Tkinter application with all 11 pages
    directly on the user's desktop in an independent process.
    """
    return original_os_adapter.launch_desktop_gui()

@router.post("/run-scenario/{scenario_id}")
def run_original_scenario(scenario_id: int):
    """
    Executes one of the 5 authentic Python OS scenarios from smart_parking.py
    and captures exact stdout execution trace.
    """
    res = original_os_adapter.run_scenario(scenario_id)
    if not res.get("success"):
        raise HTTPException(status_code=400, detail=res.get("message"))
    return res

@router.get("/bankers-trace")
def get_original_bankers_trace():
    """
    Runs the exact bankers_detailed_trace() from parking_manager.py with Allocation,
    Maximum, and Need matrices, Work vector progression, and step-by-step verification.
    """
    return original_os_adapter.run_bankers_safety_analysis()

@router.post("/bankers/request-original")
def request_bankers_original(payload: BankerRequestPayload):
    """
    Executes parking_manager.bankers_request() to grant or deny resource claims
    while avoiding deadlocks.
    """
    return original_os_adapter.request_bankers_resources(payload.fleet, payload.request)

@router.get("/dataset-analytics")
def get_original_dataset_analytics():
    """
    Loads smart_parking_dataset.csv, executes quality checks, and runs the FIFO vs
    Priority scheduler comparison from dataset_replay.py.
    """
    return original_os_adapter.run_dataset_replay_analysis()

@router.post("/run-tests")
def run_original_test_suite():
    """
    Runs test_parking.py on-demand and returns the real PASS/FAIL verification list.
    """
    return original_os_adapter.run_test_suite()

# --- Existing Endpoints ---

@router.get("/status")
def get_concurrency_status():
    return {
        "capacity_semaphore": {
            "capacity": concurrency_engine.capacity,
            "description": "Counting Semaphore limits maximum simultaneous facility load"
        },
        "waiting_queue": concurrency_engine.get_queue_snapshot(),
        "stats": concurrency_engine.stats
    }

@router.post("/race-demo/unsynchronized")
def run_race_condition():
    return race_service.run_unsynchronized_race()

@router.post("/race-demo/mutex")
def run_mutex_protection():
    return race_service.run_mutex_protected()

@router.get("/bankers/state")
def get_bankers_state():
    return bankers_service.evaluate_safety()

@router.post("/bankers/request")
def request_bankers_resources(payload: BankerRequestPayload):
    granted, message, details = bankers_service.request_resources(payload.fleet, payload.request)
    return {
        "granted": granted,
        "message": message,
        "details": details
    }

@router.post("/bankers/reset")
def reset_bankers():
    bankers_service.reset()
    return bankers_service.evaluate_safety()

@router.get("/deadlock/state")
def get_deadlock_state():
    return {
        "status": deadlock_service.status,
        "nodes": deadlock_service.nodes,
        "edges": deadlock_service.edges,
        "conditions": deadlock_service.coffman_conditions
    }

@router.post("/deadlock/simulate")
def simulate_deadlock():
    return deadlock_service.simulate_deadlock_scenario()

@router.post("/deadlock/prevent")
def prevent_deadlock():
    return deadlock_service.simulate_prevention_scenario()

@router.post("/deadlock/reset")
def reset_deadlock():
    deadlock_service.reset()
    return get_deadlock_state()

@router.post("/enqueue-emergency")
def enqueue_emergency(payload: EmergencyPayload):
    concurrency_engine.enqueue_vehicle(payload.vehicle_reg.upper(), is_emergency=True)
    return {
        "message": f"Emergency vehicle {payload.vehicle_reg.upper()} enqueued with highest priority (P0)!",
        "queue": concurrency_engine.get_queue_snapshot()
    }
