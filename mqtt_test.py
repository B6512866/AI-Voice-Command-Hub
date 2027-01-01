
import json
import paho.mqtt.client as mqtt

BROKER = "localhost"
PORT = 1883
TOPIC = "smarthome/bedroom/light/set"

command = {
    "device": "light",
    "location": "bedroom",
    "action": "turn_on"
}

client = mqtt.Client(
    callback_api_version=mqtt.CallbackAPIVersion.VERSION2,
    client_id="AI_Voice_Command_Hub"
)

def on_connect(client, userdata, flags, reason_code, properties):
    if reason_code == 0:
        print("[MQTT] Connected to Broker!")

        payload = json.dumps(command, ensure_ascii=False)

        result = client.publish(
            TOPIC,
            payload,
            qos=1
        )

        print("[MQTT] Message Published!")
        print("Topic:", TOPIC)
        print("Payload:", payload)

    else:
        print("[MQTT] Connection failed:", reason_code)


client.on_connect = on_connect

try:
    print("[MQTT] Connecting...")
    client.connect(BROKER, PORT, 60)
    client.loop_forever()

except KeyboardInterrupt:
    print("\n[MQTT] Stopping...")

finally:
    client.disconnect()
