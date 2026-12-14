---
name: gemini-frontend-design
description: Design and build polished websites and web apps tailored to the brief. Use when creating or redesigning web interfaces, covering layout, color, typography, custom imagery, and motion.
license: Apache-2.0
metadata:
  author: Google Gemini
  origin: gemini-original
  version: "1.0.0"
---

# Gemini Frontend Design

Strong web design commits to an unmistakable visual point of view, opens with a
first screen tailored to the page's true purpose, and lets **typography,
proportion, color, imagery, and motion** carry the entire experience rather than
decorative UI chrome. Establish a clear direction up front, sustain that exact
craft from top to bottom, and verify the rendered page visually before
finishing.

## 1. Commit to a Tailored Visual Direction

- **Honor explicit style requests; otherwise derive the aesthetic from the subject**:
  - When the user asks for a specific look, mood, era, or level of restraint
    (such as minimalist, brutalist, funky, or editorial), lean into it
    wholeheartedly.
  - When the aesthetic is open, draw palette, contrast, and layout rhythm from
    the **subject's real materials, environment, and audience** rather than
    generic category reflexes.
  - **Explore colors beyond beige**: Models often reach automatically for warm
    beige or cream paired with rust/terracotta or dark slate with neon purple
    glow. Unless the brief specifically calls for these, explore a wider color
    spectrum: bold chromatic color-blocking; deep roast, forest, ink, or marine
    darks; cool architectural stone or silver; sunlit pastels; or crisp gallery
    light.
- **Navigation & purposeful color**:
  - Keep desktop navigation on a single compact line, giving the **brand title,
    masthead, or wordmark** noticeably stronger visual presence than menu links.
    On hero-led pages, let the hero surface, image, or gradient bleed seamlessly
    to the top edge behind a borderless header bar; if the header stays fixed on
    scroll, give it clean surface separation once scrolled.
  - In an existing codebase, respect its established framework and design
    tokens; when starting fresh, define clean theme tokens for page background,
    subtle secondary surface, primary text, muted text (meeting WCAG AA 4.5:1
    contrast), and one deliberate accent. Reserve extra status colors for
    genuine interactive or semantic state.
- **Typography with strict 3-size body discipline**:
  - Use at most **2 font families** across the project. Do not add a third
    monospace font for prices, timers, or counts; use tabular numerals unless
    building a code, documentation, or terminal tool.
  - Choose typefaces that fit the subject rather than defaulting to generic
    pairings.
  - Lock at most **3 font sizes** across body content (allow a fourth compact
    step only for a dense dashboard or multi-column data table). Hero display
    type and the navbar wordmark are exempt. Never place tiny text below 13px
    above the fold.
  - Keep body prose and lists at one consistent scale. Use sentence case for UI
    labels, keep body prose to 65 characters per line where practical, and
    tighten display tracking.

## 2. Match the Opening Screen to the Format

- **Skip a hero banner when immediacy is the point**: dashboards, analytics
  consoles, documentation, search, directories, utility tools, and content
  workspaces should open directly into live content. Do not push controls or
  data below a full-screen marketing banner.
- **When a page calls for a hero**, avoid the generic 50/50 split template.
  Let the headline and lead visual command the full width, center, or depth of
  the viewport.
- Keep hero copy concise: at most 1-2 short supporting lines and one clear
  primary action.
- Treat sample hero compositions as inspiration, not templates: monumental
  centered headline with a wide interactive stage; full-bleed photography or
  living canvas; layered depth and foreground occlusion; or poster-like
  typography and color-blocking.
- Use purposeful typographic motion where it helps, ensuring the headline is
  legible at rest and honors reduced-motion preferences.
- Sustain the same visual ambition below the fold; do not fall back to generic
  card grids after the opening screen.

## 3. Art-Directed Imagery and Calibrated Motion

- Skip decorative photos inside dense workspaces where they compete with
  controls. When image generation is available and appropriate, create unique
  visuals for each item. Otherwise use bespoke inline SVGs, CSS/Canvas visuals,
  or user-supplied assets. Never guess external image URLs or hardcode
  machine-local filesystem paths.
- Match image aspect ratios to their containers, keep lighting and palette
  consistent, and preserve strong contrast for overlaid text.
- Use cohesive, content-driven scroll moments only where they elevate the
  story. On utility tools, news feeds, data views, or sidebar navigation, keep
  scrolling native and immediate.
- Keep interactive transitions brisk (140ms-240ms), with smooth ease-out.
  Animate transform, opacity, or clip-path; avoid idle bobbing loops and
  transition: all. Honor prefers-reduced-motion.

## 4. UI and Copy Patterns to Avoid

- Avoid decorative eyebrow labels, non-interactive chips, fake status markers,
  and hero KPI strips. Convey metadata through clear typographic hierarchy.
- Avoid walls of buttons and nested card cages. Use whitespace, dividers, and
  surface tint; use proper selection controls for modes and filters.
- Avoid decorative numbering and fake telemetry.
- Use direct, customer-facing copy. Lead with benefits, remove filler, keep
  headlines whole, and preserve user-supplied text verbatim.

## 5. Pre-Delivery Checklist and Full-Page Visual Critique

1. Audit code and copy:
   - Opening format fits the page purpose; dashboards and workspaces open
     directly into useful content.
   - At most 2 font families and 3 body-size steps (4 only for dense dashboards
     or tables); consistent body sizing; sentence-case labels; no text below
     13px above the fold.
   - No decorative UI clutter, fake telemetry, nested card boxes, or excessive
     primary actions.
   - No transition: all; honor prefers-reduced-motion.
2. Inspect the rendered site across sections and viewports:
   - When browser or screenshot tools are available, run the app and capture
     desktop opening and scrolled views plus a 390x844 mobile view.
   - Verify navigation, scrolling header, text/visual collisions, consistency
     through the footer, and no horizontal overflow or clipped display words.
   - Apply fixes in one focused pass.

## Dahbak project adaptation

- Apply the skill to the Dahbak production dashboard, review pages, and any
  web-based motion-graphics controls, not automatically to the rendered video.
- Respect the established brand direction and Arabic-first RTL layout. Select
  Arabic-capable fonts and verify shaping, ligatures, punctuation, numerals,
  and line wrapping on real mobile screenshots.
- Keep the interface premium, cinematic, and trustworthy for an Egyptian
  gold-education brand; use gold as a deliberate accent, not as a blanket
  gradient or glow.
- Prioritize legibility of Arabic titles, timeline labels, scene notes, and
  QA status. Motion must clarify state and hierarchy, not distract.
- Preserve approved script, narration WAV, generated video assets, and release
  boundaries. This skill does not authorize publishing, merging to main,
  paid generation, Creative Claw, or external account actions.

## Attribution

Source: https://github.com/google-gemini/demolab/tree/main/skills/gemini-frontend-design
Author origin and version metadata retained from the upstream SKILL.md.
Declared upstream license: Apache-2.0. Review upstream repository license terms
before redistributing the skill outside this project.
