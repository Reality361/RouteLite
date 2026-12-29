"""Route a task locally and return a recommendation."""
from dataclasses import dataclass, replace
from time import monotonic

from . import ollama
from .rules import classify_detail

EFFORT = {'light': 'low', 'standard': 'medium', 'deep': 'high'}


@dataclass(frozen=True)
class Decision:
    tier: str
    baseline: str
    source: str
    reason: str
    classifier_model: str | None = None
    classifier_guess: str | None = None
    elapsed_ms: int = 0

    @property
    def effort(self) -> str | None:
        return EFFORT.get(self.tier)


def route(task: str, *, mode: str = 'offline', classifier_model: str = ollama.DEFAULT,
          port: int = 11434) -> Decision:
    """Return a tier and a decision trace for one task."""
    if mode not in ('offline', 'hybrid', 'model'):
        raise ValueError('Choose offline, hybrid or model mode.')
    if type(port) is not int or not 1 <= port <= 65535:
        raise ValueError('Use an Ollama port from 1 to 65535.')
    baseline, reason, rule = classify_detail(task)
    initial = Decision(baseline, baseline, 'offline', reason)
    if baseline == 'local' or mode == 'offline':
        return initial
    if len(task.strip().encode('utf-8')) > 3000:
        return replace(initial, source='fallback', reason='Task exceeds the local classifier byte limit.')
    if mode == 'hybrid' and rule in ('light_rule', 'deep_rule'):
        return initial
    if not isinstance(classifier_model, str) or not classifier_model.strip():
        raise ValueError('Choose a local Ollama classifier model.')

    started = monotonic()
    try:
        guess = ollama.predict(classifier_model, task, port=port)
    except ollama.ModelError as exc:
        return replace(initial, source='fallback', reason=str(exc), classifier_model=classifier_model,
                       elapsed_ms=round((monotonic() - started) * 1000))

    if guess == 'unsure':
        tier, source, reason = baseline, 'fallback', 'Model uncertain. Offline tier retained.'
    elif baseline == 'deep' and guess != 'deep':
        tier, source, reason = 'deep', 'guard', 'Complex task. Deep tier retained.'
    elif guess == 'light' and (rule == 'code' or len(task.strip()) > 360):
        tier, source, reason = 'standard', 'guard', 'Implementation, testing, or long input requires Standard.'
    else:
        tier, source, reason = guess, 'ollama', 'Local model classification.'
    return Decision(tier, baseline, source, reason, classifier_model, guess,
                    round((monotonic() - started) * 1000))
