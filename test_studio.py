import unittest, json, tempfile
from pathlib import Path
from new_film import create
from preflight import check
from stage3d import ease
from render import captions


class Tests(unittest.TestCase):
    def test_reference(self):
        self.assertEqual(len(check(Path("episodes/fridge/lesson.json"))["scenes"]), 12)

    def test_contact(self):
        self.assertEqual(ease(-1), 0)
        self.assertEqual(ease(2), 1)
        self.assertEqual(ease(0.5), 0.5)

    def test_caption(self):
        self.assertEqual(
            captions(
                [dict(start=0, end=0.5)],
                [dict(start=0, speech_end=0.5)],
                [["one", "test", "Hello!", 1, "a"]],
            )[0][2],
            "Hello!",
        )

    def test_guard(self):
        with tempfile.TemporaryDirectory() as d:
            create("New", Path(d))
            with self.assertRaises(FileExistsError):
                create("New", Path(d))
            p = Path(d) / "new" / "lesson.json"
            with self.assertRaises(ValueError):
                check(p)
            spec = json.loads(Path("episodes/fridge/lesson.json").read_text())
            spec["scenes"][1][0] = spec["scenes"][0][0]
            p.write_text(json.dumps(spec))
            with self.assertRaisesRegex(ValueError, "Duplicate"):
                check(p)
