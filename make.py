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

    spec = json.loads(args.lesson.read_text(encoding="utf8"))
    provider = spec.get("provider", "kokoro")
    if provider not in {"kokoro", "elevenlabs-connector", "supertonic3", "maya2"}:
        parser.error("Unknown speech provider")
    if provider != "kokoro" and spec.get("renderer") != "cinema":
        parser.error("Use the cinema renderer for this speech provider")
    if spec.get("renderer") == "cinema":
        from preflight import check
        from cinema import film

        check(args.lesson)
        if provider == "elevenlabs-connector":
            from bunty import prepare as import_takes

            import_takes(args.lesson)
        else:
            if provider == "kokoro":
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
