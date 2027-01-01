# 🎙️ Pathway: Meet Friday

**A voice assistant that thinks on your own laptop.**

![Python](https://img.shields.io/badge/Python-3.11-blue)
![Ollama](https://img.shields.io/badge/LLM-Qwen3.5%204B-black)
![Platform](https://img.shields.io/badge/Platform-Windows%20%2B%20Android-green)
![Status](https://img.shields.io/badge/Status-In%20progress-orange)

> **You:** “Friday, any notifications from 3 PM to 5 PM?”
> **Friday:** “Instagram, from Alex. See you at six.”

Friday listens for its name, understands what you said and answers out loud. The AI model and speech processing run locally, so there is no cloud AI bill and your voice stays on your machine.

## ✨ What it can do

- 🗣️ **Hands-free chat** with a local language model
- 📲 **Reads phone notifications** with the app and sender
- 🕒 **Searches by time**, such as “from 3 PM to 5 PM”
- 📬 **Catches up**: the phone queues messages while the laptop is unavailable
- 🔁 **Avoids repeats**, unless you ask to hear something again
- 🌐 **Opens websites** by voice

## 🧠 How it works

```mermaid
flowchart LR
    Mic[🎤 Your voice] --> STT[faster-whisper]
    STT --> Router{Notification request?}
    Router -- No --> LLM[Qwen3.5 4B on Ollama]
    LLM --> TTS[Piper]
    Router -- Yes --> Inbox[(Local inbox)]
    Phone[📱 MacroDroid] -- HTTP over Wi-Fi --> Inbox
    Inbox --> TTS
    TTS --> Speaker[🔊 Speaker]
```

## 🛠️ Tech stack

| Layer | Tool |
|---|---|
| Language model and tool calling | Qwen3.5 4B with Ollama |
| Speech to text and wake word | faster-whisper |
| Text to speech | Piper |
| Phone bridge | MacroDroid and Python `http.server` |
| Storage | JSON file |

## 🧩 Problems solved along the way

| Challenge | Solution |
|---|---|
| Only 6 GB of GPU memory | Chose a 4B model and kept speech processing on the CPU |
| No ready-made “Friday” wake word | Matched the word in rolling Whisper transcripts |
| Messages lost while the assistant was off | Queued them on the phone and retried |
| Late messages showing the wrong time | Sent the phone's timestamp with each message |
| Messages could contain instructions aimed at the AI | Notifications are read directly and never passed to the model |

## 🚀 Run it yourself

**You need:** Windows, Python 3.11, [Ollama](https://ollama.com), a microphone and an Android phone.

```powershell
git clone https://github.com/YOUR-USERNAME/Pathway-Personal-AI-Assistant.git
cd Pathway-Personal-AI-Assistant
py -3.11 -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
ollama pull qwen3.5:4b
python -m piper.download_voices en_US-lessac-medium
python -m piper.download_voices hi_IN-pratham-medium
Set-Content secret.txt "choose-a-long-password"
python main.py
```

**Phone setup:** in MacroDroid, create a “Notification Received” macro that sends an HTTP POST to `http://YOUR-PC-IP:8765/YOUR-PASSWORD` with this plain-text body, using MacroDroid's magic text for the values:

```
T=year-month-day hour:minute
App name
Notification title
Notification text
```

To queue failed messages, save them in a MacroDroid variable separated by `###` and resend them on a timer.

## 🔒 Privacy and limits

- Notification traffic travels over unencrypted HTTP, so use a trusted Wi-Fi network only.
- Received messages are stored as plain text on the laptop for about a day.
- Social apps and the phone bridge still use the internet as usual.
- Verification codes are filtered by a basic keyword check, which can miss some.

## 🗺️ Roadmap

- [ ] Kokoro for a more natural local voice
- [ ] Google Calendar scheduling
- [ ] WhatsApp from a second phone space
- [ ] Desktop app with a system tray icon
