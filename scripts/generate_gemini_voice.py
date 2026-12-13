#!/usr/bin/env python3
"""Generate one approved Gemini 3.8 TTS WAV from a JSON request.

The script never prints the API key or response payload. It accepts the exact
transcript and writes a complete WAV returned by Gemini Interactions API.
"""
import base64
import json
import os
import sys
import urllib.error
import urllib.request
import wave
from pathlib import Path

MODEL_DEFAULT = "gemini-3.8-flash-tts"
VOICE_DEFAULT = "Charon"
MAX_CHARS = 5000
ENDPOINT = "https://generativelanguage.googleapis.com/v1beta/interactions"


def fail(message):
    raise SystemExit(message)


def main():
    if len(sys.argv) != 3:
        fail("Usage: python scripts/generate_gemini_voice.py REQUEST.json OUTPUT.wav")

    api_key = os.environ.get("GEMINI_API_KEY", "").strip()
    if not api_key:
        fail("GEMINI_API_KEY is missing from the environment.")

    request_path = Path(sys.argv[1])
    output_path = Path(sys.argv[2])
    try:
        request_data = json.loads(request_path.read_text(encoding="utf-8"))
    except Exception as exc:
        fail(f"Could not read voice request JSON: {exc}")

    text = request_data.get("text", "")
    if not isinstance(text, str):
        fail("Request field 'text' must be a string.")
    text = text.strip()
    if not text or len(text) > MAX_CHARS:
        fail(f"Transcript must contain 1 to {MAX_CHARS} characters.")

    # Fixed defaults protect the approved channel voice; explicit model/voice
    # overrides are deliberately not accepted in production requests.
    style = request_data.get(
        "style",
        "Egyptian Arabic narration, natural native Egyptian pronunciation, "
        "calm, clear, warm and confident; medium pace, conversational but "
        "professional. Read the transcript verbatim without translating, "
        "rewriting, adding words or reading instructions aloud."
    )
    if not isinstance(style, str) or len(style) > 1000:
        fail("Request field 'style' must be a string of at most 1000 characters.")

    payload = {
        "model": MODEL_DEFAULT,
        "input": [{
            "type": "user_input",
            "content": [{
                "type": "text",
                "text": text,
                "annotations": [{
                    "type": "speech_metadata",
                    "style": style
                }]
            }]
        }],
        "response_format": {"type": "audio"},
        "generation_config": {
            "speech_config": [{"voice": VOICE_DEFAULT}]
        }
    }

    body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
    req = urllib.request.Request(
        ENDPOINT,
        data=body,
        headers={
            "x-goog-api-key": api_key,
            "Content-Type": "application/json"
        },
        method="POST"
    )

    try:
        with urllib.request.urlopen(req, timeout=180) as response:
            result = json.loads(response.read().decode("utf-8"))
    except urllib.error.HTTPError as exc:
        # Do not echo request headers, key, or raw response.
        try:
            detail = json.loads(exc.read().decode("utf-8")).get("error", {}).get("message", "")
        except Exception:
            detail = ""
        fail(f"Gemini TTS request failed (HTTP {exc.code}): {detail or 'No safe error detail returned.'}")
    except Exception as exc:
        fail(f"Gemini TTS request failed: {type(exc).__name__}: {exc}")

    audio_b64 = None
    output_audio = result.get("output_audio")
    if isinstance(output_audio, dict):
        audio_b64 = output_audio.get("data")

    if not audio_b64:
        for step in result.get("steps", []):
            if step.get("type") == "model_output":
                for part in step.get("content", []):
                    if part.get("type") == "audio" and part.get("data"):
                        audio_b64 = part["data"]

    if not audio_b64:
        fail("Gemini returned no audio data. No WAV was written.")

    try:
        audio_bytes = base64.b64decode(audio_b64, validate=True)
    except Exception:
        fail("Gemini returned audio data that was not valid base64.")

    if len(audio_bytes) < 44 or audio_bytes[:4] != b"RIFF" or audio_bytes[8:12] != b"WAVE":
        fail("Gemini response was not a complete WAV file; refusing to save it.")

    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_bytes(audio_bytes)

    try:
        with wave.open(str(output_path), "rb") as wav:
            channels = wav.getnchannels()
            sample_rate = wav.getframerate()
            sample_width = wav.getsampwidth()
            frames = wav.getnframes()
            duration = frames / float(sample_rate)
    except Exception:
        output_path.unlink(missing_ok=True)
        fail("Generated WAV could not be parsed; deleted the invalid output.")

    if channels != 1 or sample_rate not in (24000, 48000) or sample_width != 2 or duration <= 0:
        output_path.unlink(missing_ok=True)
        fail(
            "Unexpected WAV format; expected mono 16-bit PCM at 24 or 48 kHz. "
            "Invalid output was deleted."
        )

    print(f"Generated {output_path}: voice={VOICE_DEFAULT}, model={MODEL_DEFAULT}, "
          f"duration={duration:.2f}s, sample_rate={sample_rate}Hz, "
          f"channels={channels}, bytes={len(audio_bytes)}.")
    print("Transcript was sent verbatim. Review the WAV before using it in a final video.")


if __name__ == "__main__":
    main()
