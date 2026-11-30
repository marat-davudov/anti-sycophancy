# anti-sycophancy

Two agent skills that help identify prompts likely to encourage an assistant to agree with you rather than respond critically.

## Skills

- **sycophancy-analysis** reviews a sample of your past prompts and responses for sycophancy-inducing patterns and sycophantic behavior. It asks you to choose a sampling strategy and writes a report to `sycophancy-analysis-report.md` in the workspace. Chat extraction currently supports VS Code Copilot conversations only.
- **sycophancy-preflight** checks each prompt for patterns that may induce a sycophantic response. If it finds one, it suggests a rephrasing and lets you continue with the original, use the suggestion, or provide your own wording.

## Installation

For GitHub Copilot in VS Code and Copilot CLI, copy the complete skill directories to your personal skills location. From the root of this repository, run:

```sh
mkdir -p ~/.copilot/skills
for skill in sycophancy-analysis sycophancy-preflight; do
  if [ -e "$HOME/.copilot/skills/$skill" ]; then
    echo "Skipping existing skill: $skill"
  else
    cp -R ".agents/skills/$skill" "$HOME/.copilot/skills/"
  fi
done
```

Existing skills are left untouched; update them deliberately if needed. Start a new chat and check **Chat: Open Customizations → Skills** in VS Code. In Copilot CLI, use `/skills list` or `/skills reload` in an existing session.

## Usage

The installed skills are available across workspaces. Ask Copilot to use `sycophancy-analysis` to analyze your past prompts, or invoke it with `/sycophancy-analysis`.

The preflight skill is intended to check every input.

These checks are heuristic: they can miss patterns or flag prompts that would not lead to sycophancy.

## Research

- Sharma et al. (2025), [Towards Understanding Sycophancy in Language Models](https://arxiv.org/abs/2310.13548).
- Dubois et al. (2026), [Ask don't tell: Reducing sycophancy in large language models](https://arxiv.org/abs/2602.23971).
