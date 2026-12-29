import webbrowser
from datetime import datetime
import numpy as np
import ollama, sounddevice as sd
from faster_whisper import WhisperModel
from voice import listen, speak
import notify_server

def open_website(url: str) -> str:
    """Open a website in the browser.

    Args:
        url: Full address starting with https://
    """
    if not url.startswith("https://"):
        return "Blocked: only https addresses."
    webbrowser.open(url)
    return "Opened."

TOOLS = {"open_website": open_website}
APPS = ["instagram", "gmail", "youtube", "linkedin", "whatsapp"]

def ask(text):
    now = datetime.now().strftime("%A %Y-%m-%d %H:%M")
    messages = [
        {"role": "system", "content": f"You are a voice assistant. Answer in one or two short sentences. Now is {now}."},
        {"role": "user", "content": text},
    ]
    for _ in range(3):
        msg = ollama.chat(model="qwen3.5:4b", messages=messages,
                          tools=list(TOOLS.values()), think=False).message
        messages.append(msg)
        if not msg.tool_calls:
            return msg.content
        for call in msg.tool_calls:
            name = call.function.name
            try:
                result = TOOLS[name](**call.function.arguments)
            except Exception as e:
                result = f"Error: {e}"
            messages.append({"role": "tool", "tool_name": name, "content": result})
    return "Sorry, I couldn't finish that."

def read_notifications(said):
    # Read directly, so a message can't give the AI instructions
    wanted = [a for a in APPS if a in said] or APPS
    found = [m for m in notify_server.inbox
             if m.split("\n")[0].strip().lower() in wanted]
    for m in found:
        low = m.lower()
        if "otp" in low or "verification code" in low or "ओटीपी" in low:
            speak("You have a verification code. Check your phone.")
        else:
            speak(m.replace("\n", ". "))
        notify_server.inbox.remove(m)
    if not found:
        speak("No new notifications.")

wake_stt = WhisperModel("base.en", device="cpu", compute_type="int8")

def wait_for_wake_word():
    buffer = np.zeros(0, dtype="float32")
    with sd.InputStream(samplerate=16000, channels=1, dtype="float32") as mic:
        while True:
            chunk, _ = mic.read(16000)  # 1 second
            buffer = np.concatenate([buffer, chunk.flatten()])[-40000:]
            segments, _ = wake_stt.transcribe(buffer, language="en", vad_filter=True)
            heard = "".join(s.text for s in segments).lower()
            if "pathway" in "".join(c for c in heard if c.isalpha()):
                return

notify_server.start()

while True:
    print("Say 'Hey Pathway'")
    wait_for_wake_word()
    speak("Yes?")
    text = listen()
    if not text:
        continue
    said = text.lower().replace(" ", "")
    if "notification" in said:
        read_notifications(said)
    else:
        speak(ask(text))