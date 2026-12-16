# Dahbak agent instructions: reusable visual assets

Before requesting or generating any image for a Short:

1. Search the shared library first:
   `python scripts/search_image_library.py "<scene description>"`
2. Use only assets with `status: approved` for production. A candidate is not approved.
3. If no relevant approved match exists, search the licensed Commons candidate workflow or generate a new image using the configured provider:
   - Hugging Face ZeroGPU workflow: **Generate Dahbak images with Hugging Face ZeroGPU**
   - ComfyUI workflow: **Generate Dahbak scene images with ComfyUI**
4. Generated images are automatically persisted to `assets/image-library/candidates/<short_id>/` and indexed as candidates. Never change their status automatically.
5. Ask for visual review before promoting any candidate to `approved`. Reject irrelevant, unrealistic, distorted, low-resolution, watermarked, text-heavy or duplicate images.
6. Every image must match the exact spoken scene. Do not reuse an image just because it contains the word "gold".
7. Global exclusions: people, faces, hands, body parts, worn jewelry, baked-in text, logos and watermarks.
8. Preserve provenance. For sourced photos, retain source page, creator, exact license and attribution. For AI images, retain provider, model and generation manifest; verify the model license before commercial use.
9. Prefer approved reusable assets over generating duplicates. Never publish or render with unapproved images.
