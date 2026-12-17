# concise

Short, plain answers. Type `/concise` in your AI tool and the answer comes back shorter and easier to read.

- A yes/no question gets just **"Yes."** or **"No."**
- Anything else: **the answer on line 1, then a few short bullets in simple words.**
- It never drops a warning or a fact that changes your decision.

It works on its own. No link, no setup, no other tools.

## Install (about 1 minute)

1. Download **`concise-skill.zip`** from this folder (on GitHub: click the file, then the download icon).
2. Add it to your AI tool:

| Tool | How |
|---|---|
| **Claude** (claude.ai, desktop app) | Settings → Skills (or Capabilities → Skills) → upload the zip. |
| **Claude Code** | Unzip, then put the `concise` folder in `~/.claude/skills/` (all projects) or `.claude/skills/` (one project). |
| **Gemini** | Unzip. Customize → Skills → Create → Upload, choose the unzipped `concise` folder (the one with `SKILL.md` inside). |
| **ChatGPT, or any tool without skills** | Open `custom-instructions.txt`, copy the text, and paste it into Settings → Personalization → Custom instructions. The same rules then apply to every answer, with no `/concise` needed. |

Menu names change from time to time. If you can't find the exact button, search your tool's settings for "Skills".

## Use it

| You type | You get |
|---|---|
| `/concise` | Your last answer, redone short and plain. |
| `/concise Is the report ready?` | "Yes." |
| "Explain this simply" / "keep it short" / "TL;DR" | Same thing, no slash needed. |
| "Stay concise" | Every answer stays this way until you say stop. |

## Check it works

Ask: "Is the sky blue? /concise". You should get only "Yes."
Then paste a long answer and type `/concise`. You should get a first-line answer plus at most 5 short bullets.

## For maintainers

After editing `SKILL.md`, run `bash skills/concise/make_zip.sh` to rebuild `concise-skill.zip`.
`custom-instructions.txt` is the same rules in under 1,500 characters; keep the two in step by hand.
