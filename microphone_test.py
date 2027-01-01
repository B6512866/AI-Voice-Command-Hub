import sounddevice as sd
import soundfile as sf

DEVICE_ID = 1
SAMPLE_RATE = 16000
DURATION = 5

print("===== MICROPHONE TEST =====")
print("Microphone: Leviosa Max")
print("Recording for 5 seconds...")
print("Please speak now!")

audio = sd.rec(
    int(DURATION * SAMPLE_RATE),
    samplerate=SAMPLE_RATE,
    channels=1,
    dtype="float32",
    device=DEVICE_ID
)

sd.wait()

sf.write("mic_test.wav", audio, SAMPLE_RATE)

print("Recording completed!")
print("Saved: mic_test.wav")