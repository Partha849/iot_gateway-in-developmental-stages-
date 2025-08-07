import subprocess
import time
import os
from pathlib import Path

# List of adapter script filenames to run
ADAPTER_SCRIPTS = [
    "mqtt_to_postgres.py",
    "classicBluetooth_to_postgres.py",
    "segregate_by_sensor_id.py",
    # Add more adapters here later
]

# Store processes here
processes = {}

def start_process(script):
    print(f"Starting: {script}")
    return subprocess.Popen(["python", script], stdout=subprocess.PIPE, stderr=subprocess.PIPE)

def restart_if_needed(script):
    proc = processes.get(script)
    if proc and proc.poll() is not None:  # Process exited
        print(f"Restarting: {script}")
        processes[script] = start_process(script)

def main():
    # Validate and start all scripts
    for script in ADAPTER_SCRIPTS:
        if not Path(script).exists():
            print(f"Script not found: {script}")
            continue
        processes[script] = start_process(script)

    # Monitor
    try:
        while True:
            for script in ADAPTER_SCRIPTS:
                restart_if_needed(script)
            time.sleep(5)  # Check every 5 seconds
    except KeyboardInterrupt:
        print("Shutting down...")
        for proc in processes.values():
            proc.terminate()
        for proc in processes.values():
            proc.wait()

if __name__ == "__main__":
    main()
