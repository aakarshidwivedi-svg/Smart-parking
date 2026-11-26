# ParkFlow — Enterprise Smart Parking Management Platform & OS Concurrency Engine

> **"Smart parking. Seamless journeys."**

> *A production-grade full-stack mobility platform inspired by Park+ and SpotHero, powered by genuine Operating Systems concurrency, synchronization primitives, and deadlock avoidance algorithms.*

---

## 1. Executive Summary & Transformation

ParkFlow is a full-stack Smart Parking Management Platform that serves two complementary purposes:
1. **Real-World Mobility SaaS Product**: A modern consumer and facility operator application for pre-booking bays, IoT ultrasonic sensor monitoring, QR gate check-in, automated exit toll calculation, and simulated digital payments.
2. **Underlying OS Concurrency Engine**: Retains and enhances all core Operating Systems principles—Mutual Exclusion Locks (`threading.Lock`), Counting Semaphores (`threading.Semaphore`), Condition Variables (`threading.Condition`), Min-Heap Priority Queues (`heapq`), Banker's Algorithm safety matrices, and Resource Allocation Graph (RAG) cycle detection.

All OS demonstrations are housed cleanly in a dedicated **OS Concurrency Lab** module, ensuring the primary user experience focuses on real-world parking operations.

---

## 2. Platform Architecture

```mermaid
flowchart TD
    subgraph Frontend["React 18 + Vite + TypeScript + Tailwind CSS"]
        LP[Landing Page & Search]
        FP[Find Parking & Vector Radar Map]
        FD[Facility Detail & Live Bay Grid]
        CD[Customer Dashboard & QR Pass]
        GK[Gate Terminal: Entry & Exit Kiosk]
        AW[Admin Workspace & Sensor Mesh]
        OSL[OS Concurrency Lab]
    end

    subgraph Backend["FastAPI + SQLAlchemy + SQLite"]
        AUTH[JWT Auth & Password Hashing]
        FAC[Facilities & Slots API]
        BOOK[Atomic Concurrency Booking]
        SESS[Gate Sessions & Duration Engine]
        PAY[Simulated Payment Gateway]
        WS[WebSocket Real-Time Broadcast]
    end

    subgraph OSEngine["Core Operating Systems Engine"]
        MUTEX[Mutex Locks: Race Condition Protection]
        SEM[Counting Semaphore: Capacity Limits]
        CV[Condition Variable: Wait/Notify on Full]
        PQ[Min-Heap Priority Queue: Ambulance Priority]
        BANKER[Banker's Algorithm: Safe Sequence Engine]
        RAG[RAG & Cycle Detector: Deadlock Prevention]
    end

    LP --> FAC
    FP --> FAC
    FD --> BOOK
    CD --> SESS
    GK --> SESS
    AW --> FAC
    OSL --> OSEngine

    BOOK --> MUTEX
    SESS --> MUTEX
    SESS --> SEM
    SESS --> PQ
    BOOK --> WS
    SESS --> WS
```

---

## 3. Core Product Modules

### A. Customer Experience (Park+ / SpotHero Inspired)
- **Landing Page**: Modern mobility hero banner with dynamic city search widget (Mumbai, Bengaluru, New Delhi, Gurugram), live bay availability ticker, 3-step walkthrough, and featured hubs.
- **Find Parking Hubs**: Search by city, street, or amenities (EV charging, covered parking). Includes a vector radar geospatial map showing facility markers colored by live occupancy.
- **Interactive Bay Layout & Slot Selection**: Multi-level visual grid with real-time status indicators (Available: Green, Occupied: Red, Reserved: Amber, VIP: Purple). Includes filters for Regular, EV Supercharge, Accessible, and Bike bays.
- **Atomic Reservation**: Every bay reservation is guarded by an in-memory Mutex Lock to guarantee zero race conditions and zero double bookings under concurrent traffic.
- **Digital Parking Pass**: Customer dashboard displays active reservations with booking reference codes (e.g., `PKF-478273`), digital QR codes for barrier scanners, and real-time active parking session timers.
- **Simulated Payment Gateway**: Supports UPI (GPay/PhonePe) and Credit/Debit Cards with simulated success and failure test paths, instant transaction IDs, and downloadable receipts.

### B. Gate Terminal Kiosk (Entry Gate 1 & Exit Gate 2)
- **Gate 1 Entry**: Driver scans QR booking code or enters license plate for walk-in entry. The system acquires the gate mutex lock, checks facility capacity, assigns the optimal bay, and actuates the boom barrier (with animation and live audio-visual telemetry).
- **Gate 2 Exit**: Driver inputs license plate to retrieve active session, calculates exact elapsed parking duration, applies tiered hourly rates and daily caps, settles payment, and releases the bay.

### C. Admin & Operations Workspace
- **Multi-Hub KPI Dashboard**: Real-time metrics across 4 metro facilities (53 total bays, live occupancy percentage, active vehicle sessions, daily revenue).
- **IoT Ultrasonic Sensor Mesh**: 53 ultrasonic sensors reporting distance (cm), battery percentage, signal strength, and state changes broadcasted via WebSockets.
- **Gate Mutex & Semaphore Telemetry**: Live status of gate passage locks and counting semaphore permits.

### D. Operating Systems Concurrency Lab
Housed in `/os-lab`, this dedicated interactive laboratory contains 4 core modules:
1. **Critical Section & Race Condition**: Parallel benchmark executing 10 concurrent vehicle threads against a shared bay with and without Mutex synchronization, visually demonstrating lost updates vs. mutual exclusion.
2. **Banker's Algorithm**: Visual matrices for Allocation, Maximum Demand, and Need ($Need = Max - Allocation$) with safe sequence calculation ($\langle P_0, P_1, P_3, P_2, P_4 \rangle$) and dynamic resource request evaluation.
3. **Deadlock & Resource Allocation Graph (RAG)**: Directed graph topology visualizer with cycle detection (Tarjan/DFS algorithm), Coffman's 4 necessary conditions checklist, and Havender's resource ordering prevention.
4. **Synchronization Primitives**: Deep dive into counting semaphores, producer-consumer condition variables, and emergency min-heap priority queues (where emergency ambulances preempt standard cars).

---

## 4. Verification & Test Suite

### OS Test Suite (`python test_parking.py`)
```
PASS  30 cars, 2 entry + 2 exit gates: never more than 5 parked  (peak 4)
PASS  All 30 cars served and every slot free at the end (no deadlock)
PASS  Two different gates are used at the same time  (2 cars in 0.51 s)
PASS  20 simultaneous bookings of S3: exactly 1 succeeds  (1 succeeded)
PASS  Reservation is released automatically after the timeout
PASS  A car that arrives in time gets its reserved slot
PASS  Ambulance arrived last but is first in the waiting queue
PASS  When a slot frees, the ambulance gets it before earlier normal cars
PASS  Normal cars keep first-come-first-served order
PASS  Banker's: starting state is safe  (Taxi -> Delivery -> Shuttle)
PASS  Banker's: unsafe request is refused and nothing changes
PASS  Banker's: safe request is granted
PASS  Banker's: request above the declared maximum is refused
PASS  Dataset loads with all 10 columns  (395 rows)
PASS  All dataset quality checks pass
PASS  Our FIFO model reproduces the recorded log  (100/100 vehicles)
PASS  Priority scheduling cuts every emergency wait

17 of 17 checks passed in 4.5 s
```

### Full-Stack Integration Suite (`python backend/test_api_integration.py`)
```
--- 1. Testing Root & Health ---
Root health check: {'service': 'ParkFlow Enterprise API', 'status': 'online'}

--- 2. Testing Facilities API ---
Loaded 4 facilities: ['ParkFlow Hub — BKC', 'ParkFlow TechPark — Indiranagar', 'ParkFlow Metro — Connaught Place', 'ParkFlow CyberHub — DLF']

--- 3. Testing Auth Login ---
Logged in user: Rahul Sharma (Role: customer)

--- 4. Testing Slot & Facility Details ---
Facility 'ParkFlow Hub — BKC' has 15 slots

--- 5. Testing Concurrency Atomic Booking ---
Created reservation: PKF-478273 for Slot EV-02 (Total: ₹65.0)

--- 6. Testing Simulated Payment Gateway ---
Payment settled successfully: TXN ID TXN_SIM_IHT1CVOLLX

--- 7. Testing Gate Entry Check-In ---
Vehicle checked in! Session ID: 1, Bay: EV-02

--- 8. Testing Gate Exit Check-Out & Fare Calculation ---
Vehicle checked out! Duration: 1.0 min, Charge: ₹40.0

--- 9. Testing OS Concurrency Lab Endpoints ---
Mutex demo status: Success (Collisions: 0)
Unsynchronized race demo: Collisions Detected
Banker's Algorithm: is_safe=True
Deadlock RAG status: Normal Operation (No Deadlock)

ALL 9 FULL-STACK INTEGRATION WORKFLOWS PASSED 100%!
```

---

## 5. Quickstart & Launch Instructions

### Option 1: One-Click Batch Launcher (Windows)
Double-click `start_platform.bat` or run:
```powershell
.\start_platform.bat
```

### Option 2: Cross-Platform Python Launcher
```bash
python run_platform.py
```

### Option 3: Manual Terminal Launch
1. **Backend** (Port 8000):
   ```bash
   python backend/run.py
   ```
2. **Frontend** (Port 5173):
   ```bash
   npm --prefix frontend run dev
   ```

For stable login tokens, set the `SECRET_KEY` environment variable before starting the backend. If it is unset, a random key is generated at startup and existing tokens become invalid after a restart.

### Demo Credentials
| Role | Email | Password |
|---|---|---|
| **Demo Customer** | `rahul.sharma@gmail.com` | `Customer@123` |
| **Demo Admin** | `admin@parkflow.in` | `Admin@123` |

*(Note: Both accounts can also be populated with one click on the login screen using the Quick Demo Fill buttons).*
