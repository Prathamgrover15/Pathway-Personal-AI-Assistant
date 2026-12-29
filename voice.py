import wave, winsound
import sounddevice as sd
from faster_whisper import WhisperModel
from piper import PiperVoice
stt = WhisperModel("small", device="cpu", compute_type="int8")
tts = PiperVoice.load("en_US-lessac-medium.onnx")
def listen(seconds=6):
    print("Listening...")
    audio = sd.rec(int(seconds * 16000), samplerate=16000, channels=1, dtype="float32")
    sd.wait()
    segments, _ = stt.transcribe(audio.flatten(), language="en")
    text = " ".join(s.text for s in segments).strip()
    print("You:", text)
    return text
def speak(text):
    print("AI:", text)
    with wave.open("reply.wav", "wb") as f:
        tts.synthesize_wav(text, f)
    winsound.PlaySound("reply.wav", winsound.SND_FILENAME)