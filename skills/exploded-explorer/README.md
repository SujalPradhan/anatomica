# exploded-explorer

A skill that turns a request like "a car, all the way down" or "a jet engine, broken down" into a single-file interactive 3D app. Students can explode the model, peel its layers, drag parts out, and go inside a part to reach the next level down.

## Files

- `SKILL.md`: the instructions.
- `template.html`: the viewer. The model only fills in the subject data block.
- `PASTE.md`: SKILL.md and template.html combined into one file, for chat tools.
- `make-paste.sh`: rebuilds PASTE.md after you edit either source file.

## Use it in

- **Claude Code**: copy this folder to `~/.claude/skills/exploded-explorer/` (or `.claude/skills/` in a project), then ask "build an exploded explorer of a car, all the way down".
- **Claude.ai**: zip this folder and upload it as a custom skill in settings, or paste PASTE.md into the chat.
- **Gemini, Google AI Studio, ChatGPT**: paste PASTE.md as the system instructions (in AI Studio, Gems or a custom GPT) or as the first message, then name a subject. Save the returned HTML as `index.html` and open it.

The result runs from any static host and loads three.js from a CDN.
