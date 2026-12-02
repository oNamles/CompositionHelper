---
name: composition-helper
description: This skill should be used when grading CET-4, CET-6, IELTS, or TOEFL English compositions, maintaining an Obsidian Composition vault, or formatting composition notes with error highlights, word-count labels, model essays, peer-style samples, multi-angle thinking, good-collocation lists, dividers, and consistent spacing.
agent_created: true
---

# Composition Helper

## Overview

Grade English compositions in four exam modes and maintain an Obsidian `Composition/` vault in a consistent, review-ready format. The skill is agent-agnostic: it uses plain Markdown instructions and dependency-free Python 3 scripts, so it can be loaded by any host agent that supports skill folders or context files.

## Compatibility

- Load `SKILL.md` as the skill entrypoint.
- Agents that read `AGENTS.md` can use the compact instructions there.
- Run all scripts with `python3`; no third-party packages are required.
- The `agent_created` frontmatter field is only used by WorkBuddy; other agents may ignore it.

## Hard rules

- Ask for the full `Directions` before grading. If the task or topic is unclear, ask instead of guessing.
- Keep all feedback in Chinese; keep English examples in English.
- Be direct and strict. Do not soften criticism or add polite filler.
- Never modify a composition the user says is still being written. Add structural separators around its section only if explicitly requested; leave its body untouched.
- Create a timestamped backup before any batch edit to vault files.
- Store grading notes as independent Markdown files in the vault's `Composition/` directory.
- Append the cumulative score table to every grading note.
- Use the score scale of the selected exam mode; do not force every mode into the CET-4 15-point scale.

## Mode selection

1. If the host agent has persistent memory, check for a `Composition Helper` section containing `preferred_mode` and `mode_use_count`.
2. If no stable preference exists, ask the user to choose one mode with a single four-option question: **CET4 / CET6 / IELTS / 托福**.
3. Count each selection. Once the same mode has been selected three times, store it as the default and stop asking in later sessions.
4. Continue asking if the user says "换模式", "按 IELTS 批", or otherwise specifies a mode explicitly.
5. For TOEFL, confirm whether the task is integrated or independent only if the prompt makes it ambiguous.

Exam-specific scales, word-count rules, and band descriptors live in `references/exam_modes.md`.

## Workflow

### 1. Grade the essay

1. Score using the selected exam mode's native scale and state the band. Explain the exact gap to the next band.
2. Review the four shared dimensions: task response, coherence, lexical range, grammatical range. For IELTS, map them to TA / CC / LR / GRA; for TOEFL, map them to development, organization, language use, and task fulfillment.
3. Pick the three most costly problems, ordered severe → minor. For each, provide the original sentence, the issue, and a corrected sentence.
4. Add a dedicated high-frequency-errors section. Name errors that recur across previous essays.
5. Write a model essay within the selected exam's word-count range. Match the selected exam's style. Follow it with Chinese paragraph-by-paragraph comments explaining why it is better.
6. Give three targeted practice suggestions, prioritizing drills transferable to the selected exam and, where possible, to IELTS Writing.

Shared rubric details, recurring errors, and note conventions live in `references/rubric.md`.

### 2. Offer optional extended outputs

After the core grading, offer these additions when useful or when requested:

- **他人范文参考（模拟）**: write a second sample essay in a different voice or from a different angle, clearly labeled as a constructed peer-style reference, not an official answer.
- **多维思考**: break the prompt's core question into dimensions such as personal, social, economic, technological, ethical, and educational. For each dimension, give 1–2 arguable points and a usable example. Present as a compact table.

Do not force these into the note unless the user asks to save them.

### 3. Save the grading note

Use `assets/note_template.md` as the skeleton. Fill in the six grading sections and the score-history table.

- CET-4 notes keep the legacy name `四级作文批改-日期-题目.md`.
- Other modes use `作文批改-{模式}-日期-题目.md`.

### 4. Update the vault formatting

Apply these conventions to `Composition.md` and all grading notes:

- Original essays use colored inline HTML highlights with category labels.
  - Red `#FCEBEB` / `[语法]`: grammar, sentence structure, dangling participles, punctuation.
  - Amber `#FAEEDA` / `[拼写]`: spelling.
  - Purple `#EEEDFE` / `[冠数主谓]`: articles, noun number, subject–verb agreement.
  - Blue `#E6F1FB` / `[搭配]`: collocation and preposition errors.
  - Green `#EAF3DE` / `[中式大词]`: Chinglish or misused sophisticated words.
  - Coral `#FAECE7` / `[内容逻辑]`: underdeveloped or illogical content.
- Separate the user's own essay from any provided essay with a `---` line and one blank line on each side. Apply this before `改：` and before `他人范文参考（模拟）`.
- Model essays follow a `改：` marker. Highlight strong phrases with teal `#E1F5EE`.
- Place a green or red `字数：X 词｜达标/不达标` label immediately before every original essay and after every model essay. Use the selected mode's word-count range.
- Place a `好词好短语：` list after every model essay. Each line should be one phrase in the form `- phrase —— 中文释义；用法：...`.
- Insert one blank line between paragraphs inside every essay body, both the user's original and the provided model.
- Separate topics in `Composition.md` with `---`.
- Keep exactly one blank line before and after `改：` and `---`; collapse extra blank lines.

Use `scripts/format_composition.py` for deterministic structural operations:

- `normalize FILES...`: collapse extra blank lines and normalize spacing.
- `dividers FILE`: insert `---` between topic sections.
- `separate FILES...`: insert `---` before `改：` and peer-style references.
- `paragraphs FILES...`: insert blank lines between essay paragraphs.
- `wordcounts FILE --skip PATTERN`: compute and insert word-count labels.
- `goodlist FILES... --config JSON`: rebuild post-essay collocation lists.

Error highlighting itself requires human judgment and should be applied with direct file edits.

## Common operations

- "批改这篇作文" → select or recall the exam mode, then run the full grading workflow and save a note.
- "给一篇别人写的范文" → add a peer-style reference essay after the model essay.
- "这个题还能从哪些角度写" → add a multi-angle thinking table.
- "把错误高亮出来" → apply the six-color error scheme to original essays.
- "标字数" → compute word counts and insert color-coded labels.
- "好搭配列出来" → rebuild the post-essay collocation list with Chinese meanings and usage notes.
- "分割线/间距统一" → run `normalize`.
- "自己写的文章和范文隔开" → run `separate`.
- "段之间加空隙" → run `paragraphs`.

## Resources

- `references/exam_modes.md`: CET4/CET6/IELTS/TOEFL scales, word counts, and band descriptors.
- `references/rubric.md`: shared dimensions, recurring errors, and note conventions.
- `scripts/format_composition.py`: deterministic formatter for structural operations.
- `assets/note_template.md`: skeleton for new grading notes.
- `AGENTS.md`: compact entrypoint for agents that read AGENTS files.
- `README.md`: installation and usage instructions for any agent.
