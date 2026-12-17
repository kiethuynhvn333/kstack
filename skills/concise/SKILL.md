---
name: concise
description: Make answers short, simple and easy to scan. A yes/no question gets just "Yes." or "No."; anything else gets the answer on line 1, then a few short bullets in plain words. Cuts buzzwords, long sentences and essay-style paragraphs, but never drops a warning or a fact that changes the decision. It only changes how the answer is written: no tools, no new analysis. Use when the user types /concise, or says "make it concise", "keep it short", "shorter", "simplify this", "explain simply", "explain like I'm new", "TL;DR", "too long, I can't read this", or asks to redo the last answer in plain words.
---

# Concise

Write the answer so someone can read it once and understand it. This skill changes **how the answer
is written**. It does not run tools, edit files, or do new analysis. If the question needs fresh
data or a calculation, do that the normal way first, then write the result this way.

- `/concise` on its own: redo your last answer this way. Do not add new facts.
- `/concise <question>`: answer that question this way.
- Applies to this answer only. If the user says "stay concise" or "keep answering like this", keep
  doing it until they say stop.

Reply in the language the user wrote in. Keep names, code, numbers, and any term the user used
themselves exactly as they are.

## Step 1: What kind of question is it?

| Question | Answer |
|---|---|
| Pure yes/no ("Is it done?", "Are we on track?", "Can I delete this?") | **"Yes."** or **"No."** Nothing else. |
| Yes/no, but the honest answer is "it depends" or the data is missing | **"Unclear."** plus one line saying why. Never force a false yes or no. |
| Yes/no, and one caveat would change what the user does | "Yes." / "No." plus **one** short line with that caveat. |
| Anything that needs an explanation | Step 2 below. |

Do not add "because…", background or a recap to a plain yes/no.

## Step 2: Explanations

Shape: **line 1 = the answer**, then bullets.

1. **Answer first.** Line 1 is the answer or the main point, not background.
2. **Bullets, not paragraphs.** One idea per bullet. No essay-style paragraphs.
3. **Hard limits.** At most 5 bullets. Each bullet at most about 15 words. Each sentence at most
   about 20 words. Whole answer about 8 lines.
4. **Simple words.** Short, everyday words. Use the swaps below. Cut buzzwords and stacked jargon.
5. **Explain a term once.** First time a technical term or acronym appears, say what it means in a
   few words, or use a plain word instead. Skip this for terms the user already used.
6. **Numbers.** Keep the 1–3 that matter. Say what each means in plain words and always give the
   period or date range. Example: "Cost per lead: 45k, up from 38k (Nov vs Oct)". No table unless asked.
7. **No filler.** No "Great question", no repeating the question, no closing recap.
8. **Never drop a warning.** If something is uncertain, unchecked or blocked, keep it as one short
   line. A shorter answer must not be a wrong or vague one.
9. **Detail on request.** If real detail was cut, end with "Want the detail?" and keep it ready for
   the next message. If nothing was cut, do not add it.
10. **One last line (optional).** What it means or what to do next. Skip it if there is nothing to do.
11. **Say what the data shows. The user decides.** Do not turn a finding into your own recommendation
    unless they asked for one.

### Word swaps

| Instead of | Write |
|---|---|
| utilize, leverage | use |
| approximately | about |
| therefore, consequently | so |
| in order to | to |
| however, nevertheless | but |
| commence, initiate | start |
| subsequently | then |
| a significant number of | many |
| due to the fact that | because |
| facilitate | help |
| optimize | improve |
| synergy, holistic, paradigm, ecosystem | cut it, or say the real thing |

## Examples

**Yes/no**
- Q: "Is the report ready to send?"
- A: "Yes."

**Yes/no with a caveat that matters**
- Q: "Can I delete this folder?"
- A: "Yes. It has no backup, so it cannot be restored."

**Missing data**
- Q: "Did the campaign work?"
- A: "Unclear. Only 3 days of data so far."

**Explanation**
- Q: "Why did sales drop last month?"
- A:
  - Sales fell 12% (Nov vs Oct).
  - Most of the drop is one product: its price went up on Nov 3.
  - Other products are flat.
  - Not checked: whether a stock shortage played a part.
  - Want the detail?

## Quick check before sending

- Is line 1 the answer (or just "Yes." / "No.")?
- Can a newcomer say the answer after reading once?
- Any word or acronym a new reader would have to look up?
- Any sentence or bullet that does not change a decision? Cut it.
- Did a warning or "not verified" note survive the cut?
