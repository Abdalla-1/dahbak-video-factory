# Dahbak reusable image library

The library is shared across Shorts. The agent should search it before requesting or generating a new image.

## Search
```bash
python scripts/search_image_library.py "سبيكة ذهب"
python scripts/search_image_library.py "gold coins"
python scripts/search_image_library.py "ميزان ذهب" --include-candidates
```

Default search returns **approved** assets only. Add `--include-candidates` only when reviewing possible matches. The search returns the repository-relative image path, license, source page and attribution.

## Asset lifecycle
1. `candidate`: downloaded or generated; not yet visually checked.
2. `approved`: visually reviewed for scene relevance, realism, composition, rights and exclusions; may be reused by future videos.
3. `rejected`: never returned in search results.

Never promote an image automatically. Each asset needs a stable ID, useful Arabic and English tags, a clear description, a repository-relative path, and source/license/attribution metadata. Generated images must say `source: AI-generated` and identify the model/workflow; do not invent a third-party license.

## Current contents
The six Commons photographs from `mosnaeia-hidden-cost` are indexed as candidates only. They are not approved and therefore will not appear in the default search until visually reviewed.

## Image generation provider

The repository includes a protected Hugging Face ZeroGPU Gradio Space template and a GitHub Actions client. Generated outputs are copied to the shared library as candidates, with provider/model/prompt metadata. This path requires the user to create/deploy the Space and configure the repository secrets; it is not live until those steps are completed.
