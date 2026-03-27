"""
Step 1: Run this FIRST to diagnose your mic setup on Windows.
It will show you:
  - All available audio input devices
  - Your mic's actual audio levels while you speak
  - The right SILENCE_THRESHOLD to use
"""

import pyaudio
import numpy as np
import time

SAMPLE_RATE = 16000
FORMAT = pyaudio.paInt16
CHANNELS = 1

audio = pyaudio.PyAudio()

# ── List all input devices ──────────────────────────────────────
print("=" * 55)
print("  AVAILABLE AUDIO INPUT DEVICES")
print("=" * 55)
input_devices = []
for i in range(audio.get_device_count()):
    info = audio.get_device_info_by_index(i)
    if info["maxInputChannels"] > 0:
        input_devices.append(i)
        print(f"  [{i}] {info['name']}")
print("=" * 55)

device_index = None
choice = input("\nEnter device index to test (or press Enter for default): ").strip()
if choice.isdigit():
    device_index = int(choice)
    print(f"\n[INFO] Using device [{device_index}]")
else:
    print("\n[INFO] Using system default mic")

# ── Live level meter ────────────────────────────────────────────
print("\nSpeak into your mic for 10 seconds...")
print("Watch the LEVEL values — use the speaking level as your threshold.\n")

stream = audio.open(
    format=FORMAT,
    channels=CHANNELS,
    rate=SAMPLE_RATE,
    input=True,
    input_device_index=device_index,
    frames_per_buffer=1024
)

levels = []
start = time.time()
while time.time() - start < 10:
    data = stream.read(1024, exception_on_overflow=False)
    chunk = np.frombuffer(data, dtype=np.int16)
    level = int(np.abs(chunk).mean())
    levels.append(level)
    bar = "█" * min(int(level / 50), 40)
    print(f"  LEVEL: {level:>5}  |{bar}", end="\r")
    time.sleep(0.05)

stream.stop_stream()
stream.close()
audio.terminate()

print("\n\n" + "=" * 55)
print(f"  Silence (background) level : ~{min(levels)}")
print(f"  Speaking level             : ~{max(levels)}")
recommended = int(min(levels) * 1.5 + 10)
print(f"\n  ✅ Recommended SILENCE_THRESHOLD : {recommended}")
if device_index is not None:
    print(f"  ✅ Recommended INPUT_DEVICE_INDEX: {device_index}")
print("=" * 55)
print("\nCopy these values into realtime_transcriber.py !")