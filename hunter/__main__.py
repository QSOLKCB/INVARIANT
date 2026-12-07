"""Offline JSON-in/JSON-out CLI."""
import argparse
import sys

from hunter.core import MAX_BYTES, canonical, hunt, load, verify


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action', choices=('hunt', 'verify'))
    parser.add_argument('path', help='local JSON file, or - for stdin')
    args = parser.parse_args()
    try:
        if args.path == '-':
            raw = sys.stdin.buffer.read(MAX_BYTES+1)
        else:
            with open(args.path, 'rb') as source:
                raw = source.read(MAX_BYTES+1)
        data = load(raw)
        if args.action == 'hunt':
            sys.stdout.buffer.write(canonical(hunt(data)) + b'\n')
        elif not verify(data):
            raise ValueError('receipt replay mismatch')
        else:
            print('HUNT_RECEIPT_VERIFIED')
    except (OSError, ValueError, RecursionError) as exc:
        parser.exit(2, f'error: {exc}\n')


if __name__ == '__main__':
    main()
