# Dahbak Video Factory

A free-first production workspace for the Dahbak YouTube channel.

## Goals
- Prepare researched Arabic Shorts scripts and publishing metadata.
- Keep production assets and automation workflows organized.
- Prefer free and openly licensed tools; never spend paid credits without explicit approval.
- Never publish or schedule public content without reviewing the exact final video and metadata.

## Daily content plan
Target: 5 Shorts per day (Egypt time): 10:00, 13:00, 16:00, 19:00, 22:00.

## Production workflow
The repository includes a GitHub Actions workflow named **Render YouTube Short**. It assembles a 9:16 MP4 from a timed Arabic caption script, an approved voice track, and an optional licensed background clip. The finished MP4 is stored as a workflow artifact for seven days.

See content/shorts/README.md for the input format. Rendering requires a voice.mp3 file for the selected Short folder. The demo folder is a template only and is not a finished video.

## Editorial checklist
For every Short, prepare:
1. A strong first-two-seconds hook.
2. A clear, accurate Arabic script.
3. Scene-by-scene visual directions and on-screen text.
4. Title, description, hashtags, and pinned comment.
5. Source links for changing facts, prices, and claims.

## Safety and publishing rules
- Do not invent facts, prices, sources, or production status.
- Verify changing claims against current reliable sources.
- Use only assets with suitable reuse licenses and keep attribution/source records.
- Do not commit secrets, tokens, or personal data.
- A prepared plan is not a rendered, uploaded, scheduled, or published video.
