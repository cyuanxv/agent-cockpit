---
type: registry
title: Knowledge Base Registry Example
description: Track local knowledge bases and their write policies.
---

# Knowledge Base Registry

| Key | Path | Type | Purpose | Write Policy |
|---|---|---|---|---|
| personal-kb | `kbs/personal-kb` | static | Personal reusable knowledge | Commit through main workspace |
| project-live-kb | `kbs/project-live-kb` | live | Machine-written project knowledge | Independent git repo |
| team-kb | `kbs/team-kb` | team-live | Shared team knowledge | Commit only from inside that repo |
