import webbrowser
from datetime import datetime
import numpy as np
import ollama, sounddevice as sd
from faster_whisper import WhisperModel
from voice import listen, speak
import notify_server
import re
import time
from datetime import datetime, timedelta

APP_WORDS = {
    "instagram": ["insta"],
    "whatsapp": ["whatsapp", "watsapp"],
    "gmail": ["gmail", "mail"],
    "youtube": ["youtube"],
    "linkedin": ["linkedin"],
}

def open_website(url: str) -> str:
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
                          tools=list(TOOLS.values()), think=False,keep_alive="30m").message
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

def time_range(said):
    s = said.replace("a.m.", "am").replace("p.m.", "pm")
    m = re.search(r"(\d{1,2})(?::(\d\d))?(am|pm)?(?:to|and|till|until|-)"
                  r"(\d{1,2})(?::(\d\d))?(am|pm)", s)
    if not m:
        return None
    h1, m1, p1, h2, m2, p2 = m.groups()

    def at(hour, minute, half):
        hour = int(hour) % 12 + (12 if half == "pm" else 0)
        return datetime.now().replace(hour=hour, minute=int(minute or 0),
                                      second=0, microsecond=0)

    start, end = at(h1, m1, p1 or p2), at(h2, m2, p2)
    if start > end:
        start -= timedelta(hours=24 if p1 else 12)
    if "yesterday" in s or start > datetime.now():
        start -= timedelta(days=1)
        end -= timedelta(days=1)
    return start.timestamp(), end.timestamp()

def read_notifications(said):
    span = time_range(said)
    said = re.sub(r"[^a-z]", "", said)
    asked = [a for a, words in APP_WORDS.items() if any(w in said for w in words)]
    wanted = asked or list(APP_WORDS)
    earlier = any(w in said for w in ["earlier", "older", "previous", "all"])
    notify_server.save()  # drops anything over a day old
    found = False

    for item in list(notify_server.inbox):
        app, title, message = (item["text"].split("\n", 2) + ["", ""])[:3]
        if app.strip().lower() not in wanted:
            continue
        if item["read"] and "again" not in said:
            continue
        if span:
            if not span[0] <= item["time"] <= span[1]:
                continue
        elif not earlier and time.time() - item["time"] > 120:
            continue
        found = True
        sender = re.sub(r"\[.*?\]", "", title).strip() or "unknown sender"
        low = item["text"].lower()
        if "otp" in low or "verification code" in low or "ओटीपी" in low:
            speak(f"{app} verification code. Check your phone.")
        else:
            speak(f"{app}, from {sender}. {message}")
        item["read"] = True

    notify_server.save()
    if not found:
        speak("Nothing found." if earlier or span else "Nothing new. You can ask for earlier notifications.")
wake_stt = WhisperModel("base.en", device="cpu", compute_type="int8")
def wait_for_wake_word():
    buffer = np.zeros(0, dtype="float32")
    with sd.InputStream(samplerate=16000, channels=1, dtype="float32") as mic:
        while True:
            chunk, _ = mic.read(16000)  # 1 second
            buffer = np.concatenate([buffer, chunk.flatten()])[-40000:]
            segments, _ = wake_stt.transcribe(buffer, language="en", vad_filter=True)
            heard = "".join(s.text for s in segments).lower()
            if "friday" in "".join(c for c in heard if c.isalpha()):
                return

notify_server.start()

while True:
    print("Say 'Hey Friday'")
    wait_for_wake_word()
    speak("Yes?")
    text = listen()
    if not text:
        continue
    said = text.lower().replace(" ", "")
    if any(w in said for w in ["notification", "message", "mail"]):
        read_notifications(said)
    else:
        speak(ask(text))