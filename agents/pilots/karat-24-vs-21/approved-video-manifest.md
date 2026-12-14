# Approved video asset — 24K vs 21K

## Status
Approved pilot video registered as the reference visual/audio master for the Dahbak project. This is the exact MP4 downloaded from the recorded GitHub Actions artifact; it has not been re-encoded or edited.

## Source
- Workflow run: [49368418763](https://github.com/Abdalla-1/dahbak-video-factory/actions/runs/49368418763)
- Artifact: `dahbak-short-karat-24-vs-21` (ID `16799025648`)
- Artifact expires: 2026-12-21T19:11:42Z
- Branch / source commit: `main` / `dfe5e0405b95bcb93cf3dfe4a485090785716c44`

## Verified media
- File: `karat-24-vs-21.mp4`
- Container: MP4
- Video: H.264, 1080×1920, 30 fps
- Audio: AAC
- Duration: 43.000 seconds
- Extracted MP4 SHA-256: `eca60fefdac894404c11ba708b6861a9018c70a14b9d9b05418c33e421a3c378`
- GitHub artifact archive digest: `sha256:6ef7e224088a8986bbdfe96dc81b9e8f5ab18640517ae6dcb91b9bed31ec6e02`

## Production guardrails
- Treat this MP4 as the approved master; do not overwrite or silently revise it.
- Keep the approved narration/script unchanged.
- Three.js and Motion Canvas remain experimental enhancement paths; neither replaces this master.
- Before publishing or scheduling, obtain the user's explicit approval.
- The current binary is retained in the GitHub Actions artifact, not committed as a Git repository blob. The artifact expires on the date above; permanent binary storage still needs a durable asset destination.

## QA follow-ups (non-blocking)
Use `preflight-observations.md` for the timestamped visual review leads. Do not alter the master without a separate approval.
