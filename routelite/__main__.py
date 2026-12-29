"""Command-line entry point for RouteLite."""
import argparse
from dataclasses import asdict
import json
import sys

from . import route
from .ollama import DEFAULT


def main() -> int:
    parser = argparse.ArgumentParser(description='Classify a task and recommend model effort.')
    parser.add_argument('task', help='Task text, or - to read from standard input')
    parser.add_argument('--mode', choices=('offline', 'hybrid', 'model'), default='offline')
    parser.add_argument('--classifier-model', default=DEFAULT, help='Local Ollama classifier model')
    parser.add_argument('--port', type=int, default=11434, help='Ollama loopback port')
    parser.add_argument('--json', action='store_true', help='Output a JSON decision')
    for tier in ('light', 'standard', 'deep'):
        parser.add_argument(f'--{tier}-model', help=f'Target model for the {tier} tier')
    args = parser.parse_args()
    task = sys.stdin.read(6001) if args.task == '-' else args.task
    try:
        decision = route(task, mode=args.mode, classifier_model=args.classifier_model, port=args.port)
    except ValueError as exc:
        parser.error(str(exc))
    model = getattr(args, f'{decision.tier}_model', None)
    if args.json:
        print(json.dumps(dict(asdict(decision), effort=decision.effort, target_model=model)))
    else:
        parts = [decision.tier, decision.effort, model, decision.source, decision.reason]
        print(' | '.join(part for part in parts if part))
    return 0 if decision.tier != 'local' else 2


if __name__ == '__main__':
    raise SystemExit(main())
