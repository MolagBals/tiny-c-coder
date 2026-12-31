#!/usr/bin/env bash
#
# Tiny C Coder - local chat launcher.
#
# Run this from a directory that contains the model weights (a *.gguf) and an
# inference engine. It auto-detects both, then starts a chat server with a
# built-in web UI and prints the URL. Use --cli for a terminal chat instead.
#
# Engine auto-detection order:
#   1. --engine-bin DIR                (explicit directory holding llama-server)
#   2. ik_llama_cpp_binaries wheel     (./infer-venv, ./venv, ./.venv)
#   3. a local llama.cpp build         (./llama.cpp/build/bin, ./build/bin, ./bin)
#   4. llama-server / llama-cli on PATH
#
# Model auto-detection: tiny-c-coder-q4_k_m.gguf / -f16.gguf, else any *.gguf
# in the current dir, models/ or out/.
#
# Usage:
#   ./chat.sh                     web chat UI (default)
#   ./chat.sh --cli               interactive terminal chat
#   ./chat.sh --model FILE.gguf   use a specific GGUF
#   ./chat.sh --port 9090         change the web UI port
#   ./chat.sh --ctx 16384         context length (default 8192)
#   ./chat.sh --engine-bin DIR    point at a directory holding llama-server
#
set -euo pipefail

MODEL=""
PORT=8080
MODE="server"
ENGINE_BIN=""
CTX=8192
NGL=99          # offload every layer to the GPU (99 exceeds any real layer count)

usage() {
  cat <<'EOF'
Tiny C Coder - local chat launcher.

Run from a directory containing the GGUF model + an inference engine.
Auto-detects both, then starts a chat server (built-in web UI) or a
terminal chat.

  ./chat.sh                 web chat UI (default, http://127.0.0.1:8080)
  ./chat.sh --cli           interactive terminal chat
  ./chat.sh --model F.gguf  use a specific GGUF
  ./chat.sh --port N        web UI port (default 8080)
  ./chat.sh --ctx N         context length (default 8192)
  ./chat.sh --engine-bin DIR  dir holding llama-server / llama-cli

Engine detection order: --engine-bin, ik_llama_cpp_binaries wheel in
./infer-venv|./venv|./.venv, local build ./llama.cpp/build/bin|./build/bin|./bin,
then llama-server / llama-cli on PATH.
EOF
  exit 0
}

while [[ $# -gt 0 ]]; do
  case "$1" in
    --model)      MODEL="${2:?--model needs a path}"; shift 2;;
    --port)       PORT="${2:?--port needs a number}"; shift 2;;
    --ctx)        CTX="${2:?--ctx needs a number}"; shift 2;;
    --engine-bin) ENGINE_BIN="${2:?--engine-bin needs a path}"; shift 2;;
    --cli)        MODE="cli"; shift;;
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

# ---------- 2. locate the inference engine ----------
ENGINE_DIR=""
SERVER=""
CLI=""

if [[ -n "$ENGINE_BIN" ]]; then
  ENGINE_DIR="$ENGINE_BIN"
else
  # ik_llama_cpp_binaries wheels in the usual local venv locations
  for d in ./infer-venv ./venv ./.venv; do
    [[ -d "$d" ]] || continue
    for py in "$d"/lib/python*/site-packages/ik_llama_cpp_binaries/bin; do
      if [[ -d "$py" ]]; then ENGINE_DIR="$py"; break; fi
    done
    [[ -n "$ENGINE_DIR" ]] && break
  done
fi
# a local llama.cpp build
if [[ -z "$ENGINE_DIR" ]]; then
  for d in ./llama.cpp/build/bin ./build/bin ./bin; do
    if [[ -d "$d" ]]; then ENGINE_DIR="$d"; break; fi
  done
fi

if [[ -n "$ENGINE_DIR" ]]; then
  # the ik wheel bundles libggml/libllama/libcudart/libcublas next to the binaries
  export LD_LIBRARY_PATH="$ENGINE_DIR${LD_LIBRARY_PATH:+:$LD_LIBRARY_PATH}"
  [[ -x "$ENGINE_DIR/llama-server" ]] && SERVER="$ENGINE_DIR/llama-server"
  [[ -x "$ENGINE_DIR/llama-cli"    ]] && CLI="$ENGINE_DIR/llama-cli"
fi
[[ -z "$SERVER" ]] && command -v llama-server >/dev/null 2>&1 && SERVER="$(command -v llama-server)"
[[ -z "$CLI"    ]] && command -v llama-cli    >/dev/null 2>&1 && CLI="$(command -v llama-cli)"

if [[ -z "$SERVER" && -z "$CLI" ]]; then
  echo "ERROR: no inference engine found. Options:" >&2
  echo "  - install the ik_llama_cpp_binaries wheel into ./infer-venv (see results/expanded_benchmark_and_inference.md)," >&2
  echo "  - build llama.cpp into ./llama.cpp/build/bin, or" >&2
  echo "  - put llama-server / llama-cli on PATH, or pass --engine-bin DIR." >&2
  exit 1
fi

# ---------- 3. launch ----------
if [[ "$MODE" == "cli" ]]; then
  [[ -n "$CLI" ]] || { echo "llama-cli not available (needed for --cli)" >&2; exit 1; }
  echo "Tiny C Coder - terminal chat (Ctrl-D or type /exit to quit)"
  echo "  model: $MODEL_PATH"
  exec "$CLI" -m "$MODEL_PATH" --jinja -ngl "$NGL" -c "$CTX"
fi

if [[ -z "$SERVER" ]]; then
  if [[ -n "$CLI" ]]; then
    echo "llama-server not found; falling back to terminal chat." >&2
    exec "$CLI" -m "$MODEL_PATH" --jinja -ngl "$NGL" -c "$CTX"
  fi
  echo "llama-server not found." >&2; exit 1
fi

URL="http://127.0.0.1:$PORT"
echo "Starting Tiny C Coder chat server ..."
echo "  model:  $MODEL_PATH"
echo "  engine: ${ENGINE_DIR:-PATH}"
echo "  web UI: $URL   (Ctrl-C to stop)"
# best-effort: open a browser if a desktop opener is available
if command -v xdg-open >/dev/null 2>&1; then (xdg-open "$URL" >/dev/null 2>&1 &) || true
elif command -v open   >/dev/null 2>&1; then (open "$URL"   >/dev/null 2>&1 &) || true
fi
exec "$SERVER" -m "$MODEL_PATH" --jinja --host 127.0.0.1 --port "$PORT" -ngl "$NGL" -c "$CTX"