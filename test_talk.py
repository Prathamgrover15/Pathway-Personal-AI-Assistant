import ollama
from voice import listen, speak

history = [{"role": "system", "content": "You are a brief voice assistant."}]
while True:
    input("Press Enter, then speak...")
    text = listen()
    if not text:
        continue
    history.append({"role": "user", "content": text})
    reply = ollama.chat(model="qwen3.5:4b", messages=history, think=False)
    history.append(reply.message)
    speak(reply.message.content)