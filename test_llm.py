
import json
import urllib.request

MODEL = "hf.co/typhoon-ai/typhoon2.5-qwen3-4b-gguf:Q4_K_M"
OLLAMA_URL = "http://localhost:11434/api/chat"

SYSTEM_PROMPT = """
คุณคือ AI Smart Home Assistant
แปลงคำสั่งภาษาไทยเป็น JSON เท่านั้น

กำหนดค่า:
- ไฟ = light
- พัดลม = fan
- ห้องนอน = bedroom
- ห้องนั่งเล่น = living_room
- ห้องครัว = kitchen
- เปิด = turn_on
- ปิด = turn_off

หากผู้ใช้ไม่ระบุห้อง ให้ใช้ bedroom
หากไม่รองรับคำสั่ง ให้ตอบ {"error": "unsupported_command"}

ตัวอย่าง:
เปิดไฟ
{"device":"light","location":"bedroom","action":"turn_on"}

ปิดไฟห้องนั่งเล่น
{"device":"light","location":"living_room","action":"turn_off"}
"""

def ask_ai(user_text):
    payload = {
        "model": MODEL,
        "messages": [
            {"role": "system", "content": SYSTEM_PROMPT},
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

    content = result["message"]["content"]
    print("\nAI RAW OUTPUT:", content)

    data = json.loads(content)

    if "error" in data:
        return data

    if (
        data.get("device") not in {"light", "fan"}
        or data.get("location") not in {"bedroom", "living_room", "kitchen"}
        or data.get("action") not in {"turn_on", "turn_off"}
    ):
        raise ValueError("Unsupported AI command")

    return data


if __name__ == "__main__":
    print("===== AI SMART HOME TEST =====")

    while True:
        user_text = input("\nคำสั่ง (exit เพื่อออก): ")

        if user_text.lower() == "exit":
            break

        try:
            result = ask_ai(user_text)
            print("\nVALIDATED JSON:")
            print(json.dumps(result, ensure_ascii=False, indent=2))
        except Exception as e:
            print("ERROR:", e)
