#!/usr/bin/env python3
"""Safely smoke-test a reachable ComfyUI server without submitting a generation job."""
import json
import os
import sys
import urllib.error
import urllib.parse
import urllib.request

base = os.environ.get("COMFYUI_BASE_URL", "").strip().rstrip("/")
token = os.environ.get("COMFYUI_API_TOKEN", "").strip()
if not base:
    raise SystemExit("Missing COMFYUI_BASE_URL GitHub variable.")
parsed = urllib.parse.urlsplit(base)
if parsed.scheme != "https" or not parsed.netloc or parsed.query or parsed.fragment:
    raise SystemExit("COMFYUI_BASE_URL must be a clean HTTPS base URL. Do not expose an unauthenticated server.")

headers = {"Accept": "application/json", "User-Agent": "DahbakFactory-ComfyUI-HealthCheck/1.0"}
if token:
    headers["Authorization"] = f"Bearer {token}"

def get_json(path):
    request = urllib.request.Request(base + path, headers=headers)
    try:
        with urllib.request.urlopen(request, timeout=25) as response:
            if response.status != 200:
                raise SystemExit(f"{path}: HTTP {response.status}")
            return json.loads(response.read().decode("utf-8"))
    except urllib.error.HTTPError as exc:
        raise SystemExit(f"{path}: HTTP {exc.code}. Check endpoint URL and token.") from exc
    except Exception as exc:
        raise SystemExit(f"{path}: connection failed ({type(exc).__name__}). Check network access and endpoint.") from exc

stats = get_json("/system_stats")
models = get_json("/models")
if not isinstance(stats, dict) or "devices" not in stats:
    raise SystemExit("ComfyUI responded, but /system_stats did not return the expected device information.")
if not isinstance(models, dict):
    raise SystemExit("ComfyUI /models response is not valid.")

print("ComfyUI server reachable over HTTPS.")
print("Device entries:", len(stats.get("devices", [])))
print("Model folders:", ", ".join(sorted(models.keys())))
for folder in ("checkpoints", "diffusion_models", "unet", "text_encoders", "vae"):
    if folder in models:
        print(f"{folder}: {len(models[folder])} available")
print("Health check only: no image generation job was submitted.")
