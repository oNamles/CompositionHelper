# Composition Helper

An agent-agnostic skill for grading English compositions and maintaining an Obsidian Markdown vault.

It supports four exam modes:

- CET-4 (15-point scale, 120–180 words)
- CET-6 (15-point scale, 150–200 words)
- IELTS (9-band scale, Task 1 / Task 2 rules)
- TOEFL iBT (0–30 scale, integrated / independent)

## What it does

- Grades essays with exam-specific scoring bands.
- Reviews task response, coherence, lexical range, and grammatical range.
- Lists the three most costly problems with corrections.
- Tracks recurring errors across essays.
- Writes model essays and optional peer-style references.
- Provides multi-angle brainstorming for the prompt.
- Generates Obsidian-ready notes with colored error highlights, word-count labels, good-collocation lists, dividers, and consistent spacing.

## Install

Copy this folder into the skill directory used by your agent, for example:

- WorkBuddy: `~/.workbuddy/skills/composition-helper/`
- Claude Code: `~/.claude/skills/composition-helper/`
- Cursor: `.cursor/skills/composition-helper/`
- Other agents: place the folder anywhere the agent can read, or load `SKILL.md` as context.

Agents that read `AGENTS.md` can use that as the compact entrypoint. The `agent_created` field in `SKILL.md` is only meaningful to WorkBuddy; other agents may ignore it.

No third-party Python packages are required. Use Python 3 for the bundled scripts.

## File structure

```text
composition-helper/
├── SKILL.md
├── AGENTS.md
├── README.md
├── LICENSE
├── references/
│   ├── exam_modes.md
│   └── rubric.md
├── scripts/
│   └── format_composition.py
└── assets/
    └── note_template.md
```

## Formatting commands

Run from the skill root:

```bash
python3 scripts/format_composition.py normalize FILES...
python3 scripts/format_composition.py dividers FILE
python3 scripts/format_composition.py separate FILES...
python3 scripts/format_composition.py paragraphs FILES...
python3 scripts/format_composition.py wordcounts FILE --skip PATTERN
python3 scripts/format_composition.py goodlist FILES... --config collocations.json
```

- `normalize`: collapse extra blank lines and standardize spacing around `改：` and `---`.
- `dividers`: insert `---` between topic sections in `Composition.md`.
- `separate`: insert `---` before `改：` and peer-style references.
- `paragraphs`: insert blank lines between paragraphs inside essay bodies.
- `wordcounts`: compute and insert word-count labels.
- `goodlist`: rebuild collocation lists from a JSON config.

## Usage

Typical prompts:

- "批改这篇作文"
- "按 IELTS 模式批改"
- "给一篇别人写的范文"
- "这个题还能从哪些角度写"
- "标字数 / 把错误高亮出来 / 段之间加空隙"

The agent asks for the full Directions and exam mode when needed, then produces structured feedback and saves notes if a vault path is available.

## License

MIT.
