import importlib
import io
import contextlib
import unittest
from unittest import mock

import helloworld
from helloworld import main as runtime


class RuntimeTests(unittest.TestCase):
    def test_default_run_stays_english(self):
        buffer = io.StringIO()
        with contextlib.redirect_stdout(buffer):
            rc = runtime.main(["helloworld"])
        self.assertEqual(rc, 0)
        self.assertEqual(buffer.getvalue().strip(), "Hello, world")

    def test_supported_locale_changes_language_only(self):
        messages = {
            "en": {"greeting": "Hello, world"},
            "es": {"greeting": "Hola, mundo"},
        }
        buffer = io.StringIO()
        with contextlib.redirect_stdout(buffer):
            rc = runtime.main(["helloworld", "--locale", "es"], messages=messages)
        self.assertEqual(rc, 0)
        self.assertEqual(buffer.getvalue().strip(), "Hola, mundo")

    def test_unsupported_locale_falls_back_to_english(self):
        messages = {
            "en": {"greeting": "Hello, world"},
            "es": {"greeting": "Hola, mundo"},
        }
        buffer = io.StringIO()
        with contextlib.redirect_stdout(buffer):
            rc = runtime.main(["helloworld", "--locale", "fr"], messages=messages)
        self.assertEqual(rc, 0)
        self.assertEqual(buffer.getvalue().strip(), "Hello, world")

    def test_partial_coverage_uses_english_fallback_for_missing_strings(self):
        messages = {
            "en": {"greeting": "Hello, world", "farewell": "Goodbye"},
            "es": {"greeting": "Hola, mundo"},
        }
        self.assertEqual(runtime._message_for("es", "farewell", messages), "Goodbye")

    def test_package_entrypoint_adapter_accepts_locale(self):
        messages = {
            "en": {"greeting": "Hello, world"},
            "es": {"greeting": "Hola, mundo"},
        }
        buffer = io.StringIO()
        with contextlib.redirect_stdout(buffer):
            rc = runtime.main(["helloworld_in_python", "--locale", "es"], messages=messages)
        self.assertEqual(rc, 0)
        self.assertEqual(buffer.getvalue().strip(), "Hola, mundo")

    def test_help_is_side_effect_free(self):
        buffer = io.StringIO()
        with contextlib.redirect_stdout(buffer):
            with self.assertRaises(SystemExit) as cm:
                runtime.main(["helloworld", "--help"])
        self.assertEqual(cm.exception.code, 0)
        self.assertIn("usage:", buffer.getvalue())

    def test_version_is_side_effect_free(self):
        buffer = io.StringIO()
        with contextlib.redirect_stdout(buffer):
            with self.assertRaises(SystemExit) as cm:
                runtime.main(["helloworld", "--version"])
        self.assertEqual(cm.exception.code, 0)
        self.assertEqual(buffer.getvalue().strip(), "helloworld " + helloworld.__version__)

    def test_import_is_side_effect_free(self):
        with mock.patch("sys.stdout", new=io.StringIO()) as buffer:
            module = importlib.reload(importlib.import_module("helloworld"))
            self.assertEqual(buffer.getvalue(), "")
        self.assertEqual(module.__version__, helloworld.__version__)

    def test_direct_script_compatibility(self):
        buffer = io.StringIO()
        with contextlib.redirect_stdout(buffer):
            rc = runtime.main(["helloworld.py"])
        self.assertEqual(rc, 0)
        self.assertEqual(buffer.getvalue().strip(), "Hello, world")


if __name__ == "__main__":
    unittest.main()
