#!/usr/bin/env bash
#
# Tiny C Coder - local chat launcher.
#
# Run this from a directory that contains the model weights (a *.gguf) and an
# inference engine (anything providing llama-server). It auto-detects both,
# then starts an Ollama-style terminal chat by default. Use --web for the
# browser UI instead.
#
# Engine auto-detection (needs llama-server):
#   1. --engine-bin DIR                (explicit directory holding llama-server)
#   2. ik_llama_cpp_binaries wheel     (./infer-venv, ./venv, ./.venv)
#   3. a local llama.cpp build         (./llama.cpp/build/bin, ./build/bin, ./bin)
#   4. llama-server on PATH
#
# Model auto-detection: tiny-c-coder-q4_k_m.gguf / -f16.gguf, else any *.gguf
# in the current dir, models/ or out/.
#
# Usage:
#   ./chat.sh                     terminal chat (default, Ollama-style REPL)
#   ./chat.sh --web               browser chat UI instead
#   ./chat.sh --model FILE.gguf   use a specific GGUF
#   ./chat.sh --port 9090         server port (default 8080)
#   ./chat.sh --ctx 16384         context length (default 8192)
#   ./chat.sh --engine-bin DIR    point at a directory holding llama-server
#
set -euo pipefail

MODEL=""
PORT=8080
MODE="repl"        # repl (default, terminal) | web
ENGINE_BIN=""
CTX=8192
NGL=99             # offload every layer to the GPU (99 exceeds any real layer count)

usage() {
  cat <<'EOF'
Tiny C Coder - local chat launcher.

Run from a directory containing the GGUF model + an inference engine
(anything providing llama-server). Auto-detects both, then starts an
Ollama-style terminal chat. Use --web for the browser UI.

  ./chat.sh                 terminal chat (default, Ollama-style REPL)
  ./chat.sh --web           browser chat UI (http://127.0.0.1:8080)
  ./chat.sh --model F.gguf  use a specific GGUF
  ./chat.sh --port N        server port (default 8080)
  ./chat.sh --ctx N         context length (default 8192)
  ./chat.sh --engine-bin DIR  dir holding llama-server

Engine detection: --engine-bin, ik_llama_cpp_binaries wheel in
./infer-venv|./venv|./.venv, local build ./llama.cpp/build/bin|./build/bin|./bin,
then llama-server on PATH.
EOF
  exit 0
}

while [[ $# -gt 0 ]]; do
  case "$1" in
    --model)      MODEL="${2:?--model needs a path}"; shift 2;;
    --port)       PORT="${2:?--port needs a number}"; shift 2;;
    --ctx)        CTX="${2:?--ctx needs a number}"; shift 2;;
    --engine-bin) ENGINE_BIN="${2:?--engine-bin needs a path}"; shift 2;;
    --web)        MODE="web"; shift;;
    -h|--help)    usage;;
    *) echo "unknown argument: $1 (try --help)" >&2; exit 1;;
  esac
done

# ---------- 1. locate the GGUF ----------
find_model() {
  if [[ -n "$MODEL" ]]; then
    [[ -f "$MODEL" ]] || { echo "model not found: $MODEL" >&2; exit 1; }
    printf '%s\n' "$MODEL"; return 0
  fi
  local cand d g
  for cand in tiny-c-coder-q4_k_m.gguf tiny-c-coder-f16.gguf; do
    for d in . models out; do
      [[ -f "$d/$cand" ]] && { printf '%s\n' "$d/$cand"; return 0; }
    done
  done
  for d in . models out; do
    [[ -d "$d" ]] || continue
    g=$(find "$d" -maxdepth 1 -name '*.gguf' -print -quit 2>/dev/null || true)
    [[ -n "$g" ]] && { printf '%s\n' "$g"; return 0; }
  done
  echo "ERROR: no .gguf model found. Put a GGUF here (or in models/ or out/), or pass --model." >&2
  exit 1
}
MODEL_PATH="$(find_model)"

# ---------- 2. locate llama-server ----------
ENGINE_DIR=""
SERVER=""
if [[ -n "$ENGINE_BIN" ]]; then
  ENGINE_DIR="$ENGINE_BIN"
else
  for d in ./infer-venv ./venv ./.venv; do
    [[ -d "$d" ]] || continue
    for py in "$d"/lib/python*/site-packages/ik_llama_cpp_binaries/bin; do
      if [[ -d "$py" ]]; then ENGINE_DIR="$py"; break; fi
    done
    [[ -n "$ENGINE_DIR" ]] && break
  done
fi
if [[ -z "$ENGINE_DIR" ]]; then
  for d in ./llama.cpp/build/bin ./build/bin ./bin; do
    if [[ -d "$d" ]]; then ENGINE_DIR="$d"; break; fi
  done
fi
if [[ -n "$ENGINE_DIR" ]]; then
  # the ik wheel bundles libggml/libllama/libcudart/libcublas next to the binaries
  export LD_LIBRARY_PATH="$ENGINE_DIR${LD_LIBRARY_PATH:+:$LD_LIBRARY_PATH}"
  [[ -x "$ENGINE_DIR/llama-server" ]] && SERVER="$ENGINE_DIR/llama-server"
fi
[[ -z "$SERVER" ]] && command -v llama-server >/dev/null 2>&1 && SERVER="$(command -v llama-server)"
if [[ -z "$SERVER" ]]; then
  echo "ERROR: llama-server not found. Options:" >&2
  echo "  - install the ik_llama_cpp_binaries wheel into ./infer-venv (see results/expanded_benchmark_and_inference.md)," >&2
  echo "  - build llama.cpp into ./llama.cpp/build/bin, or" >&2
  echo "  - put llama-server on PATH, or pass --engine-bin DIR." >&2
  exit 1
fi

# ---------- 3. launch ----------
if [[ "$MODE" == "web" ]]; then
  URL="http://127.0.0.1:$PORT"
  echo "Starting Tiny C Coder web chat ..."
  echo "  model:  $MODEL_PATH"
  echo "  engine: ${ENGINE_DIR:-PATH}"
  echo "  web UI: $URL   (Ctrl-C to stop)"
  if command -v xdg-open >/dev/null 2>&1; then (xdg-open "$URL" >/dev/null 2>&1 &) || true
  elif command -v open   >/dev/null 2>&1; then (open "$URL"   >/dev/null 2>&1 &) || true
  fi
  exec "$SERVER" -m "$MODEL_PATH" --jinja --host 127.0.0.1 --port "$PORT" -ngl "$NGL" -c "$CTX"
fi

# Terminal REPL (default): run llama-server in the background, wait for it to be
# ready, drive the Ollama-style REPL, and tear the server down on exit.
command -v python3 >/dev/null 2>&1 || { echo "ERROR: python3 is required for the terminal chat" >&2; exit 1; }
HERE="$(cd "$(dirname "$0")" && pwd)"
REPL="$HERE/chat_repl.py"
[[ -f "$REPL" ]] || { echo "ERROR: chat_repl.py not found next to chat.sh" >&2; exit 1; }

SRVLOG="$(mktemp /tmp/tiny-c-coder-server.XXXXXX.log)"
echo "Starting Tiny C Coder (model: $MODEL_PATH) ..."
"$SERVER" -m "$MODEL_PATH" --jinja --host 127.0.0.1 --port "$PORT" -ngl "$NGL" -c "$CTX" > "$SRVLOG" 2>&1 &
SRV=$!
cleanup() { [[ -n "${SRV:-}" ]] && kill "$SRV" 2>/dev/null || true; }
trap cleanup EXIT
trap 'cleanup; exit 130' INT
trap 'cleanup; exit 143' TERM

echo "Loading model on the GPU (a few seconds) ..."
ready=0
for _ in $(seq 1 90); do
  if ! kill -0 "$SRV" 2>/dev/null; then
    echo "ERROR: the chat server exited during startup. Last log lines:" >&2
    tail -n 20 "$SRVLOG" >&2
    exit 1
  fi
  if curl -sf "http://127.0.0.1:$PORT/v1/models" 2>/dev/null | grep -q '"id"'; then
    ready=1; break
  fi
  sleep 1
done
if [[ "$ready" -ne 1 ]]; then
  echo "ERROR: server did not become ready within 90s. Last log lines:" >&2
  tail -n 20 "$SRVLOG" >&2
  exit 1
fi

python3 "$REPL" --url "http://127.0.0.1:$PORT"