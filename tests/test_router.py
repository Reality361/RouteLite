import unittest
from unittest.mock import patch

from routelite import ollama, route


class RoutingTests(unittest.TestCase):
    def test_offline_tiers(self):
        with patch.object(ollama, 'predict') as predict:
            for task, expected in (
                ('Fix a typo', ('light', 'low')),
                ('Implement pagination', ('standard', 'medium')),
                ('Diagnose a race condition', ('deep', 'high')),
            ):
                decision = route(task)
                self.assertEqual((decision.tier, decision.effort), expected)
            predict.assert_not_called()

    def test_guard_and_fallback(self):
        with patch.object(ollama, 'predict', return_value='light'):
            decision = route('Implement pagination', mode='model')
            self.assertEqual((decision.tier, decision.source), ('standard', 'guard'))
            decision = route('Diagnose a race condition', mode='model')
            self.assertEqual((decision.tier, decision.source), ('deep', 'guard'))
        with patch.object(ollama, 'predict', side_effect=ollama.ModelError('Offline')):
            self.assertEqual(route('Implement pagination', mode='model').source, 'fallback')

    def test_hybrid_uses_local_model_only_when_needed(self):
        with patch.object(ollama, 'predict', return_value='deep') as predict:
            self.assertEqual(route('Fix a typo', mode='hybrid').source, 'offline')
            self.assertEqual(route('password=test', mode='model').tier, 'local')
            predict.assert_not_called()
            decision = route('Investigate intermittent connection failures', mode='hybrid', port=11439)
            self.assertEqual((decision.tier, decision.source), ('deep', 'ollama'))
            self.assertEqual(predict.call_args.kwargs['port'], 11439)

    def test_invalid_model_reply_falls_back(self):
        with patch.object(ollama, 'verify'), patch.object(
            ollama, 'request', return_value={'done': True, 'message': {'content': '{"tier":"unknown"}'}}
        ):
            self.assertEqual(route('Implement pagination', mode='model').source, 'fallback')
