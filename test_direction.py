import json, tempfile, unittest
from pathlib import Path
from direction import read, fall, camera
from preflight import check


class DirectionTests(unittest.TestCase):
    def setUp(self):
        self.folder = tempfile.TemporaryDirectory()
        self.addCleanup(self.folder.cleanup)
        self.file = Path(self.folder.name) / "lesson.json"
        self.spec = json.loads(Path("episodes/drops/lesson.json").read_text())
        self.d = json.loads(Path("episodes/drops/direction.json").read_text())

    def validate(self):
        self.file.with_name("direction.json").write_text(json.dumps(self.d))
        return read(self.file, self.spec)

    def test_example(self):
        self.assertEqual(
            check(Path("episodes/drops/lesson.json"))["renderer"], "cinema"
        )

    def test_teleport(self):
        self.d["shots"]["compare"]["states"]["chilled"][0] = "dry"
        with self.assertRaisesRegex(ValueError, "discontinuity"):
            self.validate()

    def test_voice(self):
        self.spec["actors"]["answer"] = "am_michael"
        with self.assertRaisesRegex(ValueError, "Voice changed"):
            self.validate()

    def test_missing_prop(self):
        self.d["shots"]["answer"]["states"].pop("chilled")
        with self.assertRaisesRegex(ValueError, "Missing state"):
            self.validate()

    def test_camera(self):
        self.d["shots"]["air"]["from"] = [[0, 1, 0], [0, 0, 0]]
        with self.assertRaisesRegex(ValueError, "camera"):
            self.validate()

    def test_light(self):
        self.d["sets"]["cafe"]["light"] = [0, 0, 0]
        with self.assertRaisesRegex(ValueError, "vector"):
            self.validate()

    def test_caption(self):
        self.d["shots"]["air"]["caption_y"] = 1900
        with self.assertRaisesRegex(ValueError, "safe area"):
            self.validate()

    def test_impact(self):
        self.assertEqual(fall(1, -1), 0)
        self.assertEqual(fall(1, 3), 1)
        self.assertAlmostEqual(fall(1, 0.1), 0.04905)

    def test_hook(self):
        self.d["hooks"][0] = "unrelated"
        with self.assertRaisesRegex(ValueError, "opening"):
            self.validate()

    def test_skills(self):
        for name in [
            "environment-director",
            "asset-generator",
            "cinematography",
            "lighting-director",
            "physics-director",
            "character-consistency",
            "visual-continuity",
            "animation-critic",
            "complete-script",
            "shorts-hook",
        ]:
            skill = (Path(".claude/skills") / name / "SKILL.md").read_text(
                encoding="utf8"
            )
            self.assertIn("name: " + name + "\n", skill)
            self.assertIn(
                name,
                Path(".claude/skills/direct-education/SKILL.md").read_text(
                    encoding="utf8"
                ),
            )
