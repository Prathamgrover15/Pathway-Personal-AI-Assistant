import ollama
history = [{"role": "system", "content": "You are a brief, helpful assistant."}]
while True:
    history.append({"role": "user", "content": input("You: ")})
    reply = ollama.chat(model="qwen3.5:4b", messages=history, think=False)
    history.append(reply.message)
    print("AI:", reply.message.content)