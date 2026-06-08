"""Top-level implementation of the helloworld program."""

import argparse
import sys

import helloworld


DEFAULT_LOCALE = "en"
DEFAULT_MESSAGES = {
    "en": {
        "greeting": "Hello, world",
    },
    "es": {
        "greeting": "Hola, mundo",
    },
}

parser = argparse.ArgumentParser(
    description="A simple example program to print a friendly greeting."
)
parser.add_argument("--version", action="version", version="helloworld " + helloworld.__version__)
parser.add_argument(
    "--locale",
    dest="locale",
    help="Select the output locale explicitly.",
)


def _resolve_messages(locale, messages):
    catalog = messages or DEFAULT_MESSAGES
    if locale in catalog:
        return locale
    return DEFAULT_LOCALE


def _message_for(locale, key, messages):
    catalog = messages or DEFAULT_MESSAGES
    default_messages = catalog.get(DEFAULT_LOCALE, {})
    selected_messages = catalog.get(locale, {})
    return selected_messages.get(key, default_messages.get(key, ""))


def main(argv=None, locale=None, messages=None):
    if argv is None:
        argv = sys.argv

    args = parser.parse_args(argv[1:])
    selected_locale = locale if locale is not None else args.locale
    resolved_locale = _resolve_messages(selected_locale or DEFAULT_LOCALE, messages)

    print(_message_for(resolved_locale, "greeting", messages))

    return 0
