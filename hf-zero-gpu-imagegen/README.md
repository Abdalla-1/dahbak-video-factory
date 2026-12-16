---
title: Dahbak Gold Image Generator
emoji: 🪙
colorFrom: yellow
colorTo: gray
sdk: gradio
sdk_version: 5.49.1
app_file: app.py
pinned: false
---

# Dahbak Gold Image Generator

Private-use API for the Dahbak visual asset pipeline, built for Hugging Face ZeroGPU.

- Model: `segmind/SSD-1B` (Apache-2.0 model card).
- Output: portrait gold still-life images, 768×1344.
- API endpoint: `/generate`.
- Requires a shared secret `DAHBAK_API_KEY`; do not leave the Space unprotected.
- Select **ZeroGPU** hardware in Space settings. Free ZeroGPU quota is limited and shared by account.

The model is loaded on CPU at app startup and moved to the allocated GPU only during generation.
