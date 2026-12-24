# mqtt-telemetry

Simulated ISS cabin temperature sent over MQTT with Python and Mosquitto.

## Phase 1: Publish and subscribe

- `publisher.py` sends a random temperature reading every second
- `subscriber.py` receives each reading and prints it

Example output:

```
2026-12-24 18:30:05 UTC : 22.47 °C
```

## Setup

Requires Python 3 and a Mosquitto broker running on `localhost:1883`.

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

## Run

Activate the virtual environment in two terminals, then run one script in each:

```powershell
python subscriber.py
```

```powershell
python publisher.py
```
