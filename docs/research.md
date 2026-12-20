# Research

## Concept
Qwen-SVG-style unified code representation: one SVG carrying image, animation (SMIL), text and audio metadata, instead of separate media files. SVG is code, so it is editable, diffable, scalable and version-controllable.

## Gap
AI SVG generators need models/APIs; hand-authoring SMIL+manifest is tedious. NorthSVG is an original stdlib rule-based generator: deterministic, offline, testable, Bangla+English prompts, optional LLM adapter schema.

## Honest limits
Rule-based generation is not an AI image/video/audio model. Animation is SMIL (browser support varies; CSS/JS players may be needed). Audio is tone-sequence metadata + waveform/spectrogram visuals, not synthesized speech/music files. Verify model availability/pricing if using an LLM adapter.
