import subprocess
import sys
import unittest
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path

from helloworld import main as helloworld_main


REPO_ROOT = Path(__file__).resolve().parents[1]


class LocaleResolverTests(unittest.TestCase):

    def test_default_locale_returns_english(self):
        self.assertEqual(
                helloworld_main.resolve_locale(), helloworld_main.DEFAULT_LOCALE)
        self.assertEqual(helloworld_main.get_message('greeting'), 'Hello, world')

    def test_locale_messages_load_from_package_resources(self):
        self.assertEqual(
                helloworld_main.load_locale_messages('en')['greeting'],
                'Hello, world')
        self.assertEqual(
                helloworld_main.load_locale_messages('it')['greeting'],
                'Ciao, mondo')

    def test_packaged_locale_messages_drive_runtime_lookup(self):
        self.assertEqual(
                helloworld_main.get_message('greeting', 'it'),
                'Ciao, mondo')

    def test_default_run_stays_english(self):
        result = subprocess.run(
                [sys.executable, str(REPO_ROOT / 'helloworld.py')],
                check=True,
                capture_output=True,
                text=True,
                cwd=REPO_ROOT)

        self.assertEqual(result.stdout, 'Hello, world\n')
        self.assertEqual(result.stderr, '')

    def test_supported_locale_resolves_deterministically(self):
        messages = {
                'en': {'greeting': 'Hello, world'},
                'zz': {'greeting': 'Zed world'},
        }

        self.assertEqual(helloworld_main.resolve_locale('zz', messages), 'zz')
        self.assertEqual(helloworld_main.resolve_locale('zz', messages), 'zz')
        self.assertEqual(
                helloworld_main.get_message('greeting', 'zz', messages),
                'Zed world')

    def test_unsupported_locale_falls_back_to_english(self):
        messages = {
                'en': {'greeting': 'Hello, world'},
                'zz': {'greeting': 'Zed world'},
        }

        self.assertEqual(
                helloworld_main.resolve_locale('unsupported', messages), 'en')
        self.assertEqual(
                helloworld_main.get_message(
                        'greeting', 'unsupported', messages),
                'Hello, world')

    def test_missing_string_falls_back_to_english(self):
        messages = {
                'en': {
                    'greeting': 'Hello, world',
                    'farewell': 'Goodbye',
                },
                'zz': {'greeting': 'Zed world'},
        }

        self.assertEqual(
                helloworld_main.get_message('farewell', 'zz', messages),
                'Goodbye')

    def test_partial_coverage_falls_back_to_english(self):
        messages = {
                'en': {
                    'greeting': 'Hello, world',
                    'farewell': 'Goodbye',
                },
                'zz': {'greeting': 'Zed world'},
        }

        self.assertEqual(
                helloworld_main.get_message('farewell', 'zz', messages),
                'Goodbye')

    def test_main_accepts_explicit_locale_adapter(self):
        messages = {
                'en': {'greeting': 'Hello, world'},
                'zz': {'greeting': 'Zed world'},
        }
        output = StringIO()

        with redirect_stdout(output):
            result = helloworld_main.main(
                    ['helloworld', '--locale', 'zz'], messages=messages)

        self.assertEqual(result, 0)
        self.assertEqual(output.getvalue(), 'Zed world\n')

    def test_help_is_side_effect_free(self):
        result = subprocess.run(
                [sys.executable, str(REPO_ROOT / 'helloworld.py'), '--help'],
                check=True,
                capture_output=True,
                text=True,
                cwd=REPO_ROOT)

        self.assertIn('usage:', result.stdout)
        self.assertNotIn('Hello, world', result.stdout)
        self.assertEqual(result.stderr, '')

    def test_version_is_side_effect_free(self):
        result = subprocess.run(
                [sys.executable, str(REPO_ROOT / 'helloworld.py'), '--version'],
                check=True,
                capture_output=True,
                text=True,
                cwd=REPO_ROOT)

        self.assertEqual(result.stdout, 'helloworld 0.1\n')
        self.assertEqual(result.stderr, '')

    def test_import_is_side_effect_free(self):
        result = subprocess.run(
                [
                    sys.executable,
                    '-c',
                    'import helloworld; print(helloworld.__version__)',
                ],
                check=True,
                capture_output=True,
                text=True)

        self.assertEqual(result.stdout, '0.1\n')
        self.assertEqual(result.stderr, '')

    def test_compatibility_path_uses_same_runtime_contract(self):
        result = subprocess.run(
                [
                    sys.executable,
                    '-c',
                    (
                        'import helloworld.main as hm; '
                        'raise SystemExit(hm.main(["helloworld", "--locale", "zz"], '
                        'messages={"en": {"greeting": "Hello, world"}, '
                        '"zz": {"greeting": "Zed world"}}))'
                    ),
                ],
                check=True,
                capture_output=True,
                text=True,
                cwd=REPO_ROOT)

        self.assertEqual(result.stdout, 'Zed world\n')
        self.assertEqual(result.stderr, '')


if __name__ == '__main__':
    unittest.main()
