---
name: rednote
description: Convert inline text or a markdown file into a Rednote (小红书) carousel post — saves to an organized folder, renders image cards, and posts via MCP.
argument-hint: ["text to post" | path/to/article.md]

---

# 小红书图文 Workflow

Convert `$ARGUMENTS` into a styled Rednote carousel post. Follow every step in order.

---

## Step 0 — Prepare the Post Folder

**Detect input mode:**

- If `$ARGUMENTS` ends with `.md` AND the file exists → **File mode**: read from that file. Set `POST_DIR` to a sibling folder next to the markdown file named `rednote_output/`.
- Otherwise → **Text mode**: the argument is the raw content to post.

**For Text mode only:**

1. Get today's date+time: run `date +"%Y-%m-%d_%H%M%S"` to get a timestamp like `2026-03-25_143022`.
2. Set `POST_DIR` = `D:/claude/rednote_posts/<timestamp>/`
3. Create the folder: `mkdir -p "$POST_DIR"`
4. Save the raw text as `"$POST_DIR/content.md"` using the Write tool.

All output (slides.json, rendered images, caption.txt) will go inside `POST_DIR`.

---

## Step 1 — Read the Content

- **File mode**: Read the markdown file at `$ARGUMENTS`.
- **Text mode**: The content is already saved at `"$POST_DIR/content.md"` — read it.

Understand the full content, main argument, key insights, and tone.

---

## Step 2 — Rewrite for Rednote

Rewrite the content following these rules:

### Language Rules (bilingual)

- **Chinese** for narrative sentences and descriptions
- **English** for fixed terminology: AI, model, workflow, prompt, API, MCP, agent, dataset, fine-tune, benchmark, etc.
- Mix naturally — e.g. "这个 workflow 真的改变了我处理数据的方式"
- Never translate technical terms into Chinese equivalents

### Title Rules

- Max 20 characters
- Must create curiosity, contrast, or urgency
- Patterns that work: "我差点X，只因Y" / "为什么X反而Y" / "X个让我后悔没早知道的Y"
- Add 1–2 relevant emojis at the end

### Content Rules

- Tone: conversational, first-person, relatable — like texting a smart friend
- Hook in the first sentence — never start with background or definitions
- Highlight counterintuitive or surprising points
- Short sentences. Max 40 characters per sentence before a break.
- Use `**bold**` for key terms, tool names, or emphasis — the renderer converts it to bold text
- Use 👉 / ✅ / ⚠️ / 💡 sparingly to emphasize key points (max 1 per slide)
- **Do NOT use interaction-bait phrases** like "你平时会怎么做？" / "你有没有遇到过这种情况？" / "欢迎评论区分享" — they are filler. Every sentence must carry information or insight.
- Focus on delivering practical, dense knowledge. Readers should finish each slide having learned something concrete, not feeling prompted to engage.

### Caption (for post description)

- 150–300 characters
- Restate the hook and tease the key insight — make the value obvious upfront
- End with a strong factual statement or a sharp observation, NOT a question or engagement bait
- Include 5–8 hashtags at the end: #小红书话题 format

---

## Step 3 — Design the Slide Sequence

**Each slide has one job:**

- **Cover** → attract clicks
- **Inner slides (2 to N-1)** → make the content easy to understand
- **Last slide** → give save value (readers should want to screenshot it)

**Before designing each slide, ask:**

1. Is this slide meant to attract, explain, or summarize?
2. Can the viewer understand the key point within 3 seconds?
3. Would showing actual code make this clearer than describing it?
4. Does an image or diagram exist that explains this better than words?
5. Could this slide be merged with the next one and still stay readable?

**One dominant takeaway per slide**, but tightly related points, examples, or code may stay on the same slide if readability remains high. **Prefer fewer, fuller slides over many sparse ones.**

**All inner slides should feel full, balanced, and mobile-readable**, with minimal dead space. If a slide would be more than 30% blank, combine it with the next related point or add a `tip` callout.

**Layout:**

- Cover: center-aligned
- All other slides: left-aligned

**Constraints per slide:**

- Title: max 2 lines
- Each paragraph of body text: aim for 2–4 lines; avoid single-line orphans
- Information levels: max 3 (e.g., heading → sub-point → detail)
- Focal point: exactly one most eye-catching element per slide
- Spacing: wide gaps between modules; elements within a module sit close together

**Writing rules:**

- If something can be shown as a list, do not write it as a paragraph
- If something can be explained with an example, do not leave it abstract
- If the content includes code (a command, config, script, prompt template, etc.), use a `code` slide — do not paste code into a `content` body
- If an image file is referenced or a diagram would communicate the idea faster than text, use an `image` slide
- If the content has sequential instructions or a multi-step process, consolidate them into a single `steps` slide instead of spreading across multiple slides
- Remove all unnecessary words — the slide should still make sense without them

**Content-type rules:**

- AI-related content: explain the use case first; show the actual code or prompt when it adds clarity
- Travel-related content: explain the decision-making value first
- Technical tutorials: consolidate related steps onto one `steps` slide instead of multiple separate slides
- When a slide would be sparse, add a `tip` block or merge with adjacent content

**Last slide must deliver save value.** Use a checklist, key takeaways list, or quick-reference summary.

| Slide    | Type                                       | Purpose                                             |
| -------- | ------------------------------------------ | --------------------------------------------------- |
| 1        | `cover`                                    | Attract clicks — hook title + subtitle              |
| 2–(N-1)  | `content`, `bullets`, `code`, `image`, `steps`, or `tip` | Explain — one dominant takeaway each  |
| Optional | `quote`                                    | One shareable highlight line, only if truly warranted |
| Last     | `ending`                                   | Save value — summary + CTA only (no hashtags in image) |

Do NOT use `section` dividers — they waste an entire slide.

**Slide type guide:**

- `cover` — first slide, title card, center-aligned
- `content` — prose/mixed text; heading + body paragraphs, left-aligned
- `bullets` — 2-column list grid; use for 4+ enumerable items (principles, steps, tools, tips)
- `code` — dark-background code block; use whenever actual code, commands, configs, or prompts appear; supports `language` badge
- `image` — full-slide image from a local file path; use when a diagram, screenshot, or chart communicates better than text
- `steps` — numbered step sequence; use for sequential instructions, workflows, or multi-step processes; consolidates what would otherwise be multiple sparse slides
- `tip` — colored callout card; variants: `tip` (blue), `warning` (amber), `note` (green); use to highlight important asides or fill dead space
- `quote` — one shareable highlight line; use at most once, only if truly warranted
- `ending` — last slide always; delivers save value via checklist or quick-reference + CTA. No hashtags in the image — those go in caption only.

---

## Step 4 — Write slides.json

Write `slides.json` inside `POST_DIR`.

Use this exact schema:

```json
{
  "slides": [
    {
      "type": "cover",
      "title": "标题最多20字 ✨",
      "subtitle": "一句话 hook，吊住读者胃口",
      "source": "来源 / 作者",
      "reading_time": "全文约 800 字 | 阅读需 3 分钟"
    },
    {
      "type": "content",
      "heading": "可选小标题",
      "body": "正文内容，段落之间用 \\n\\n 分隔。\n可以在段落内换行。\n\n第二段内容在这里。"
    },
    {
      "type": "bullets",
      "heading": "可选小标题",
      "items": ["条目一", "条目二", "条目三", "两列排版"]
    },
    {
      "type": "code",
      "heading": "可选小标题",
      "language": "python",
      "code": "def hello():\n    print('Hello, world!')",
      "caption": "可选：这段代码在做什么（一句话说明）"
    },
    {
      "type": "image",
      "heading": "可选小标题",
      "image_path": "C:/absolute/path/to/image.png",
      "caption": "可选：图片说明文字"
    },
    {
      "type": "steps",
      "heading": "可选小标题",
      "steps": [
        {"title": "步骤标题", "body": "可选说明文字"},
        {"title": "步骤标题", "body": "可选说明文字"},
        {"title": "步骤标题"}
      ]
    },
    {
      "type": "tip",
      "heading": "可选小标题",
      "variant": "tip",
      "icon": "💡",
      "body": "提示或注意事项的正文内容"
    },
    {
      "type": "quote",
      "text": "这句话要让人想截图分享",
      "author": "可选来源",
      "context": "可选：这句话的背景说明（小字显示在黄框上方）"
    },
    {
      "type": "ending",
      "summary": "总结全文核心收获，可以写多句话，把所有要点都提炼进来。",
      "cta": "关注我，持续更新 AI 干货 ✨",
      "hashtags": ["#AI工具", "#workflow", "#效率提升", "#小红书"]
    }
  ],
  "caption": "帖子正文描述（150-300字）+ hashtags"
}
```

Rules:

- `body`: use `\n` for line breaks; aim for 2–4 lines per paragraph; separate paragraphs with `\n\n`
- `bullets` > `content` for any list of 4+ items — the 2-column layout is faster to scan
- `code.code`: use `\n` for line breaks; preserve indentation exactly; do not HTML-escape — the renderer handles that
- `code.language`: use lowercase language names: `python`, `bash`, `json`, `yaml`, `javascript`, `typescript`, `sql`, etc.
- `image.image_path`: must be an absolute path to an existing image file (png, jpg, webp, gif, svg)
- `steps.steps`: each step has `title` (required) and `body` (optional); use for 2–6 sequential steps
- `tip.variant`: `tip` (blue), `warning` (amber), or `note` (green); defaults to `tip`
- `tip.icon`: emoji icon displayed beside the callout text
- `summary` in ending: write as much as needed to capture all key takeaways; make it worth saving
- Always end with exactly one `ending` slide

### JSON Writing Rules

- Use `**text**` for bold emphasis in `body`, `items`, and `summary` — the renderer converts it to `<strong>` tags
- `body`: use `\n` for line breaks; separate paragraphs with `\n\n`
- Keep `body` concise and scannable; do **not** write dense essay-style blocks
- For `bullets`, prefer **4–10 items**
- `ending.summary` should capture the most useful takeaways in a condensed, save-worthy form
- Always end with **exactly one** `ending` slide
- Do **NOT** place hashtags inside slides; keep hashtags in the `caption` only
- `ending.hashtags` is metadata for caption generation — it is **not** rendered into the image

------

## Step 5 — Render Slides

Run the renderer, outputting slides into `POST_DIR/slides/`:

```
py -3.11 "C:/Users/think/.claude/skills/rednote/render_slides.py" "$POST_DIR/slides.json" "$POST_DIR/slides/"
```

**Aspect ratio:** Add `--size` to change dimensions:
- `--size 3:4` — 1080×1440 (default, standard carousel)
- `--size 4:5` — 1080×1350 (feed-optimized)
- `--size 9:16` — 1080×1920 (full-screen / story format)

Example: `py -3.11 "C:/Users/think/.claude/skills/rednote/render_slides.py" "$POST_DIR/slides.json" "$POST_DIR/slides/" --size 9:16`

Wait for the script to finish. It will print each slide as it renders. Check for errors.

After rendering, the post folder will look like:

```
POST_DIR/
  content.md
  slides.json
  slides/
    slide_01.png
    slide_02.png
    ...
    caption.txt
```

------

## Step 6 — Post to Rednote

Use the `xiaohongshu-mcp` tool to post:

- Images: all `slide_XX.png` files from `POST_DIR/slides/`, in order
- Title: the title from the cover slide
- Content/description: contents of `POST_DIR/slides/caption.txt`

If the MCP is not connected, tell the user:

- the full `POST_DIR`
- all generated slide image paths
- the full caption text for manual posting

------

## Error Handling

- If `$ARGUMENTS` is empty: ask the user to provide text or a file path, then stop
- If file mode is detected but the file does not exist: tell the user and stop
- If `py -3.11` fails: show the error output and suggest `pip install playwright` and `playwright install chromium`
- If an `image` slide fails to load its file: the renderer will show an error message on the slide; fix the `image_path` and re-render
- If MCP posting fails: save everything locally, show the user `POST_DIR`, and display the caption
