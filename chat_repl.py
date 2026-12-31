#!/usr/bin/env python3
"""Tiny C Coder - an Ollama-style terminal chat.

Streams responses from a local llama-server (OpenAI-compatible API).
chat.sh starts the server and invokes this; it can also run standalone
against an already-running server via --url.
"""
import argparse
import json
import sys
import urllib.error
import urllib.request


def discover_model(url):
    try:
        with urllib.request.urlopen(url + "/v1/models", timeout=10) as r:
            data = json.load(r).get("data") or []
            if data:
                return data[0].get("id", "")
    except Exception:
        pass
    return ""


def stream_chat(url, model, messages, temperature, max_tokens):
    payload = {
        "model": model,
        "messages": messages,
        "stream": True,
        "temperature": temperature,
        "max_tokens": max_tokens,
    }
    req = urllib.request.Request(
        url + "/v1/chat/completions",
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json"},
    )
    out = []
    with urllib.request.urlopen(req) as resp:
        for raw in resp:
            line = raw.decode("utf-8", "replace").strip()
            if not line.startswith("data:"):
                continue
            body = line[len("data:"):].strip()
            if body == "[DONE]":
                break
            try:
                obj = json.loads(body)
            except json.JSONDecodeError:
                continue
            choices = obj.get("choices") or []
            if not choices:
                continue
            tok = (choices[0].get("delta") or {}).get("content")
            if tok:
                sys.stdout.write(tok)
                sys.stdout.flush()
                out.append(tok)
    sys.stdout.write("\n")
    sys.stdout.flush()
    return "".join(out)


def main():
    ap = argparse.ArgumentParser(description="Tiny C Coder terminal chat")
    ap.add_argument("--url", default="http://127.0.0.1:8080", help="llama-server base URL")
    ap.add_argument("--model", default="", help="model id (auto-discovered if omitted)")
    ap.add_argument("--temp", type=float, default=0.2, help="sampling temperature")
    ap.add_argument("--max-tokens", type=int, default=2048, help="max tokens per reply")
    args = ap.parse_args()

    url = args.url.rstrip("/")
    model = args.model or discover_model(url)
    if not model:
        print("warning: could not discover model id; using 'tiny-c-coder'", file=sys.stderr)
        model = "tiny-c-coder"

    print("Tiny C Coder - terminal chat: describe a C function, get the code.")
    print(f"  server: {url}")
    print(f"  model:  {model}")
    print("  commands: /clear resets, /bye quits (or Ctrl-D)")
    print()

    messages = []
    while True:
        try:
            user = input(">>> ")
        except (EOFError, KeyboardInterrupt):
            print("\nbye")
            break
        user = user.strip()
        if not user:
            continue
        if user.lower() in ("/bye", "/exit", "/quit", "/q"):
            print("bye")
            break
        if user.lower() == "/clear":
            messages = []
            print("(conversation cleared)")
            continue
        messages.append({"role": "user", "content": user})
        try:
            reply = stream_chat(url, model, messages, args.temp, args.max_tokens)
        except urllib.error.URLError as e:
            print(f"\n[server unreachable: {e}]", file=sys.stderr)
            messages.pop()
            continue
        except Exception as e:  # noqa: BLE001
            print(f"\n[error: {e}]", file=sys.stderr)
            messages.pop()
            continue
        messages.append({"role": "assistant", "content": reply})


if __name__ == "__main__":
    main()