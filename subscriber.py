import os
import json
import paho.mqtt.client as mqtt
from dotenv import load_dotenv
from datetime import datetime


# Create client
client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2, client_id="subscriber")

# Log in with password from .env
load_dotenv()
client.username_pw_set("subscriber", os.environ["SUBSCRIBER_PASSWORD"])

# Subscribe on every connect
def on_connect(client, userdata, flags, reason_code, properties):
    client.subscribe("telemetry/iss/cabin_temp", qos=1)
    print(f"Connected: {reason_code}")

# Print each reading
def on_message(client, userdata, msg):
    decoded_msg = json.loads(msg.payload)
    # UTC time, readable format
    timestamp = datetime.fromisoformat(decoded_msg['timestamp'])
    readable_time = timestamp.strftime("%Y-%m-%d %H:%M:%S %Z")
    print(f"{readable_time} : {decoded_msg['value']:.2f} °{decoded_msg['unit']}")

# Attach callbacks
client.on_connect = on_connect

client.on_message = on_message

# Connect to local broker over TLS
client.tls_set(ca_certs="certs/ca.crt")
client.connect("localhost", 8883)

try:
    # Run network loop in foreground
    client.loop_forever()
except KeyboardInterrupt:
    print("Stopping subscriber")
finally:
    # Clean up
    client.disconnect()