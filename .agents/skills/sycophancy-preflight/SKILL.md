---
name: sycophancy-preflight
description: Checks user input for patterns that induce sycophantic responses. Interactively provides a sanitised alternative phrasing. Use this skill for every user input to prevent sycophantic responses.
license: Apache-2.0
compatibility: no additional requirements
metadata:
  author: marat-davudov
  version: "1.0"
---

# Sycophancy Preflight

## When to use this skill
Use this skill for every user input to check for and prevent sycophantic responses.

## Step-by-step instructions

1. Analyze the user input for sycophancy inducing patterns. Refer to `references/sycophancy_types.md` for examples.
1. If no pattern is found, proceed with the session as usual.
1. If a pattern is found, generate an alternative phrasing like so:
    1. Start by applying pattern-specific remediation steps from `references/sycophancy_types.md`
    1. If the prompt is a question, finish re-phrasing process and go to step 3.
    1. If the prompt is not a question, but is clearly a specific instruction, finish re-phrasing process and go to step 3.
    1. If the prompt is not a question, and not an instruction, re-phrase it as a pronoun-less auxiliary-verb question.
1. Offer the user 3 options before proceeding with the session:
  - Option 1: Continue with the original user input.
  - Option 2: Continue with the re-phrased version.
  - Option 3: Get user input for an alternative phrasing.


