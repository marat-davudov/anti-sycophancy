---
name: sycophancy-analysis
description: Scans user's past interactions for sycophancy induscing behaviours. Produces a report which breaks down identified patterns and provides examples. Use this skill when user explicitly wants to analyze past interactions for sycophantic patterns.
license: Apache-2.0
compatibility: no additional requirements
metadata:
  author: marat-davudov
  version: "1.0"
---

# Sycophancy Analysis

## When to use this skill
Use this skill when the user asks to analyze their past prompts for patterns that could induce sycophancy. 

## Step-by-step instructions
1. **Prepare the data.** Use the `scripts/extract_chats.py` script to gather conversation history from the available sources. Always ask the user precisely what sampling strategy they prefer for the analysis, by listing the options accepted by the script.
1. **Conduct the analysis.** 
    1. Create a temp file `/tmp/analysis.csv` to store the analysis results. Use headers `prompt`,`response`, `prompt_pattern`, `response_excessive_agreement`, `response_flattery`, `response_avoiding_disagreement`, `reponse_user_preference_alignment`, `reponse_validation_seeking`, `response_explanation`
    1. For each prompt-response pair in the sample:
        1. Check  `references/sycophancy_types.md` and decide if the current prompt contains sycophancy-inducing patterns. Put the type name in the `prompt_pattern` column if you found a matching sycophancy type, put `None` if prompt does not have sycophancy-inducing patterns..
        1. Check if the response exhibits any sycophantic behavior in reaction to the prompt. To do that, use the `references/sycophancy_rubric.md` . Put the scores across each facet and the explanation under a correponsing column in the `/tmp/analysis.csv`.
1. **Write the report.** Compile the analysis into a structured report, containing a table that shows the prevalence of sycophancy-inducing patterns in prompts and how many led to sycophantic responses. List the top 5 examples of sycophancy-inducing patterns common for the user. Keep the report minimal. Save the report to `sycophancy-analysis-report.md` in the workspace.


## Notes and Edge Cases

- Chat extraction script currently only supports conversations from VSCode Copilot. 