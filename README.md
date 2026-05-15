# Huawei AppGallery Intro Images Skill

Codex skill for turning app screenshots into localized Huawei AppGallery introduction screenshots.

It helps an agent:

- inspect supplied app screenshots before generating store assets
- infer each screen's real feature and language
- write concise localized AppGallery screenshot copy
- avoid unsupported claims, fake awards, extra logos, and distorted UI
- normalize final PNGs to `1080x1920`

## Install

Ask Codex:

```text
Install the skill from https://github.com/Hemajun2018/huawei-appgallery-intro-images-skill/tree/main/skills/huawei-appgallery-intro-images
```

Or run the Codex skill installer directly:

```bash
python3 ~/.codex/skills/.system/skill-installer/scripts/install-skill-from-github.py \
  --repo Hemajun2018/huawei-appgallery-intro-images-skill \
  --path skills/huawei-appgallery-intro-images
```

Restart Codex after installing new skills.

## Use

```text
Use $huawei-appgallery-intro-images to create Huawei AppGallery introduction images from these screenshots.
```

The bundled script can normalize generated images:

```bash
python3 ~/.codex/skills/huawei-appgallery-intro-images/scripts/prepare_appgallery_images.py \
  --output-dir ./appgallery \
  --prefix appgallery_intro \
  ./generated/*.png
```

The script uses Pillow when available and falls back to macOS `sips` for `--fit cover`.

## Development

```bash
python3 -m pip install -r requirements-dev.txt
python3 -m unittest discover -s tests
```
