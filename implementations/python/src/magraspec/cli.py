import argparse

from . import __version__


def main() -> int:
    parser = argparse.ArgumentParser(prog="magraspec", description="MaGraSpec graph tools")
    parser.add_argument("--version", action="version", version=__version__)
    parser.parse_args()
    parser.print_help()
    return 0
