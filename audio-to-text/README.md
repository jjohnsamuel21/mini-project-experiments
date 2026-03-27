# 🎙️ Real-Time Audio to Text Transcriber

> Powered by **faster-whisper** · Runs 100% locally · Free & Offline

---

## Overview

This tool transcribes your microphone input into text in real-time using OpenAI's Whisper model (via `faster-whisper`). It runs entirely on your machine — no internet connection, no API keys, no cloud uploads.

Audio is captured in rolling chunks, silence is automatically skipped, and timestamped transcripts are printed live to the terminal and saved to `transcript.txt` at the end of each session.

---

## Project Structure

```
audio-to-text/
├── realtime_transcriber.py   ← Main transcription app
├── mic_test.py               ← Mic diagnostic & threshold finder
├── requirements.txt          ← Python dependencies
└── transcript.txt            ← Auto-saved after each session
```

---

## Requirements

Install Python dependencies:

```bash
pip install -r requirements.txt
```

**Windows** — no extra steps needed.

**Linux** — install PortAudio first:

```bash
sudo apt-get install portaudio19-dev python3-pyaudio
```

---

## Quick Start

### Step 1 — Find your mic settings

Run the diagnostic tool first. It lists all audio input devices and measures your mic's live level:

```bash
python mic_test.py
```

Note the two values it prints at the end:
- `Recommended SILENCE_THRESHOLD` (e.g. `10`)
- `Recommended INPUT_DEVICE_INDEX` (e.g. `1`)

### Step 2 — Update config

Open `realtime_transcriber.py` and update the config block at the top:

```python
SILENCE_THRESHOLD = 10      # ← from mic_test output
INPUT_DEVICE_INDEX = 1      # ← from mic_test output
```

### Step 3 — Run

```bash
python realtime_transcriber.py
```

Speak into your mic. Transcriptions appear every 5 seconds. Press `Ctrl+C` to stop — the full session is saved to `transcript.txt` automatically.

---

## Configuration

All settings are at the top of `realtime_transcriber.py`:

| Setting | Default | Description |
|---|---|---|
| `MODEL_SIZE` | `base` | Whisper model size (see table below) |
| `LANGUAGE` | `en` | Language code. Set to `None` for auto-detect |
| `SILENCE_THRESHOLD` | `50` | Audio level below which chunks are skipped |
| `INPUT_DEVICE_INDEX` | `None` | Mic device index. `None` = system default |
| `CHUNK_DURATION` | `5` | Seconds of audio per transcription chunk |
| `DEVICE` | `cpu` | `cpu` or `cuda` (for NVIDIA GPU users) |
| `COMPUTE_TYPE` | `int8` | `int8` = fast/low RAM · `float16` = GPU only |

---

## Model Size Guide

| Model | RAM | Speed | Accuracy | Best for |
|---|---|---|---|---|
| `tiny` | ~400 MB | Fastest | ~80% | Quick prototyping |
| `base` | ~700 MB | Fast | ~85% | ✅ Recommended start |
| `small` | ~1.5 GB | Medium | ~90% | Production use |
| `medium` | ~3 GB | Slower | ~95% | Best free accuracy |
| `large-v3` | ~6 GB | Slow | ~99% | Max accuracy (GPU recommended) |

---

## How It Works

The app runs two threads in parallel:

- **Thread 1 — Record:** Captures mic audio in `CHUNK_DURATION`-second rolling chunks via `pyaudio` and pushes them to an internal queue
- **Thread 2 — Transcribe:** Pulls chunks from the queue, skips silent ones, runs Whisper inference, and prints timestamped output

Example terminal output during a session:

```
[MIC]  Listening in 5s chunks. Speak now!

[....] (silence detected, skipping chunk)
[10:06:04] Hello, hello
[10:06:14] My name is John, can you hear me?
[....] (silence detected, skipping chunk)
```

---

## Troubleshooting

| Problem | Fix |
|---|---|
| Nothing prints when I speak | Run `mic_test.py` and lower `SILENCE_THRESHOLD` |
| Wrong mic being used | Run `mic_test.py`, pick device index, set `INPUT_DEVICE_INDEX` |
| HuggingFace symlink warning | Add `os.environ["HF_HUB_DISABLE_SYMLINKS_WARNING"] = "1"` |
| HuggingFace unauthenticated warning | Add `os.environ["HF_HUB_OFFLINE"] = "1"` (model already cached) |
| Sentences get cut mid-word | Increase `CHUNK_DURATION` to `7` or `8` |
| High CPU usage | Use `MODEL_SIZE = "tiny"` or add a GPU |

---

## Privacy

- ✅ 100% offline — no audio ever leaves your machine
- ✅ No API keys or accounts required
- ✅ Set `HF_HUB_OFFLINE=1` to block all network calls after first model download
- ✅ Transcript saved only locally to `transcript.txt`

---

## Dependencies & Licenses

| Package | License |
|---|---|
| [faster-whisper](https://github.com/SYSTRAN/faster-whisper) | MIT |
| OpenAI Whisper model weights | MIT |
| pyaudio | MIT |
| numpy | BSD |