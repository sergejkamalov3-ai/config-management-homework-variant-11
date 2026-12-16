"""Проверка YAML и запуска из терминала."""

import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

import yaml

from src.__main__ import convert


def run_cli(*args):
    """Запускает модуль с раздельным захватом потоков."""
    return subprocess.run(
        [sys.executable, "-m", "src", *args], text=True, capture_output=True
    )


class CliTests(unittest.TestCase):
    def test_precision(self):
        self.assertIn("0.1234567890123456789", convert("0.1234567890123456789"))

    def test_keys(self):
        data = yaml.safe_load(convert("{Yes = 1.0, Null = 2.0}"))
        self.assertEqual(data, {"Yes": 1, "Null": 2})

    def test_examples(self):
        for name, key in [
            ("audio", "Left"), ("weather", "Readings"), ("warehouse", "Shelves")
        ]:
            with self.subTest(name=name):
                result = run_cli("--input", f"examples/{name}.conf")
                self.assertEqual(result.returncode, 0, result.stderr)
                self.assertEqual(result.stderr, "")
                self.assertIn(key, yaml.safe_load(result.stdout))

    def test_invalid_file(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "bad file.conf"
            path.write_text("{A=1}", encoding="utf-8")
            result = run_cli("-i", path)
            self.assertEqual(result.returncode, 1)
            self.assertEqual(result.stdout, "")
            self.assertIn("строка 1", result.stderr)

    def test_missing_file(self):
        result = run_cli("-i", "missing.conf")
        self.assertEqual(result.returncode, 1)
        self.assertIn("missing.conf", result.stderr)

    def test_required_option(self):
        self.assertEqual(run_cli().returncode, 2)
