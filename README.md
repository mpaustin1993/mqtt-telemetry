# mqtt-telemetry

Simulated ISS cabin temperature sent over MQTT with Python and Mosquitto.

## Phase 1: Publish and subscribe

- `publisher.py` sends a random temperature reading every second
- `subscriber.py` receives each reading and prints it

Example output:

```
2026-12-24 18:30:05 UTC : 22.47 °C
```

## Phase 2: TLS

- Created a certificate authority (CA) and used it to sign the broker's certificate
- Broker only accepts TLS connections, on port 8883
- Both scripts use `ca.crt` to check that the broker is the real one

I tested connecting with and without TLS for my own learning, to better understand what's happening:

```bash
# No TLS, fails
"/c/Program Files/Mosquitto/mosquitto_pub.exe" -h localhost -p 8883 -t test -m hello

# With TLS, works
"/c/Program Files/Mosquitto/mosquitto_pub.exe" -h localhost -p 8883 -t test -m hello --cafile certs/ca.crt
```

Without TLS, the broker closes the connection. With `ca.crt`, the message goes through.

## Setup

Requires Python 3, Mosquitto and Git Bash (includes OpenSSL).

Install packages in PowerShell:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

Create certificates in Git Bash:

```bash
mkdir -p certs

# Stop Git Bash from changing /CN= into a file path
export MSYS_NO_PATHCONV=1

# Create CA
openssl req -x509 -newkey rsa:2048 -noenc -days 365 \
  -keyout certs/ca.key -out certs/ca.crt -subj "/CN=mqtt-telemetry CA"

# Create broker key and signing request
openssl req -newkey rsa:2048 -noenc \
  -keyout certs/server.key -out certs/server.csr -subj "/CN=localhost" \
  -addext "subjectAltName=DNS:localhost"

# Sign broker certificate with CA
openssl x509 -req -in certs/server.csr -days 365 \
  -CA certs/ca.crt -CAkey certs/ca.key -CAcreateserial \
  -copy_extensions copy -out certs/server.crt
```

`certs/` is ignored by Git because it has private keys.

## Run

Start the broker in Git Bash:

```bash
"/c/Program Files/Mosquitto/mosquitto.exe" -c mosquitto.conf -v
```

Activate the virtual environment in two more terminals, then run one script in each:

```powershell
python subscriber.py
```

```powershell
python publisher.py
```
