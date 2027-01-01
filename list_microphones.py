import sounddevice as sd

print("===== AVAILABLE AUDIO DEVICES =====")

devices = sd.query_devices()

for i, device in enumerate(devices):
    if device["max_input_channels"] > 0:
        print(
            f"ID: {i} | "
            f"Name: {device['name']} | "
            f"Channels: {device['max_input_channels']}"
        )
