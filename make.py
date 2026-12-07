from pathlib import Path
import argparse
from narrate import prepare
from render import render
from verify import verify


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("lesson", type=Path)
    parser.add_argument("--full", action="store_true")
    args = parser.parse_args()
    from fetch_models import fetch

    fetch()
    prepare(args.lesson)
    render(args.lesson, args.full)
    if args.full:
        verify(args.lesson.parent)
    print(args.lesson.parent / "build")


if __name__ == "__main__":
    main()
