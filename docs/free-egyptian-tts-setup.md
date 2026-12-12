# Free Egyptian Arabic voice generation (best-effort)

The GitHub Actions workflow currently uses the Python package `edge-tts` with the Egyptian voices:
- `ar-EG-ShakirNeural` (male)
- `ar-EG-SalmaNeural` (female)

## Setup

No Azure account, API key, or GitHub secret is required. The workflow installs `edge-tts` automatically and generates `voice.mp3` before rendering the Short.

Run **Actions → Render YouTube Short → Run workflow**, and enter a folder name under `content/shorts` (for example, `karat-24-vs-21`).

## Important limitations

- `edge-tts` is an unofficial client for an upstream read-aloud service. It is not an official, guaranteed API and may stop working or change without notice.
- Availability, rate limits, and permitted uses are controlled by the upstream service. Do not assume commercial-use permission or monetization rights. Before publishing monetized content, verify the applicable service terms and voice rights.
- If the upstream service blocks the request, the workflow will fail rather than silently create a video with missing narration.
- The workflow only creates an MP4 artifact in GitHub Actions. It does **not** upload or schedule a YouTube publication.

This workflow does not require Azure secrets. The old Azure script remains in the repository for reference but is no longer used by the workflow.
