
import json
import paho.mqtt.client as mqtt

BROKER = "192.168.1.38"
PORT = 1883
TOPIC = "smarthome/bedroom/light/set"

client = mqtt.Client(
    callback_api_version=mqtt.CallbackAPIVersion.VERSION2
)

client.connect(BROKER, PORT, 60)
client.loop_start()

command = {
    "device": "light",
    "location": "bedroom",
    "action": "turn_on"
}

info = client.publish(
    TOPIC,
    json.dumps(command),
    qos=1
)

info.wait_for_publish()
print("[MQTT] Sent:", command)

client.disconnect()
client.loop_stop()
