import wave, winsound
import sounddevice as sd
from faster_whisper import WhisperModel
from piper import PiperVoice
import numpy as np

stt = WhisperModel("small", device="cpu", compute_type="int8")
tts_en = PiperVoice.load("en_US-lessac-medium.onnx")
tts_hi = PiperVoice.load("hi_IN-pratham-medium.onnx")

def listen(max_seconds=8):
    print("Listening...")
    chunks, quiet, started = [], 0, False
    with sd.InputStream(samplerate=16000, channels=1, dtype="float32") as mic:
        for _ in range(max_seconds * 10):
            chunk, _ = mic.read(1600)
            chunks.append(chunk.flatten())
            if np.abs(chunk).mean() > 0.01:
                started, quiet = True, 0
            elif started:
                quiet += 1
                if quiet >= 10:
                    break
    segments, _ = stt.transcribe(np.concatenate(chunks), language="en", vad_filter=True)
    text = " ".join(s.text for s in segments).strip()
    print("You:", text)
    return text

def speak(text):
    print("AI:", text)
    hindi = any("\u0900" <= c <= "\u097f" for c in text)
    voice = tts_hi if hindi else tts_en
    with wave.open("reply.wav", "wb") as f:
        voice.synthesize_wav(text, f)
    winsound.PlaySound("reply.wav", winsound.SND_FILENAME)