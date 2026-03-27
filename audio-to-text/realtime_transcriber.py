"""
Real-Time Audio to Text Transcriber — Windows Fixed Version

Install dependencies:
    pip install faster-whisper pyaudio numpy

Run mic_test.py first to get your correct values for:
  - SILENCE_THRESHOLD
  - INPUT_DEVICE_INDEX
"""

import pyaudio
import numpy as np
import threading
import queue
import time
import os
from faster_whisper import WhisperModel

# ─────────────────────────────────────────
# CONFIGURATION — update these after running mic_test.py
# ─────────────────────────────────────────
MODEL_SIZE = "base"
LANGUAGE = "en"
DEVICE = "cpu"
COMPUTE_TYPE = "int8"

SAMPLE_RATE = 16000
CHUNK_DURATION = 5             # seconds per chunk (5 is a good balance)
CHANNELS = 1
FORMAT = pyaudio.paInt16

SILENCE_THRESHOLD = 10         # Lower this if nothing prints. Start with 50.
INPUT_DEVICE_INDEX = 1      # Set to a number (e.g. 1) if default mic doesn't work

# Suppress HuggingFace symlink warning on Windows
os.environ["HF_HUB_DISABLE_SYMLINKS_WARNING"] = "1"


# ─────────────────────────────────────────
# TRANSCRIBER
# ─────────────────────────────────────────
class RealTimeTranscriber:
    def __init__(self):
        print(f"[INFO] Loading Whisper '{MODEL_SIZE}' model...")
        self.model = WhisperModel(MODEL_SIZE, device=DEVICE, compute_type=COMPUTE_TYPE)
        print("[INFO] Model ready!\n")

        self.audio_queue = queue.Queue()
        self.is_running = False
        self.audio = pyaudio.PyAudio()
        self.transcript_history = []

        self.chunk_size = SAMPLE_RATE * CHUNK_DURATION

    def is_silent(self, audio_np: np.ndarray) -> bool:
        level = np.abs(audio_np).mean()
        return level < SILENCE_THRESHOLD

    def record_audio(self):
        """Captures mic audio and pushes float32 chunks to queue."""
        stream = self.audio.open(
            format=FORMAT,
            channels=CHANNELS,
            rate=SAMPLE_RATE,
            input=True,
            input_device_index=INPUT_DEVICE_INDEX,
            frames_per_buffer=1024
        )

        frames = []
        samples_collected = 0

        print(f"[MIC]  Listening in {CHUNK_DURATION}s chunks. Speak now!\n")
        print("       (If nothing appears, run mic_test.py to adjust settings)\n")

        while self.is_running:
            try:
                data = stream.read(1024, exception_on_overflow=False)
                frames.append(data)
                samples_collected += 1024

                if samples_collected >= self.chunk_size:
                    raw = b"".join(frames)
                    # Convert int16 bytes -> float32 normalized [-1.0, 1.0]
                    audio_np = np.frombuffer(raw, dtype=np.int16).astype(np.float32) / 32768.0
                    self.audio_queue.put(audio_np)
                    frames = []
                    samples_collected = 0

            except Exception as e:
                print(f"[WARN] Audio read error: {e}")
                continue

        stream.stop_stream()
        stream.close()

    def transcribe_audio(self):
        """Pulls audio chunks from queue and transcribes them."""
        while self.is_running or not self.audio_queue.empty():
            try:
                audio_chunk = self.audio_queue.get(timeout=1)
            except queue.Empty:
                continue

            # Check silence on int16 scale
            int16_chunk = (audio_chunk * 32768).astype(np.int16)
            if self.is_silent(int16_chunk):
                print("[....] (silence detected, skipping chunk)")
                continue

            print("[....] Transcribing...", end="\r")

            try:
                segments, _ = self.model.transcribe(
                    audio_chunk,
                    language=LANGUAGE,
                    beam_size=5,
                    vad_filter=True,
                    vad_parameters=dict(min_silence_duration_ms=200)
                )
                text = " ".join(seg.text.strip() for seg in segments)
            except Exception as e:
                print(f"[ERROR] Transcription failed: {e}")
                continue

            if text:
                timestamp = time.strftime("%H:%M:%S")
                line = f"[{timestamp}] {text}"
                print(f"{line}          ")
                self.transcript_history.append(line)
            else:
                print("[....] (no speech detected)     ")

    def save_transcript(self, filename="transcript.txt"):
        if self.transcript_history:
            with open(filename, "w", encoding="utf-8") as f:
                f.write("\n".join(self.transcript_history))
            print(f"[INFO] Transcript saved -> '{filename}'")
        else:
            print("[INFO] No transcript to save.")

    def start(self):
        self.is_running = True

        record_thread = threading.Thread(target=self.record_audio, daemon=True)
        transcribe_thread = threading.Thread(target=self.transcribe_audio, daemon=True)

        record_thread.start()
        transcribe_thread.start()

        try:
            while True:
                time.sleep(0.1)
        except KeyboardInterrupt:
            print("\n\n[INFO] Stopping...")
            self.is_running = False
            time.sleep(2)
            self.save_transcript()
            self.audio.terminate()
            print("[INFO] Done.")


if __name__ == "__main__":
    transcriber = RealTimeTranscriber()
    transcriber.start()