#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# vim: fenc=utf-8 ts=4 sw=4 et

import sys
import kociemba
import argparse
from video import webcam
import i18n
import os
from config import config
from constants import (
    ROOT_DIR,
    E_INCORRECTLY_SCANNED,
    E_ALREADY_SOLVED
)

# Set default locale.
locale = config.get_setting('locale')
if not locale:
    config.set_setting('locale', 'en')
    locale = config.get_setting('locale')

# Init i18n.
translations_dir = os.path.join(ROOT_DIR, 'translations')

# Prefer common API: i18n.load_path (list) (python-i18n)
if hasattr(i18n, 'load_path') and isinstance(getattr(i18n, 'load_path'), list):
    i18n.load_path.append(translations_dir)
else:
    # Some forks/packages expect a 'translation_paths' setting via i18n.set
    if hasattr(i18n, 'set'):
        try:
            i18n.set('translation_paths', [translations_dir])
        except Exception:
            # If setting that key is not supported, create a compatible attribute
            try:
                setattr(i18n, 'load_path', [translations_dir])
            except Exception:
                pass
    else:
        # Last resort: create a load_path attribute so later code can still append
        try:
            setattr(i18n, 'load_path', [translations_dir])
        except Exception:
            pass

# Ensure minimal i18n API used later in this module exists.
if not hasattr(i18n, 'set'):
    def _noop_set(*a, **k):  # simple fallback
        return None
    i18n.set = _noop_set

if not hasattr(i18n, 't'):
    def _fallback_t(key, **kwargs):
        # Return the key or a simple formatted version when possible
        try:
            return key.format(**kwargs) if kwargs else key
        except Exception:
            return key
    i18n.t = _fallback_t

i18n.set('filename_format', '{locale}.{format}')
i18n.set('file_format', 'json')
i18n.set('locale', locale)
i18n.set('fallback', 'en')

class Qbr:

    def __init__(self, normalize):
        self.normalize = normalize

    def run(self):
        """The main function that will run the Qbr program."""
        state = webcam.run()

        # If we receive a number then it's an error code.
        if isinstance(state, int) and state > 0:
            print('*** Qbr exited with code {} ***'.format(state))
            self.print_E_and_exit(state)

        try:
            algorithm = kociemba.solve(state)
            length = len(algorithm.split(' '))
        except Exception:
            print('*** Qbr exited with exception {} ***'.format(state))
            self.print_E_and_exit(E_INCORRECTLY_SCANNED)

        print(i18n.t('startingPosition'))
        print(i18n.t('moves', moves=length))
        print(i18n.t('solution', algorithm=algorithm))

        if self.normalize:
            for index, notation in enumerate(algorithm.split(' ')):
                text = i18n.t('solveManual.{}'.format(notation))
                print('{}. {}'.format(index + 1, text))

    def print_E_and_exit(self, code):
        """Print an error message based on the code and exit the program."""
        if code == E_INCORRECTLY_SCANNED:
            print('\033[0;33m[{}] {}'.format(i18n.t('error'), i18n.t('haventScannedAllSides')))
            print('{}\033[0m'.format(i18n.t('pleaseTryAgain')))
        elif code == E_ALREADY_SOLVED:
            print('\033[0;33m[{}] {}'.format(i18n.t('error'), i18n.t('cubeAlreadySolved')))
        sys.exit(code)

if __name__ == '__main__':
    # Define the application arguments.
    parser = argparse.ArgumentParser()
    parser.add_argument(
        '-n',
        '--normalize',
        default=False,
        action='store_true',
        help='Shows the solution normalized. For example "R2" would be: \
              "Turn the right side 180 degrees".'
    )
    args = parser.parse_args()

    # Run Qbr with all arguments.
    Qbr(args.normalize).run()
