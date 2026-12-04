#!/usr/bin/env python3
# test_apache_log_analyzer.py
# Unit tests for apache_log_analyzer.py using the sample log in examples/.
#
# Usage: python3 -m unittest discover -s tests -v
#
# Written by: Avraham Abel

import io
import os
import sys
import tempfile
import unittest
from contextlib import redirect_stdout
from unittest import mock

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "scripts"))
import apache_log_analyzer as ala  # noqa: E402

SAMPLE = os.path.join(HERE, "..", "examples", "sample-access.log")


def run(func, *args):
    """Calls func and returns what it printed."""
    out = io.StringIO()
    with redirect_stdout(out):
        func(*args)
    return out.getvalue()


class LogTestCase(unittest.TestCase):
    def setUp(self):
        ala.all_log_lines.clear()
        run(ala.load_logs, [SAMPLE])


class TestLoadLogs(unittest.TestCase):
    def setUp(self):
        ala.all_log_lines.clear()

    def test_loads_every_line(self):
        text = run(ala.load_logs, [SAMPLE])
        self.assertIn(f"Loading {SAMPLE}", text)
        self.assertEqual(len(ala.all_log_lines), 25)

    def test_missing_file_reports_error(self):
        text = run(ala.load_logs, ["/no/such/file.log"])
        self.assertIn("Error: File /no/such/file.log not found.", text)
        self.assertEqual(ala.all_log_lines, [])

    def test_directory_reports_error(self):
        with tempfile.TemporaryDirectory() as d:
            text = run(ala.load_logs, [d])
        self.assertIn("Error: Could not read", text)
        self.assertEqual(ala.all_log_lines, [])

    def test_two_files_are_combined(self):
        run(ala.load_logs, [SAMPLE, SAMPLE])
        self.assertEqual(len(ala.all_log_lines), 50)

    def test_missing_file_does_not_stop_the_good_one(self):
        run(ala.load_logs, ["/no/such/file.log", SAMPLE])
        self.assertEqual(len(ala.all_log_lines), 25)


class TestCounts(LogTestCase):
    def test_total_200(self):
        self.assertIn("Total successful requests (200): 14", run(ala.total_requests_200))

    def test_internal_network(self):
        self.assertIn("(142.204.*): 6", run(ala.requests_from_internal))

    def test_lab_path(self):
        self.assertIn("Requests for /lab: 6", run(ala.requests_for_lab))

    def test_total_404(self):
        self.assertIn("Total 'Not Found' requests (404): 7", run(ala.total_requests_404))

    def test_hidebots(self):
        self.assertIn("404 requests with 'hidebots': 3", run(ala.requests_with_hidebots))

    def test_unique_404_ips_in_first_seen_order(self):
        lines = run(ala.ip_addresses_404).splitlines()
        self.assertEqual(lines[0], "IP addresses that caused 404:")
        self.assertEqual(lines[1:], ["203.0.113.25", "198.51.100.44", "142.204.22.17",
                                     "198.51.100.7", "142.204.31.8"])

    def test_malformed_line_is_ignored(self):
        ala.all_log_lines[:] = ["not a log line\n"]
        self.assertIn(": 0", run(ala.total_requests_200))

    def test_dash_byte_count_is_parsed(self):
        ala.all_log_lines[:] = ['192.0.2.99 - - [04/Dec/2026:10:15:00 -0500] "GET / HTTP/1.1" 200 - "-" "x"\n']
        self.assertIn(": 1", run(ala.total_requests_200))

    def test_empty_data_counts_zero(self):
        ala.all_log_lines.clear()
        self.assertIn(": 0", run(ala.total_requests_404))

    def test_settings_can_be_changed(self):
        with mock.patch.object(ala, "INTERNAL_PREFIX", "203.0.113"):
            self.assertIn("(203.0.113.*): 8", run(ala.requests_from_internal))


class TestMenus(LogTestCase):
    def navigate(self, answers):
        with mock.patch("builtins.input", side_effect=answers):
            return run(ala.main_menu)

    def test_quit(self):
        text = self.navigate(["q"])
        self.assertIn("Apache Log Analyser - Main Menu", text)

    def test_invalid_option(self):
        text = self.navigate(["x", "q"])
        self.assertIn("Invalid option. Try again.", text)

    def test_successful_menu_total(self):
        text = self.navigate(["1", "1", "q", "q"])
        self.assertIn("Successful Requests Menu", text)
        self.assertIn("Total successful requests (200): 14", text)

    def test_failed_menu_hidebots(self):
        text = self.navigate(["2", "2", "q", "q"])
        self.assertIn("Failed Requests Menu", text)
        self.assertIn("404 requests with 'hidebots': 3", text)

    def test_input_is_case_and_space_insensitive(self):
        text = self.navigate([" 1 ", "Q", " Q "])
        self.assertIn("Successful Requests Menu", text)

    def test_submenu_invalid_option(self):
        text = self.navigate(["1", "9", "q", "q"])
        self.assertIn("Invalid option. Try again.", text)


class TestCommandLine(unittest.TestCase):
    def cli(self, *args, stdin=""):
        import subprocess
        script = os.path.join(HERE, "..", "scripts", "apache_log_analyzer.py")
        return subprocess.run([sys.executable, script, *args], input=stdin,
                              capture_output=True, text=True)

    def test_no_arguments(self):
        result = self.cli()
        self.assertEqual(result.returncode, 1)
        self.assertIn("Error: No arguments provided.", result.stdout)
        self.assertIn("Usage:", result.stdout)

    def test_default_without_files(self):
        result = self.cli("--default")
        self.assertEqual(result.returncode, 1)
        self.assertIn("No filenames provided", result.stdout)

    def test_default_mode_prints_only_the_200_count(self):
        result = self.cli("-d", SAMPLE)
        self.assertEqual(result.returncode, 0)
        self.assertIn("Total successful requests (200): 14", result.stdout)
        self.assertNotIn("Main Menu", result.stdout)

    def test_missing_file_exits_with_error(self):
        result = self.cli("/no/such/file.log")
        self.assertEqual(result.returncode, 1)
        self.assertIn("No log lines were loaded", result.stdout)

    def test_menu_session(self):
        result = self.cli(SAMPLE, stdin="2\n3\nq\nq\n")
        self.assertEqual(result.returncode, 0)
        self.assertIn("198.51.100.44", result.stdout)


if __name__ == "__main__":
    unittest.main()
