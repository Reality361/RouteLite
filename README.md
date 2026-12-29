# RouteLite

RouteLite classifies task difficulty and recommends a reasoning effort. It works with Python 3.10+ and the standard library. Enable Ollama if you want a local model to help classify ambiguous tasks.

![RouteLite CLI output for a typo fix, a pagination task, and a race-condition diagnosis](docs/images/cli-demo.png)

## Quick start

```powershell
python -m routelite --json "Diagnose a race condition"
python -m routelite --json --standard-model my-coding-model "Implement pagination"
```

| Tier | Suggested effort | Example |
| --- | --- | --- |
| Light | Low | Fix a typo |
| Standard | Medium | Add pagination and tests |
| Deep | High | Diagnose a race condition |

The JSON decision includes the offline baseline, the selected tier and the reason for the decision. Set `--light-model`, `--standard-model` and `--deep-model` to include a destination model in the output. RouteLite returns the recommendation for your script or application to use.

## How routing works

```mermaid
flowchart TD
    A[Task from CLI or Python API] --> B[Offline rules and example matching]
    B --> C{Use Ollama for this task?}
    C -->|Offline mode or clear hybrid decision| F[Keep offline tier]
    C -->|Model mode or ambiguous hybrid task| D[Local Ollama classifier]
    D -->|Valid classification| E[Apply complexity guards]
    D -->|Unavailable, uncertain, or invalid| F
    E --> G[Return tier, effort, and decision reason]
    F --> G
    B -->|Local-only decision| H[Return local result without contacting Ollama]
```

## Optional Ollama classifier

For optional Ollama classification, start Ollama and install the classifier model locally.

```powershell
ollama pull qwen3:1.7b
python -m routelite --mode hybrid --json "Investigate intermittent connection failures"
```

`hybrid` consults Ollama when the offline rules leave room for interpretation. `model` also consults it on clear tasks, with guards that preserve Deep for complex tasks and Standard for implementation or testing. RouteLite falls back to the offline tier if Ollama is unavailable, uncertain, or returns an invalid classification. The default port is 11434 on 127.0.0.1. Use `--port 11439` for the dedicated local service used by PIR, and `--classifier-model` to choose a different installed classifier.

`python -m routelite --help` lists the CLI options. Use `-` as the task to read from standard input. The CLI returns exit code 2 for invalid input or a local-only decision, including prompts flagged for possible credentials.

```python
from routelite import route

decision = route("Implement pagination and unit tests")
print(decision.tier, decision.effort)
```

The classifier and guard rules originate from [PIR 0.8.9](https://github.com/Reality361/PIR/tree/dce3292). RouteLite uses its own Python package and runs without the PIR workspace or database.
