#!/usr/bin/env python3
"""Call Gemini REST API. Never print the API key."""
import json, os, sys, time, urllib.request, urllib.error

KEY = os.environ.get("GEMINI_API_KEY")
if not KEY:
    print("ERROR: GEMINI_API_KEY is not set", file=sys.stderr)
    sys.exit(2)

PROMPT_PATH = sys.argv[1]
OUT_PATH = sys.argv[2]
META_PATH = sys.argv[3] if len(sys.argv) > 3 else OUT_PATH + ".meta.json"

# Standing rule: Hydrogen first; Flash Lite only if Hydrogen errors.
# Do NOT use gemini-3.1-pro-preview.
MODELS = [
    "models/gemini-4-hydrogen",
    "models/gemini-3.5-flash-lite",
]

prompt = open(PROMPT_PATH, encoding="utf-8").read()
body = json.dumps({
    "contents": [{"parts": [{"text": prompt}]}],
    "generationConfig": {
        "temperature": 0.2,
        "maxOutputTokens": 32768,
    },
}).encode()

def redact(s: str) -> str:
    return s.replace(KEY, "[REDACTED]") if KEY else s

def call(model: str):
    url = f"https://generativelanguage.googleapis.com/v1beta/{model}:generateContent?key={KEY}"
    req = urllib.request.Request(url, body, {"content-type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=420) as resp:
            raw = resp.read()
            return resp.status, raw, None
    except urllib.error.HTTPError as e:
        err = e.read().decode("utf-8", "replace")
        return e.code, None, redact(err)
    except Exception as e:
        return 0, None, redact(repr(e))

attempts = []
used_model = None
status = None
text = None
error = None

for model in MODELS:
    t0 = time.time()
    status, raw, err = call(model)
    elapsed = round(time.time() - t0, 2)
    attempts.append({"model": model, "status": status, "elapsed_s": elapsed, "error_excerpt": (err or "")[:800]})
    print(f"TRY {model} -> HTTP {status} in {elapsed}s", flush=True)
    if status in (429, 503) and model == MODELS[0] and not any(a.get("retried") for a in attempts[:-1]):
        wait = 25
        print(f"BACKOFF {wait}s then retry {model} once", flush=True)
        time.sleep(wait)
        t1 = time.time()
        status, raw, err = call(model)
        elapsed2 = round(time.time() - t1, 2)
        attempts[-1]["retried"] = True
        attempts.append({"model": model, "status": status, "elapsed_s": elapsed2, "error_excerpt": (err or "")[:800], "retry_after_backoff_s": wait})
        print(f"RETRY {model} -> HTTP {status} in {elapsed2}s", flush=True)
    if status == 200 and raw:
        data = json.loads(raw)
        raw_path = OUT_PATH + ".raw.json"
        open(raw_path, "w", encoding="utf-8").write(redact(json.dumps(data)))
        cands = data.get("candidates") or []
        if not cands:
            error = "no candidates: " + redact(json.dumps(data)[:1000])
            print("ERROR no candidates", flush=True)
            continue
        parts = (cands[0].get("content") or {}).get("parts") or []
        text = "".join(p.get("text", "") for p in parts if not p.get("thought"))
        if not text.strip():
            error = "empty text in candidate"
            print("ERROR empty text", flush=True)
            continue
        used_model = model
        error = None
        break
    print(f"FALLBACK because HTTP {status}", flush=True)

meta = {
    "used_model": used_model,
    "final_status": status,
    "attempts": attempts,
    "error": error,
    "output_chars": len(text or ""),
}
open(META_PATH, "w", encoding="utf-8").write(json.dumps(meta, indent=2))

if not text:
    print("FAILED", json.dumps(meta, indent=2), flush=True)
    sys.exit(1)

open(OUT_PATH, "w", encoding="utf-8").write(text)
print(f"WROTE {OUT_PATH} ({len(text)} chars) model={used_model}", flush=True)
