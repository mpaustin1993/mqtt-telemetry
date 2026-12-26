import os
import json
import time
import random
import paho.mqtt.client as mqtt
from dotenv import load_dotenv
from datetime import datetime, timezone


# Create client
client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2, client_id="publisher")

# Log in with password from .env
load_dotenv()
client.username_pw_set("publisher", os.environ["PUBLISHER_PASSWORD"])

# Connect to local broker over TLS
client.tls_set(ca_certs="certs/ca.crt")
client.connect("localhost", 8883)

# Run network loop in background
client.loop_start()

try:
    while True:

        reading = {
            # UTC time of reading
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "value": random.uniform(21, 24),
            "unit": "C",
        }

        payload = json.dumps(reading)
        print(payload)

        # At least once delivery
        client.publish("telemetry/iss/cabin_temp", payload, qos=1)
        time.sleep(1)
except KeyboardInterrupt:
    print("Stopping publisher")
finally:
    # Clean up
    client.disconnect()
    client.loop_stop()



