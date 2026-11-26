import subprocess
import sys
import time
import os

def main():
    print("=" * 60)
    print("  ParkFlow: Smart Parking Management Platform & OS Engine")
    print("=" * 60)
    print("\nStarting services...")

    # Start FastAPI backend
    backend_proc = subprocess.Popen(
        [sys.executable, "backend/run.py"],
        cwd=os.path.abspath(".")
    )
    print("[1/2] FastAPI Backend started on http://localhost:8000 (PID: {})".format(backend_proc.pid))
    print("      API Docs: http://localhost:8000/docs")

    time.sleep(1.5)

    # Start Vite frontend
    frontend_proc = subprocess.Popen(
        ["npm", "--prefix", "frontend", "run", "dev"],
        cwd=os.path.abspath("."),
        shell=True
    )
    print("[2/2] Vite React Frontend starting on http://localhost:5173 (PID: {})".format(frontend_proc.pid))

    print("\nPlatform ready!")
    print("-> Web App:       http://localhost:5173")
    print("-> API Docs:      http://localhost:8000/docs")
    print("-> WebSocket:     ws://localhost:8000/ws/live")
    print("\nDemo Credentials:")
    print("  - Customer: rahul.sharma@gmail.com / Customer@123")
    print("  - Admin:    admin@parkflow.in / Admin@123")
    print("\nPress Ctrl+C to terminate both servers.")

    try:
        backend_proc.wait()
        frontend_proc.wait()
    except KeyboardInterrupt:
        print("\nStopping services...")
        backend_proc.terminate()
        frontend_proc.terminate()
        print("ParkFlow stopped gracefully.")

if __name__ == "__main__":
    main()
