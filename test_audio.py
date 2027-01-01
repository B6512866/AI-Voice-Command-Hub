
from faster_whisper import WhisperModel

print("Loading Thai Speech Recognition...")

model = WhisperModel(
    "base",
    device="cuda",
    compute_type="float16"
)

audio_file = "test.mp3"

print("Transcribing audio...")

segments, info = model.transcribe(
    audio_file,
    language="th",
    beam_size=5
)

print("\nDetected language:", info.language)

for segment in segments:
    print(segment.text)

print("\nTranscription Complete!")
