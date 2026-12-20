<p align="center"><img src="assets/banner.svg" alt="NorthSVG Studio" width="100%"></p>

# NorthSVG Studio

**Image, animation, text and audio — generated as one editable SVG file.**

[![License: MIT](https://img.shields.io/badge/License-MIT-C9A227.svg)](LICENSE)
[![CI](https://github.com/abusamet/northsvg-studio/actions/workflows/ci.yml/badge.svg)](https://github.com/abusamet/northsvg-studio/actions/workflows/ci.yml)
[![Version](https://img.shields.io/badge/version-0.1.0-0A1F44.svg)](CHANGELOG.md)
[![Python](https://img.shields.io/badge/python-3.11%2B-0A1F44.svg)](pyproject.toml)
[![PRs Welcome](https://img.shields.io/badge/PRs-welcome-C9A227.svg)](CONTRIBUTING.md)

## Why This Exists

Inspired by unified code-representation research (Qwen-SVG style): if image, motion, text and audio live in **one SVG**, the result is editable code — diffable, scalable, version-controllable, and tiny. NorthSVG Studio is an original, offline, rule-based generator for that idea. No model download, no API key, no network.

## Key Features

- 🗣️ **Prompt parser EN + Bangla** — shapes, colours, positions, sizes, animation and music hints (`gold compass center rotate`, `লাল বৃত্ত বামে`)
- 🧩 **Scene DSL / JSON** — explicit scene graph in, deterministic SVG out
- 🎨 **SVG generator** — shapes, gradients, glow filter, typography, navy `#0A1F44` / gold `#C9A227` branding
- 🎬 **SMIL animation timelines** — move / fade / scale / rotate (video-like motion in one file)
- 🔊 **Audio representation** — waveform + spectrogram SVG, WebAudio-ready tone sequence in the embedded manifest
- 📦 **Multimodal bundle** — single SVG with embedded JSON manifest (scene + tones + modalities)
- 🖼️ **Template gallery** — poster, logo, chart, scene
- 💻 **Code export** — SVG, standalone HTML, React component
- 🗜️ **Optimizer/minifier** and 🛡️ **validator** (rejects script / javascript: / event handlers)
- 🤖 **Optional LLM adapter** — env-key only, dry-run schema by default, no network call

## Architecture

<p align="center"><img src="assets/architecture.svg" alt="Architecture" width="100%"></p>

Prompt/DSL → scene graph → SVG + SMIL + audio manifest → validate → optimize → export.

## Quick Start

Not on PyPI. Clone and run with zero dependencies (Python 3.11+):

```bash
git clone https://github.com/abusamet/northsvg-studio.git
cd northsvg-studio
PYTHONPATH=src python3 -m northsvg_studio demo --out out.svg
PYTHONPATH=src python3 -m northsvg_studio generate 'লাল বৃত্ত বামে এবং সোনালি তারা মাঝে, animate, music "ঢাকা"' --out dhaka.svg
PYTHONPATH=src python3 -m northsvg_studio template poster --out poster.svg
PYTHONPATH=src python3 -m northsvg_studio validate out.svg
PYTHONPATH=src python3 -m northsvg_studio export 'gold star center' --format react
```

Library:

```python
from northsvg_studio import bundle_svg, validate_svg, extract_manifest
svg = bundle_svg('gold compass center rotate and red circle left, animate, music "NorthSVG"')
print(validate_svg(svg))          # {'valid': True, ...}
print(extract_manifest(svg)["modalities"])
open("out.svg", "w").write(svg)
```

## Agentic Prompts & Automation

See [`prompts/system_agent.md`](prompts/system_agent.md) and [`prompts/automation_workflow.md`](prompts/automation_workflow.md) for ready-to-use planner prompts.

## Honest Limitations

Rule-based generation is **not** an AI image/video/audio model — output quality is template/scene-graph quality, not diffusion quality. Animation uses SMIL (support varies by viewer). Audio is tone-sequence metadata plus waveform/spectrogram visuals, not a synthesized audio file; a WebAudio player can sonify the manifest tones. The LLM adapter is a dry-run schema unless you wire your own provider call with your own key.

## Roadmap

- CSS-animation export fallback, path/freeform shapes, chart data binding
- WebAudio player page export, GIF/MP4 render bridge (optional tools)
- More Bangla vocabulary and template gallery

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md). Tests: `PYTHONPATH=src python3 -m unittest discover -s tests`

## License

MIT — Copyright (c) 2026 Abu Samet Ibna Haque
