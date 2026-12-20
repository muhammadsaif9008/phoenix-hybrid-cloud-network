import unittest
from unittest.mock import patch

from collect import router_metrics, run


class CollectorTest(unittest.TestCase):
    @patch("collect.subprocess.run")
    def test_failed_exec_stdout_is_not_telemetry(self, command):
        command.return_value.returncode = 1
        command.return_value.stdout = "OCI runtime exec failed"
        self.assertEqual(run("docker", "exec"), "")

    @patch("collect.execute", return_value="container restarting")
    def test_missing_router_yields_explicit_unavailable(self, _):
        metrics = list(router_metrics("azhub"))
        self.assertIn('phoenix_router_up{router="azhub"} 0', metrics)
        self.assertEqual(len(metrics), 3)
        self.assertTrue(all(line.endswith(" 0") for line in metrics))
