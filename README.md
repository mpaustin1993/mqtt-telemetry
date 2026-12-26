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

# With TLS, works (before Phase 3 added logins)
"/c/Program Files/Mosquitto/mosquitto_pub.exe" -h localhost -p 8883 -t test -m hello --cafile certs/ca.crt
```

Without TLS, the broker closes the connection. With `ca.crt`, the message goes through.

## Phase 3: Logins and topic permissions

- Broker refuses anyone without a username and password
- Publisher and subscriber each have their own login
- Scripts read their passwords from `.env`
- Broker only stores hashes of the passwords
- `acl.conf` only lets the publisher send readings and the subscriber read them

I learned that TLS can succeed while the MQTT login fails, because they are two separate checks:

- TLS checks the broker
- Login checks the script

Before I added logins to the scripts, TLS still worked but the subscriber printed `Connected: Not authorized`.

I also tested sending a fake reading while logged in as the subscriber:

```bash
(
source .env
"/c/Program Files/Mosquitto/mosquitto_pub.exe" -h localhost -p 8883 --cafile certs/ca.crt \
  -u subscriber -P "$SUBSCRIBER_PASSWORD" -V 5 -q 1 -t telemetry/iss/cabin_temp \
  -m '{"timestamp": "2026-12-26T12:00:00+00:00", "value": 99, "unit": "C"}'
)
```

Without topic permissions, the fake reading went through. With them, the login still works but the broker refuses the message.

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

Create a file called `.env` with two passwords:

```
PUBLISHER_PASSWORD='choose-a-password'
SUBSCRIBER_PASSWORD='choose-another-password'
```

Create the logins in Git Bash:

```bash
(
source .env
"/c/Program Files/Mosquitto/mosquitto_passwd.exe" -b -c passwords.txt publisher "$PUBLISHER_PASSWORD"
"/c/Program Files/Mosquitto/mosquitto_passwd.exe" -b passwords.txt subscriber "$SUBSCRIBER_PASSWORD"
)
```

`certs/`, `.env` and `passwords.txt` are ignored by Git because they have private keys and passwords.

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
