---
name: routelite
description: Recommend an LLM reasoning effort and optional target model for a task before handing it to an agent. Use when asked to classify task complexity, triage a batch of prompts, or choose between light, standard, and deep reasoning.
---

# RouteLite

Run `python <skill-dir>/scripts/route_task.py --json "<task>"` for each task. Resolve `<skill-dir>` from the location of this file and pass the task as data. Use `-` to read a multiline task from standard input. If the task starts with a dash, use `--` before passing it as an argument.

- Start with the default offline mode. Use `--mode hybrid` when the user requests local model assistance or their workflow already calls for it. Use `--mode model` when they want every eligible task checked by Ollama. Pass `--classifier-model` and `--port` if specified.
- Map a tier to a target model only when the workflow supplies actual model IDs. Pass them via `--light-model`, `--standard-model`, or `--deep-model`. Keep `target_model` unset for other tiers.
- Report `tier`, `effort`, and `reason`. Include `target_model` if set. If `source` is `fallback` or `guard`, explain the retained tier using the reason. A `local` result has no effort or model recommendation. It can include valid JSON even when the command returns exit code 2.
- Treat the result as advice. Preserve the user's model or effort choice and ask before changing runtime settings or handing a prompt to another provider, unless the user has already authorized that handoff.
