
import torch
import librosa
from transformers import AutoProcessor, AutoModelForSpeechSeq2Seq

MODEL_ID = "typhoon-ai/typhoon-isan-asr-whisper"
AUDIO_FILE = "test.mp3"

print("Loading Typhoon Isan ASR...")
print("GPU:", torch.cuda.get_device_name(0))

# Load processor
processor = AutoProcessor.from_pretrained(MODEL_ID)

# Load model
model = AutoModelForSpeechSeq2Seq.from_pretrained(
    MODEL_ID,
    torch_dtype=torch.float16,
    low_cpu_mem_usage=True,
    use_safetensors=True
)

model = model.to("cuda")
model.eval()

print("Typhoon ASR loaded successfully!")

# Load audio and convert to 16 kHz
print("\nLoading audio...")
audio, sample_rate = librosa.load(
    AUDIO_FILE,
    sr=16000,
    mono=True
)

# Prepare input
inputs = processor(
    audio,
    sampling_rate=16000,
    return_tensors="pt"
)

input_features = inputs.input_features.to(
    device="cuda",
    dtype=torch.float16
)

# Transcribe
print("Transcribing audio...")

with torch.inference_mode():
    predicted_ids = model.generate(
        input_features,
        language="thai",
        task="transcribe",
        max_new_tokens=440
    )

text = processor.batch_decode(
    predicted_ids,
    skip_special_tokens=True
)[0]

print("\n========== RESULT ==========")
print("Transcription:", text)
print("============================")
print("GPU Memory:", round(
    torch.cuda.memory_allocated() / 1024**3, 2
), "GB")
