
from faster_whisper import WhisperModel

print("Loading Faster-Whisper...")

try:
    model = WhisperModel(
        "base",
        device="cuda",
        compute_type="float16"
    )

    print("GPU Ready!")
    print("Model: Faster-Whisper Base")
    print("Device: NVIDIA GPU")

except Exception as e:
    print("GPU initialization failed:")
    print(e)
