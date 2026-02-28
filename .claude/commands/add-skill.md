---
name: add-skill
description: Create a new SKILL.md with proper frontmatter and structure
---

# /add-skill

Create a new Claude Code skill file. Ask the user for the skill topic.

## Steps

1. Ask the user for:
   - Skill name (kebab-case)
   - One-line description
   - Topic area (what concepts or patterns the skill covers)

2. Create the directory: `.claude/skills/<skill-name>/`

3. Create `.claude/skills/<skill-name>/SKILL.md` with this structure:

```markdown
---
name: <skill-name>
description: <one-line description>
version: "1.0"
---

# <Skill Title>

## Overview
<2-3 sentences explaining what this skill covers and why it matters.>

## Key Concepts
<Core concepts with minimal code examples.>

## Patterns
<Recommended usage patterns as bullet points.>

## Examples
<1-2 complete, runnable code examples.>

## Common Pitfalls
<Bullet list of mistakes to avoid.>
```

4. Verify the file was created correctly.

5. Inform the user the skill is now available and Claude will use it for context when relevant topics come up.
