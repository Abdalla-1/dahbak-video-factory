import os, hmac, threading
import gradio as gr
import spaces
import torch
from diffusers import StableDiffusionXLPipeline

MODEL_ID = "segmind/SSD-1B"
API_KEY = os.environ.get("DAHBAK_API_KEY", "")
_pipe = None
_lock = threading.Lock()

def load_pipeline():
    global _pipe
    if _pipe is None:
        _pipe = StableDiffusionXLPipeline.from_pretrained(
            MODEL_ID,
            torch_dtype=torch.float16,
            variant="fp16",
            use_safetensors=True,
        )
        _pipe.enable_attention_slicing()
        _pipe.enable_vae_slicing()
    return _pipe

# Load weights during Space startup on CPU, before any GPU quota is consumed.
load_pipeline()

@spaces.GPU(duration=120)
def generate(api_key, prompt, negative_prompt, width, height, steps, seed):
    if not API_KEY or not hmac.compare_digest(str(api_key or ""), API_KEY):
        raise gr.Error("Invalid API key.")
    prompt = str(prompt or "").strip()
    if len(prompt) < 20 or len(prompt) > 1800:
        raise gr.Error("Prompt must contain 20–1800 characters.")
    width, height = int(width), int(height)
    if width not in (640, 768) or height not in (1152, 1344):
        raise gr.Error("Only approved portrait dimensions are allowed.")
    steps = max(8, min(int(steps), 20))
    with _lock:
        pipe = load_pipeline()
        try:
            pipe.to("cuda")
            generator = torch.Generator(device="cuda").manual_seed(int(seed))
            result = pipe(
                prompt=prompt,
                negative_prompt=str(negative_prompt or ""),
                width=width,
                height=height,
                num_inference_steps=steps,
                guidance_scale=7.5,
                generator=generator,
            ).images[0]
            return result
        finally:
            pipe.to("cpu")
            if torch.cuda.is_available():
                torch.cuda.empty_cache()

with gr.Blocks(title="Dahbak Gold Image Generator") as demo:
    gr.Markdown("# Dahbak Gold Image Generator")
    gr.Markdown("Generate one portrait image for the reusable Dahbak asset library.")
    key = gr.Textbox(label="Dahbak API key", type="password")
    prompt = gr.Textbox(label="Positive prompt", lines=5)
    negative = gr.Textbox(label="Negative prompt", lines=3)
    with gr.Row():
        width = gr.Dropdown([640, 768], value=768, label="Width")
        height = gr.Dropdown([1152, 1344], value=1344, label="Height")
        steps = gr.Slider(8, 20, value=15, step=1, label="Steps")
    seed = gr.Number(value=41001, precision=0, label="Seed")
    output = gr.Image(type="pil", label="Generated candidate")
    button = gr.Button("Generate image")
    button.click(
        generate,
        inputs=[key, prompt, negative, width, height, steps, seed],
        outputs=output,
        api_name="generate",
    )

if __name__ == "__main__":
    demo.queue(max_size=2).launch()
