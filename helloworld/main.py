"""Top-level implementation of the helloworld program."""

import argparse
import json
import pkgutil
import sys

import helloworld


DEFAULT_LOCALE = 'en'
SUPPORTED_LOCALES = (DEFAULT_LOCALE, 'it')
LOCALE_RESOURCE_TEMPLATE = 'locales/{locale}.json'


def load_locale_messages(locale):
    data = pkgutil.get_data(
            'helloworld', LOCALE_RESOURCE_TEMPLATE.format(locale=locale))
    if data is None:
        return {}

    return json.loads(data.decode('utf-8'))


def load_messages(locales=SUPPORTED_LOCALES):
    return {
            locale: load_locale_messages(locale)
            for locale in locales
    }


MESSAGES = load_messages()

parser = argparse.ArgumentParser(
        description='A simple example program to print a friendly greeting.')
parser.add_argument('--version', action='version',
        version='helloworld ' + helloworld.__version__)
parser.add_argument('--locale', metavar='LOCALE',
        help='explicit locale code for this run; unsupported or partial locales use English')


def normalize_locale(locale):
    if locale is None:
        return DEFAULT_LOCALE

    locale = str(locale).strip().lower()
    if not locale:
        return DEFAULT_LOCALE

    return locale


def resolve_locale(locale=None, messages=None):
    messages = messages or MESSAGES
    locale = normalize_locale(locale)

    if locale in messages:
        return locale

    return DEFAULT_LOCALE


def get_message(key, locale=None, messages=None):
    messages = messages or MESSAGES
    resolved_locale = resolve_locale(locale, messages)
    locale_messages = messages.get(resolved_locale, {})

    if key in locale_messages:
        return locale_messages[key]

    return messages[DEFAULT_LOCALE][key]


def main(argv=None, locale=None, messages=None):
    if argv is None:
        argv = sys.argv

    # The helloworld program doesn't expect any arguments.
    # This just checks for the special --version and --help arguments and
    # ensures the user hasn't passed any other unrecognized arguments.
    args = parser.parse_args(argv[1:])
    selected_locale = args.locale if args.locale is not None else locale

    print(get_message('greeting', selected_locale, messages))

    return 0
