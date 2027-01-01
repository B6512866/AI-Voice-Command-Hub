
import json
import urllib.request
import torch
import librosa

from transformers import (
    AutoProcessor,
    AutoModelForSpeechSeq2Seq
)

# =========================
# CONFIGURATION
# =========================

ASR_MODEL = "typhoon-ai/typhoon-isan-asr-whisper"
LLM_MODEL = "hf.co/typhoon-ai/typhoon2.5-qwen3-4b-gguf:Q4_K_M"

AUDIO_FILE = "test.mp3"
OLLAMA_URL = "http://localhost:11434/api/chat"

# =========================
# LOAD ASR
# =========================

print("\n[1/3] Loading Typhoon ASR...")

processor = AutoProcessor.from_pretrained(ASR_MODEL)

asr_model = AutoModelForSpeechSeq2Seq.from_pretrained(
    ASR_MODEL,
    torch_dtype=torch.float16,
    low_cpu_mem_usage=True,
    use_safetensors=True
).to("cuda")

asr_model.eval()

print("ASR loaded successfully!")

# =========================
# SPEECH TO TEXT
# =========================

def speech_to_text(audio_file):

    print("\n[2/3] Transcribing audio...")

    audio, sr = librosa.load(
        audio_file,
        sr=16000,
        mono=True
    )

    inputs = processor(
        audio,
        sampling_rate=16000,
        return_tensors="pt"
    )

    input_features = inputs.input_features.to(
        device="cuda",
        dtype=torch.float16
    )

    with torch.inference_mode():
        predicted_ids = asr_model.generate(
            input_features,
            language="thai",
            task="transcribe",
            max_new_tokens=440
        )

    text = processor.batch_decode(
        predicted_ids,
        skip_special_tokens=True
    )[0]

    return text

# =========================
# LLM COMMAND PARSER
# =========================

def text_to_command(user_text):

    system_prompt = """
คุณคือ AI Smart Home Assistant
แปลงคำสั่งภาษาไทยเป็น JSON เท่านั้น

กฎ:
- ไฟ = light
- พัดลม = fan
- ห้องนอน = bedroom
- ห้องนั่งเล่น = living_room
- ห้องครัว = kitchen
- เปิด = turn_on
- ปิด = turn_off
- หากไม่ระบุห้อง ให้ใช้ bedroom
- หากไม่รองรับ ให้ตอบ {"error":"unsupported_command"}

ตัวอย่าง:
เปิดไฟ
{"device":"light","location":"bedroom","action":"turn_on"}
"""

    payload = {
        "model": LLM_MODEL,
        "messages": [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_text}
        ],
        "format": "json",
        "stream": False,
        "options": {"temperature": 0}
    }

    request = urllib.request.Request(
        OLLAMA_URL,
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json"}
    )

    with urllib.request.urlopen(request, timeout=120) as response:
        result = json.loads(response.read().decode("utf-8"))

    data = json.loads(result["message"]["content"])

    if "error" in data:
        return data

    if (
        data.get("device") not in {"light", "fan"}
        or data.get("location") not in {
            "bedroom", "living_room", "kitchen"
        }
        or data.get("action") not in {"turn_on", "turn_off"}
    ):
        raise ValueError("Unsupported AI command")

    return data

# =========================
# MAIN
# =========================

if __name__ == "__main__":

    print("\n===== AI VOICE COMMAND HUB =====")

    try:
        recognized_text = speech_to_text("mic_test.wav")

        print("\nRecognized Text:")
        print(recognized_text)

        command = text_to_command(recognized_text)

        print("\n[3/3] AI COMMAND:")
        print(json.dumps(
            command,
            ensure_ascii=False,
            indent=2
        ))

        print("\n===== TEST COMPLETED =====")

    except Exception as e:
        print("\nERROR:", e)
