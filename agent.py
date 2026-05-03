import ollama
import sys
from pathlib import Path

file_path = sys.argv[1] if len(sys.argv) > 1 else "notes/onboarding_template.txt"
model = sys.argv[2] if len(sys.argv) > 2 else "llama3.1:8b"

with open(Path(file_path)) as f:
    content = f.read()

tools = [
    {"type": "function", "function": {"name": "write_file", "description": "Write file", "parameters": {"type": "object", "properties": {"path": {"type": "string"}, "content": {"type": "string"}}, "required": ["path", "content"]}}}
]

resp = ollama.chat(model=model, messages=[{"role": "user", "content": f"You are a meeting notes assistant. Read these notes and write a clean professional summary for the user. Do not repeat the notes verbatim. summarize the meeting notes below into a clean professional paragraph\n\n{content}"}], tools=tools)

msg = resp.message
if msg.tool_calls:
    for tc in msg.tool_calls:
        name, args = tc.function.name, tc.function.arguments
        if name == "read_file":
            with open(args["path"]) as f:
                print(f"[read_file] {len(f.read())} chars")
        elif name == "write_file":
            Path(args["path"]).parent.mkdir(parents=True, exist_ok=True)
            with open(args["path"], 'w') as f:
                f.write(args["content"])
            print(f"[write_file] {args['path']}")

print(msg.content)
