import tempfile
import unittest
from pathlib import Path
from unittest.mock import Mock

from recover import Policy, recover


class RecoveryTest(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.policy = Policy(True, 2, 1, Path(directory.name))
        self.lab = Mock()
        self.lab.healthy.return_value = False
        self.lab.stopped.return_value = True

    def run_recovery(self):
        return recover(self.lab, self.policy, sleep=lambda _: None)

    def test_healthy_does_not_mutate(self):
        self.lab.healthy.return_value = True
        self.assertIsNone(self.run_recovery())
        self.lab.start.assert_not_called()

    def test_dry_run_does_not_mutate(self):
        self.policy.apply = False
        self.assertEqual(self.run_recovery().status, "dry_run")
        self.lab.start.assert_not_called()

    def test_manual_override_and_stop(self):
        for marker in ("manual-override", "emergency-stop"):
            path = self.policy.control_dir / marker
            path.touch()
            self.assertEqual(self.run_recovery().status, "manual")
            path.unlink()
        self.lab.start.assert_not_called()

    def test_verifies_recovery(self):
        self.lab.healthy.side_effect = [False, True]
        self.assertEqual(self.run_recovery().status, "recovered")
        self.lab.start.assert_called_once()
        self.lab.rollback.assert_not_called()

    def test_rolls_back_and_escalates_after_bounded_attempts(self):
        incident = self.run_recovery()
        self.assertEqual((incident.status, incident.attempts, incident.rollback),
                         ("escalated", 2, "completed"))
        self.assertEqual(self.lab.rollback.call_count, 2)

    def test_unknown_state_escalates_without_mutating(self):
        self.lab.stopped.return_value = False
        self.assertEqual(self.run_recovery().status, "escalated")
        self.lab.start.assert_not_called()
