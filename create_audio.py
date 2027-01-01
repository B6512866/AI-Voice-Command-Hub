import asyncio
import edge_tts
import os

async def main():
    output = "test.mp3"

    voices = [
        "th-TH-PremwadeeNeural",
        "th-TH-NiwatNeural"
    ]

    for voice in voices:
        try:
            print(f"\nTesting voice: {voice}")

            if os.path.exists(output):
                os.remove(output)

            communicate = edge_tts.Communicate(
                text="สวัสดีครับ เปิดไฟให้หน่อย",
                voice=voice
            )

            await communicate.save(output)

            size = os.path.getsize(output)

            if size > 0:
                print("SUCCESS!")
                print(f"Voice: {voice}")
                print(f"File size: {size:,} bytes")
                return

            print("Audio file is empty.")

        except Exception as e:
            print("ERROR:", repr(e))

    print("\nAll voices failed.")

asyncio.run(main())