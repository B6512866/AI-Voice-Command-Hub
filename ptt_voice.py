
import serial
import sounddevice as sd
import soundfile as sf
import numpy as np
import time
import json
import paho.mqtt.client as mqtt

# ==============================
# CONFIGURATION
# ==============================

SERIAL_PORT = "COM5"
BAUD_RATE = 115200

MIC_DEVICE = 1
SAMPLE_RATE = 16000
CHANNELS = 1

OUTPUT_FILE = "ptt_recording.wav"

MQTT_BROKER = "192.168.1.38"
MQTT_PORT = 1883
MQTT_TOPIC = "smarthome/bedroom/light/set"

# ==============================
# MQTT CONNECTION
# ==============================

print("[MQTT] Connecting...")

mqtt_client = mqtt.Client(
    callback_api_version=mqtt.CallbackAPIVersion.VERSION2,
    client_id="AI_Voice_Command_Hub"
)

mqtt_client.connect(MQTT_BROKER, MQTT_PORT, 60)
mqtt_client.loop_start()

for _ in range(50):
    if mqtt_client.is_connected():
        break
    time.sleep(0.1)

if not mqtt_client.is_connected():
    raise ConnectionError("Cannot connect to MQTT Broker")

print("[MQTT] Connected!")

# ==============================
# ESP32 CONNECTION
# ==============================

print("[ESP32] Connecting...")

esp32 = serial.Serial(
    SERIAL_PORT,
    BAUD_RATE,
    timeout=0.1
)

time.sleep(2)
esp32.reset_input_buffer()

print("[ESP32] Connected!")
print("Hold the physical button and speak.")
print("Release the button to process audio.")
print("Press Ctrl+C to exit.\n")

recording = False
audio_chunks = []

# ==============================
# PTT FUNCTIONS
# ==============================

def start_recording():
    global recording, audio_chunks

    audio_chunks = []
    recording = True

    print("\n[PTT] Recording started...")


def send_mqtt_command(command):

    # ตรวจสอบคำสั่งที่อนุญาต
    if not isinstance(command, dict):
        print("[MQTT] Invalid command format")
        return

    if (
        command.get("device") != "light"
        or command.get("location") != "bedroom"
        or command.get("action") not in {"turn_on", "turn_off"}
    ):
        print("[MQTT] Unsupported command:", command)
        return

    payload = json.dumps(command, ensure_ascii=False)

    result = mqtt_client.publish(
        MQTT_TOPIC,
        payload,
        qos=1
    )

    if result.rc == mqtt.MQTT_ERR_SUCCESS:
        result.wait_for_publish(timeout=5)

        if result.is_published():
            print("\n[MQTT] Command sent successfully!")
            print("Topic:", MQTT_TOPIC)
            print("Payload:", payload)
        else:
            print("[MQTT] Publish timeout")
    else:
        print("[MQTT] Publish failed:", result.rc)


def stop_recording():
    global recording, audio_chunks

    recording = False

    if not audio_chunks:
        print("[PTT] No audio recorded.")
        return

    audio = np.concatenate(audio_chunks, axis=0)

    sf.write(
        OUTPUT_FILE,
        audio,
        SAMPLE_RATE
    )

    print("[PTT] Recording saved:", OUTPUT_FILE)
    print("[PTT] Processing audio...")

    import voice_command

    # ASR
    text = voice_command.speech_to_text(OUTPUT_FILE)

    print("\nRecognized Text:")
    print(text)

    if not text:
        print("[AI] No speech recognized")
        return

    # LLM
    command = voice_command.text_to_command(text)

    print("\nAI COMMAND:")
    print(command)

    # MQTT
    send_mqtt_command(command)


# ==============================
# MAIN LOOP
# ==============================

try:
    with sd.InputStream(
        device=MIC_DEVICE,
        samplerate=SAMPLE_RATE,
        channels=CHANNELS,
        dtype="float32",
        blocksize=1024
    ) as mic:

        while True:

            message = esp32.readline().decode(
                "utf-8", errors="ignore"
            ).strip()

            if message == "PTT_DOWN" and not recording:
                start_recording()

            elif message == "PTT_UP" and recording:
                stop_recording()

            if recording:
                audio, overflowed = mic.read(1024)
                audio_chunks.append(audio.copy())

except KeyboardInterrupt:
    print("\nExiting PTT system...")

finally:
    esp32.close()
    mqtt_client.loop_stop()
    mqtt_client.disconnect()

    print("ESP32 disconnected.")
    print("MQTT disconnected.")
