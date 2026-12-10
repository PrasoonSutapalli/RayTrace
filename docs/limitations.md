---
title: "Limitations and AI features"
description: "What works with no keys, and the optional models behind the dashboard's AI views."
---

The recording itself (every command, its real exit code, file changes and network connections) works with no extra keys. To get the **full experience** of the dashboard (probabilities on Chain of thought, severity ratings, step summaries and plain-English command explanations), configure two models on your own keys.

## Jev (TypeSafe)

[Jev](https://typesafe.ai/blog/introducing-system-one-models-and-jev) is [TypeSafe](https://typesafe.ai)'s decision model. It does not write prose: it assigns calibrated probabilities.

```sh
raytrace key typesafe
```

Jev ranks the likely causes of each tool call in **Chain of thought** (your request, an earlier result, the agent's own plan, or the project's instructions) and gives each a probability. It also rates how severe each command was. The default model is `jev-latest`. Without this key, those causes are listed but unranked: no probability is shown that was not measured, and severity comes only from rules on the command text.

## A lower model (OpenRouter)

A lower model summarizes text and explains what each command did: step summaries on Tool calls, and plain-English lines on Sandbox evidence for commands no rule already describes. That is `openai/gpt-oss-120b` by default, called through your own [OpenRouter](https://openrouter.ai/keys) key:

```sh
raytrace key openrouter
```

The same OpenRouter key also runs Chain of thought's cause proposals (`qwen/qwen3-coder`) and the run recap (`anthropic/claude-sonnet-5.5`). Those recaps are a reading of the run, not a measurement, and they are not allowed to state a percentage.

Calls are billed to your TypeSafe and OpenRouter accounts. Nothing is sent until you open a view that needs it, and answers are kept, so opening the same prompt again is free. What's sent goes to TypeSafe or OpenRouter, not to RayTrace. `raytrace key` shows which keys are set; `raytrace key openrouter --remove` (or `typesafe`) removes one.

You can pick different models in `~/.raytrace/config.env`: `RAYTACE_OBSERVER_MODEL` (recap), `RAYTACE_ATTRIBUTION_MODEL` (Chain of thought proposals), `RAYTACE_SUMMARY_MODEL` (summaries), or `RAYTACE_TYPESAFE_MODEL` (Jev). Then `raytrace stop && raytrace start`.

## Local step summaries

You can generate Tool calls step summaries locally without an OpenRouter key, using any local OpenAI-compatible `/chat/completions` server (Ollama, LM Studio, llama.cpp, vLLM):

```sh
raytrace key local --url http://127.0.0.1:11434/v1 --model qwen2.5:7b
```

Optional `--api-key <key>` is supported if your local server checks a bearer token; `raytrace key local --remove` clears it. If the local server is stopped or unreachable when you open Tool calls, RayTrace skips summaries and keeps recording.

Recommended local models and expected laptop speeds (Apple Silicon / modern laptops):

- **`qwen2.5:3b`** or **`llama3.2:3b`**: about 40–80 tokens/sec (about 150–300 ms per step summary)
- **`qwen2.5:7b`**: about 20–45 tokens/sec (about 300–600 ms per step summary)

For deterministic summaries with no model at all, set `RAYTACE_SUMMARY_RULES_ONLY=1` in `~/.raytrace/config.env`.

## Other known limits

- **Windows** is experimental; RayTrace doesn't download Lima there. See [Windows](/windows).
- In local sandboxes, **Codex** prompts don't reach the Prompts page yet. Commands, file changes and network connections are already recorded.
