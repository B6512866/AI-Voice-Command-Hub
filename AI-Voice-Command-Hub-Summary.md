# AI-Voice-Command-Hub

สรุปการพัฒนาโปรเจกต์ AI Voice Assistant / AI Smart Home ที่รับคำสั่งเสียงภาษาไทยผ่านปุ่ม Push-to-Talk (PTT) ประมวลผลด้วย AI บนเครื่องคอมพิวเตอร์ และส่งคำสั่งไปควบคุมอุปกรณ์ผ่าน MQTT ด้วย ESP32

> สถานะ: ระบบต้นแบบผ่านการทดสอบองค์ประกอบหลักแล้ว และผู้พัฒนายืนยันว่าการทดสอบการทำงานร่วมกันล่าสุดสำเร็จ  
> วันที่สรุป: 1 มกราคม 2027

---

## 1. ภาพรวมโปรเจกต์

**ชื่อ:** AI-Voice-Command-Hub

**เป้าหมาย:** สร้างระบบสั่งงาน Smart Home ด้วยเสียงภาษาไทย โดยผู้ใช้กดปุ่มค้างไว้ขณะพูด เมื่อปล่อยปุ่ม ระบบจะประมวลผลคำสั่งและส่งไปควบคุม LED ผ่าน ESP32

### ความสามารถของระบบ

- รับสัญญาณกดและปล่อยปุ่ม PTT จาก ESP32
- บันทึกเสียงจากไมโครโฟนที่เชื่อมต่อกับคอมพิวเตอร์
- แปลงเสียงภาษาไทยเป็นข้อความด้วย Typhoon Isan ASR
- วิเคราะห์ข้อความและแปลงเป็นคำสั่ง JSON ด้วย Typhoon 2.5 Qwen3 4B ผ่าน Ollama
- ตรวจสอบคำสั่งที่อนุญาตก่อนส่งไปยังอุปกรณ์
- ส่งคำสั่งผ่าน MQTT ไปยัง ESP32
- ESP32 ควบคุม LED ตามคำสั่งเปิด/ปิด

## 2. สถาปัตยกรรมระบบ

```text
ผู้ใช้กดปุ่ม PTT และพูด
          |
          v
ESP32 GPIO 27
          |
          | USB Serial: PTT_DOWN / PTT_UP
          v
Python: ptt_voice.py
          |
          v
Microphone Recording (16 kHz, Mono)
          |
          v
Typhoon Isan ASR
เสียง ---> ข้อความภาษาไทย
          |
          v
Typhoon 2.5 Qwen3 4B (ผ่าน Ollama)
ข้อความ ---> JSON Command
          |
          v
Python Command Validation
          |
          v
MQTT Broker (Mosquitto)
          |
          | smarthome/bedroom/light/set
          v
ESP32 MQTT Subscriber
          |
          v
GPIO 23 ---> LED
```

## 3. อุปกรณ์ฮาร์ดแวร์

| อุปกรณ์ | หน้าที่ |
|---|---|
| ESP32-WROOM-32 DevKit | อ่านปุ่ม PTT และรับคำสั่ง MQTT |
| Push Button | ใช้กดค้างขณะพูด |
| LED | แสดงผลการเปิด/ปิด |
| ตัวต้านทาน 220 Ω | จำกัดกระแส LED |
| USB Cable | เชื่อมต่อ ESP32 กับคอมพิวเตอร์ |
| Microphone | รับเสียงผู้ใช้ |
| คอมพิวเตอร์ Windows | ประมวลผล AI และรัน MQTT Broker |

### การต่อวงจร

**ปุ่ม PTT**
- ขาหนึ่งของปุ่มต่อ GPIO 27
- อีกขาต่อ GND
- ใช้ `INPUT_PULLUP` ในโปรแกรม ESP32

**LED**
- GPIO 23 ต่อผ่านตัวต้านทาน 220 Ω ไปยังขา Anode (ขายาว) ของ LED
- ขา Cathode (ขาสั้น) ต่อ GND

> ใช้ LED แรงดันต่ำสำหรับต้นแบบ ห้ามนำ GPIO ของ ESP32 ไปควบคุมไฟบ้าน 220V โดยตรง หากจะต่อรีเลย์หรือโหลดไฟบ้านต้องออกแบบวงจรแยกและมีมาตรการความปลอดภัยที่เหมาะสม

## 4. สภาพแวดล้อมและเครื่องมือ

### คอมพิวเตอร์

- GPU: NVIDIA GeForce RTX 5060 8 GB
- CPU: Intel Core i5-13400F
- RAM: 32 GB
- OS: Windows
- Python: 3.12.10

### ซอฟต์แวร์และไลบรารี

| เครื่องมือ | การใช้งาน |
|---|---|
| Python | ประมวลผลและเชื่อมต่อส่วนต่าง ๆ |
| PyTorch CUDA | รันโมเดล ASR บน GPU |
| Transformers | โหลดโมเดล Typhoon ASR |
| Typhoon Isan ASR Whisper | Speech-to-Text ภาษาไทย |
| Ollama | ให้บริการ LLM ในเครื่องผ่าน API |
| Typhoon 2.5 Qwen3 4B GGUF Q4_K_M | วิเคราะห์คำสั่งภาษาไทย |
| Edge TTS | สังเคราะห์เสียงพูดภาษาไทย |
| sounddevice | บันทึกเสียงจากไมโครโฟน |
| soundfile | บันทึกไฟล์เสียง WAV |
| PySerial | สื่อสารกับ ESP32 ผ่าน Serial |
| Paho MQTT | ส่งคำสั่ง MQTT จาก Python |
| Eclipse Mosquitto | MQTT Broker |
| PubSubClient | MQTT Client บน ESP32 |
| Arduino IDE | เขียนและอัปโหลดโปรแกรม ESP32 |

### โมเดล AI

**ASR**
- Repository: `typhoon-ai/typhoon-isan-asr-whisper`
- โหลดโมเดลสำเร็จและทำงานบน NVIDIA GPU
- ทดสอบแปลงเสียงเป็นข้อความภาษาไทยได้

**LLM**
- Model: `hf.co/typhoon-ai/typhoon2.5-qwen3-4b-gguf:Q4_K_M`
- เรียกใช้งานผ่าน Ollama API: `http://localhost:11434/api/chat`
- ทดสอบแปลงข้อความ เช่น “เปิดไฟ” เป็น JSON ได้

**TTS**
- ใช้ Edge TTS
- เสียงที่ทดสอบสำเร็จ: `th-TH-NiwatNeural`
- สร้างไฟล์ MP3 ภาษาไทยได้

## 5. โครงสร้างโปรเจกต์และไฟล์สำคัญ

โฟลเดอร์โปรเจกต์:

```text
C:\Users\66971\Desktop\PJ1\AI-Voice-Command-Hub
```

ไฟล์หลักที่ใช้งานระหว่างพัฒนา:

| ไฟล์ | หน้าที่ |
|---|---|
| `voice_command.py` | ฟังก์ชันแปลงเสียงเป็นข้อความและแปลงข้อความเป็นคำสั่ง |
| `ptt_voice.py` | โปรแกรมหลัก เชื่อมต่อ Serial, บันทึกเสียง, เรียก AI และส่ง MQTT |
| `test_typhoon_asr.py` | ทดสอบโมเดล ASR |
| `test_llm.py` | ทดสอบการวิเคราะห์คำสั่งด้วย LLM |
| `create_audio.py` | ทดสอบสร้างเสียงด้วย Edge TTS |
| `mqtt_test.py` | ทดสอบส่งข้อความ MQTT |
| `test_whisper.py` | ทดสอบ Faster-Whisper |
| `test_*.py` | ไฟล์ทดสอบองค์ประกอบต่าง ๆ |

Python Virtual Environment:

```text
.venv
```

แนะนำให้เรียก Python จาก Virtual Environment โดยตรง:

```powershell
.\.venv\Scripts\python.exe .\ptt_voice.py
```

## 6. การตั้งค่าการเชื่อมต่อ

ค่าที่ใช้ในการทดสอบระบบต้นแบบ:

| รายการ | ค่า |
|---|---|
| ESP32 Serial Port | `COM5` |
| Serial Baud Rate | `115200` |
| PTT GPIO | `27` |
| LED GPIO | `23` |
| Microphone Device ID | `1` |
| Sample Rate | `16000 Hz` |
| Audio Channels | `1` (Mono) |
| MQTT Broker IP | `192.168.1.38` |
| MQTT Port | `1883` |
| ESP32 IP ที่พบระหว่างทดสอบ | `192.168.1.46` |
| MQTT Topic | `smarthome/bedroom/light/set` |

**หมายเหตุ:** IP ข้างต้นเป็นค่าจากเครือข่ายที่ใช้ทดสอบ อาจเปลี่ยนแปลงได้ตามการตั้งค่า Router และ DHCP

### Mosquitto

ไฟล์ตั้งค่า:

```text
C:\Program Files\mosquitto\mosquitto.conf
```

ค่าที่ใช้ในเครือข่ายทดสอบส่วนตัว:

```ini
listener 1883 192.168.1.38
allow_anonymous true
```

การตั้งค่านี้เหมาะเฉพาะการทดสอบในเครือข่าย LAN ที่เชื่อถือได้เท่านั้น ไม่ควรเปิด Broker สู่เครือข่ายสาธารณะ ควรเพิ่มการยืนยันตัวตนและการเข้ารหัสก่อนใช้งานจริง

## 7. รูปแบบคำสั่ง AI

ตัวอย่างข้อความที่ผู้ใช้พูด:

```text
เปิดไฟห้องนอน
```

ตัวอย่างผลลัพธ์จาก LLM:

```json
{
  "device": "light",
  "location": "bedroom",
  "action": "turn_on"
}
```

ตัวอย่าง MQTT Payload:

```json
{
  "device": "light",
  "location": "bedroom",
  "action": "turn_on"
}
```

Topic:

```text
smarthome/bedroom/light/set
```

คำสั่งที่ระบบต้นแบบอนุญาตให้ส่งไปยัง ESP32:

- `device` ต้องเป็น `light`
- `location` ต้องเป็น `bedroom`
- `action` ต้องเป็น `turn_on` หรือ `turn_off`

หากคำสั่งไม่ผ่านเงื่อนไข จะไม่ส่งคำสั่งไปยังอุปกรณ์

## 8. ขั้นตอนการทำงานของโปรแกรม

1. Python เชื่อมต่อ MQTT Broker
2. Python เปิด Serial Port เพื่อสื่อสารกับ ESP32
3. ESP32 เชื่อมต่อ Wi-Fi และ MQTT Broker
4. ผู้ใช้กดปุ่ม PTT ค้างไว้
5. ESP32 ส่งข้อความ `PTT_DOWN` ผ่าน Serial
6. Python เริ่มบันทึกเสียงจากไมโครโฟน
7. ผู้ใช้พูดคำสั่งภาษาไทย
8. เมื่อปล่อยปุ่ม ESP32 ส่ง `PTT_UP`
9. Python บันทึกเสียงเป็นไฟล์ WAV
10. ASR แปลงเสียงเป็นข้อความ
11. LLM วิเคราะห์ข้อความและสร้าง JSON
12. Python ตรวจสอบความถูกต้องและสิทธิ์ของคำสั่ง
13. Python ส่ง JSON ผ่าน MQTT
14. ESP32 รับข้อความและสั่งเปิดหรือปิด LED

## 9. ผลการทดสอบ

| รายการทดสอบ | ผล |
|---|---|
| ตรวจสอบ PyTorch และ CUDA | ผ่าน |
| โหลด Typhoon Isan ASR บน GPU | ผ่าน |
| แปลงเสียงภาษาไทยเป็นข้อความ | ผ่าน |
| เรียก Typhoon 2.5 ผ่าน Ollama | ผ่าน |
| แปลงข้อความเป็น JSON Command | ผ่าน |
| สร้างเสียงภาษาไทยด้วย Edge TTS | ผ่าน |
| บันทึกเสียงจากไมโครโฟน | ผ่าน |
| อ่านสัญญาณปุ่ม PTT จาก ESP32 | ผ่าน |
| เชื่อมต่อ Mosquitto MQTT Broker | ผ่าน |
| Python Publish MQTT | ผ่าน |
| ESP32 Subscribe MQTT | ผ่าน |
| ESP32 ควบคุม LED ด้วย MQTT | ผ่าน |
| ทดสอบระบบ PTT + AI + MQTT ร่วมกัน | ผู้พัฒนายืนยันว่าทำงานได้แล้ว |

ตัวอย่างข้อความ Serial Monitor ที่พบ:

```text
[WiFi] Connected!
[WiFi] IP: 192.168.1.46
[PTT] Ready!
[MQTT] Connecting...Connected!
[MQTT] Subscribed!
PTT_DOWN
PTT_UP
```

ตัวอย่างผลการประมวลผลเสียง:

```text
[PTT] Recording started...
[PTT] Recording saved: ptt_recording.wav
[PTT] Processing audio...

Recognized Text:
เปิดไฟห้องนอน

AI COMMAND:
{'device': 'light', 'location': 'bedroom', 'action': 'turn_on'}
```

## 10. วิธีเปิดใช้งานระบบ

1. เปิดเครื่องคอมพิวเตอร์และเชื่อมต่อกับ Wi-Fi เครือข่ายเดียวกับ ESP32
2. ตรวจสอบว่า Mosquitto Service ทำงานอยู่
3. ต่อ ESP32 ผ่าน USB
4. อัปโหลดโปรแกรม ESP32 ที่มีทั้ง PTT และ MQTT
5. ปิด Arduino Serial Monitor เพื่อคืนการใช้งาน COM5 ให้ Python
6. เปิด PowerShell ในโฟลเดอร์โปรเจกต์
7. รันคำสั่ง:

```powershell
.\.venv\Scripts\python.exe .\ptt_voice.py
```

8. รอข้อความยืนยันการเชื่อมต่อ MQTT และ ESP32
9. กดปุ่ม PTT ค้างไว้และพูดคำสั่ง
10. ปล่อยปุ่มเพื่อเริ่มประมวลผล
11. ตรวจสอบผลลัพธ์และการทำงานของ LED

**ข้อควรระวัง:** Arduino Serial Monitor และ Python ไม่สามารถใช้ COM5 พร้อมกันได้ หากพบ `PermissionError` ให้ปิด Serial Monitor หรือโปรแกรมอื่นที่กำลังจับ COM5 อยู่ก่อน

## 11. ปัญหาที่พบและแนวทางแก้ไข

### 11.1 เปิด Virtual Environment ไม่ได้

ตรวจสอบว่า PowerShell อยู่ในโฟลเดอร์โปรเจกต์ก่อน หรือใช้ Python ใน Virtual Environment โดยตรง:

```powershell
.\.venv\Scripts\python.exe .\ptt_voice.py
```

### 11.2 PyTorch หรือ CUDA

ตรวจสอบ GPU:

```powershell
.\.venv\Scripts\python.exe -c "import torch; print(torch.cuda.is_available()); print(torch.cuda.get_device_name(0) if torch.cuda.is_available() else 'CPU')"
```

### 11.3 COM5 ถูกใช้งานอยู่

ปิด Arduino Serial Monitor และโปรแกรมที่เปิด COM5 เช่น Python Script ตัวอื่น ก่อนเริ่มโปรแกรมหลัก

### 11.4 MQTT เชื่อมต่อไม่ได้

ตรวจสอบว่า Mosquitto ทำงานอยู่ และทดสอบพอร์ต:

```powershell
Test-NetConnection 192.168.1.38 -Port 1883
```

ค่า `TcpTestSucceeded : True` หมายถึงเชื่อมต่อ TCP ไปยัง Broker ได้

### 11.5 ESP32 ไม่ส่งสัญญาณ PTT

ตรวจสอบ:
- ปุ่มต่อระหว่าง GPIO 27 และ GND
- ตั้งค่า `pinMode(PTT_PIN, INPUT_PULLUP);`
- เปิด Serial Monitor ที่ 115200 baud เพื่อตรวจสอบ `PTT_DOWN` และ `PTT_UP`
- ปิด Serial Monitor ก่อนกลับไปรัน Python

## 12. ข้อจำกัดของต้นแบบปัจจุบัน

- รองรับการควบคุมเฉพาะไฟในห้องนอน
- รองรับเฉพาะคำสั่งเปิดและปิด
- ยังไม่ได้รองรับหลายห้องหรือหลายอุปกรณ์อย่างสมบูรณ์
- เสียงตอบกลับจาก Edge TTS ยังต้องนำมาเชื่อมต่อกับระบบหลัก
- ยังไม่มี MQTT Acknowledgement เพื่อยืนยันว่า ESP32 ทำงานเสร็จจริง
- การตั้งค่า MQTT ปัจจุบันยังไม่มี Username/Password
- การบันทึกเสียงทำงานบนคอมพิวเตอร์ ไม่ได้ประมวลผลเสียงบน ESP32

## 13. งานที่ควรพัฒนาต่อ

### ระยะที่ 1: เสียงตอบกลับ (TTS)
- เชื่อม Edge TTS เข้ากับโปรแกรมหลัก
- ให้ระบบตอบกลับ เช่น “กำลังเปิดไฟห้องนอนครับ”
- ทดลองเล่นเสียงผ่านลำโพงหรือ Bluetooth Headset

### ระยะที่ 2: เพิ่มอุปกรณ์
- เพิ่มพัดลม
- เพิ่มไฟหลายห้อง
- แยก MQTT Topic ตามอุปกรณ์และตำแหน่ง

### ระยะที่ 3: เพิ่มความปลอดภัยและความน่าเชื่อถือ
- เพิ่มการยืนยันตัวตน MQTT
- เพิ่มการตรวจสอบ JSON Schema
- เพิ่มระบบ Timeout และ Error Handling
- เพิ่ม MQTT Acknowledgement จาก ESP32 กลับไปยัง Python
- จำกัดคำสั่งที่ AI สามารถสั่งงานได้ด้วย Allowlist

### ระยะที่ 4: ปรับปรุงประสบการณ์ใช้งาน
- แสดงสถานะระบบผ่าน Web Dashboard
- บันทึกประวัติคำสั่ง
- แสดงผล ASR และ JSON Command
- เพิ่มการรองรับคำสั่งภาษาไทยหลายรูปแบบ
- เพิ่มระบบยืนยันก่อนสั่งงานที่มีความเสี่ยง

---

## 14. สรุป

โปรเจกต์ AI-Voice-Command-Hub เป็นระบบต้นแบบ Smart Home ที่ผสานการทำงานระหว่าง Embedded System, Python, Speech Recognition, Large Language Model และ MQTT เข้าด้วยกัน ผู้ใช้สามารถกดปุ่ม PTT เพื่อพูดคำสั่งภาษาไทย จากนั้นระบบจะถอดเสียง วิเคราะห์เจตนาของคำสั่ง ตรวจสอบความถูกต้อง และส่งคำสั่งไปยัง ESP32 เพื่อควบคุม LED

การพัฒนาครอบคลุมทั้งการเขียนโปรแกรมไมโครคอนโทรลเลอร์ การสื่อสารผ่าน Serial และ MQTT การติดตั้งและใช้งานโมเดล AI บน GPU รวมถึงการทดสอบการทำงานร่วมกันของระบบหลายส่วน ซึ่งเป็นพื้นฐานสำหรับต่อยอดไปสู่ระบบ AI Smart Home ที่รองรับอุปกรณ์และคำสั่งได้หลากหลายยิ่งขึ้น
