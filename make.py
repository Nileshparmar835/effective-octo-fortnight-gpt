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

    import json

    if json.loads(args.lesson.read_text(encoding="utf8")).get("renderer") == "cinema":
        from preflight import check
        from cinema import film

        check(args.lesson)
        fetch()
        prepare(args.lesson)
        film(args.lesson, args.full)
        return
    fetch()
    prepare(args.lesson)
    render(args.lesson, args.full)
    if args.full:
        verify(args.lesson.parent)
    print(args.lesson.parent / "build")


if __name__ == "__main__":
    main()
