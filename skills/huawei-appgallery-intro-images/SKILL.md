---
name: huawei-appgallery-intro-images
description: Use when preparing Huawei AppGallery app listing introduction screenshots from supplied app screenshots, UI captures, or generated visuals; especially when outputs must be localized, policy-safe, and normalized to 1080x1920 PNG assets.
---

# Huawei AppGallery Intro Images

## Purpose

Turn real app screenshots into polished Huawei AppGallery introduction screenshots. Default output: 3-5 vertical PNG images, `1080x1920`, 9:16, suitable for AppGallery listing upload.

## Required Inputs

- At least one app screenshot, UI capture, or generated UI reference.
- If no listing language is specified, infer it from visible UI text.
- If no output directory is specified, save assets beside the source screenshots or in the current project.
- Ask only when the app identity, screenshot source, or requested language is impossible to infer safely.

## Workflow

1. Inspect each source image before generating anything.
   - Identify the page purpose: onboarding, timer, task list, break, reports, settings, profile, paywall, etc.
   - Extract only features actually shown by the screenshot or already known from app context.
   - Record visible language, dominant colors, product tone, key UI elements, and any text that must stay accurate.

2. Plan the set.
   - Prefer one introduction image per supplied screenshot unless the user asks for a different count.
   - Sequence by user value: core action first, then supporting flows, then stats/settings.
   - Keep style consistent across the set: background treatment, typography weight, spacing, and feature chips.
   - Use the screenshot language for copy unless the user requests a unified listing language.
   - Localize naturally. Use the app's market name; do not mechanically translate names such as Chinese app titles.

3. Generate or edit each final image.
   - Use a `1080x1920 portrait Huawei AppGallery introduction screenshot` canvas.
   - Preserve the product UI as the central visual and keep it accurate.
   - Add only a concise headline, optional support line, and optional small feature chips.
   - Keep text away from the product UI, safe areas, and crop edges.
   - Require crisp spelling, no watermarks, no extra logos, no fake awards, and no unsupported claims.

4. Normalize and verify outputs.
   - Locate generated PNGs, usually under `~/.codex/generated_images/...`.
   - Run `scripts/prepare_appgallery_images.py` to produce exact `1080x1920` PNGs.
   - Check dimensions, file size, spelling, UI distortion, and whether the page meaning is still clear.
   - Regenerate or revise any image with misspelled text, hallucinated features, distorted UI, or unsafe copy.

## Prompt Pattern

Use this structure for each `image_gen` prompt:

```text
Create a polished 1080x1920 portrait Huawei AppGallery introduction image using the attached [page name] screenshot as the product UI reference. Preserve the real UI accurately as the central visual: [key UI elements]. Use a [visual style] background consistent with the app identity. Add localized [language] marketing text only:
Headline: "[short headline]"
Supporting line: "[short supporting line]"
Optional chips: "[chip 1]", "[chip 2]", "[chip 3]"
Keep text crisp, correctly spelled, professional, and not overlapping the UI. No watermarks, no extra logos, no unsupported features. Final image should feel like an app store screenshot and be suitable for Huawei AppGallery vertical screenshots.
```

## Output Requirements

- Vertical screenshots: 1080x1920 PNG unless the user requests otherwise.
- Upload count: usually 3-5 application introduction screenshots.
- Keep each PNG under 5 MB when practical.
- Avoid HTML-like text, excessive copy, QR codes, fake awards, competitor names, or policy-sensitive claims.
- Use the same app icon/brand identity as the app package and market listing.
- For Arabic or other RTL listings, request native-direction text; mirror the UI only when the screenshot already uses RTL or the user explicitly asks.

## Script

Normalize generated files:

```bash
python3 ~/.codex/skills/huawei-appgallery-intro-images/scripts/prepare_appgallery_images.py \
  --output-dir . \
  --prefix appgallery_intro \
  ~/.codex/generated_images/<run-id>/*.png
```

The script uses Pillow when available, with macOS `sips` as a fallback. It defaults to `--fit cover` (resize and center-crop). Use `--fit contain --background '#FFFFFF'` when preserving every pixel is more important than filling the frame.

## Final Response

Report:

- saved file paths
- image dimensions
- whether files are under 5 MB
- any screenshots that may need regeneration because text is misspelled, UI is distorted, or the page meaning is unclear
