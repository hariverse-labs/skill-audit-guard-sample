---
name: good-skill
description: Summarizes meeting notes into action items. Use when the user provides meeting notes or a transcript and wants decisions and owners extracted.
license: MIT
---
# Good Skill
## Steps
1. Read the notes carefully and identify every decision that was actually made, as opposed to topics that were only discussed.
2. Extract action items with an owner and a deadline for each one. If the owner is unclear, mark it as UNASSIGNED instead of guessing.
3. List open questions separately so they are not mistaken for decisions.
4. See [the format guide](references/format.md) for the exact output shape, and follow it exactly.
## Output rules
- Never invent a deadline that is not in the notes.
- Quote the original wording for any decision that affects money or contracts.
