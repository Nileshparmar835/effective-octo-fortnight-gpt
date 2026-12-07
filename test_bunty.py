import json, tempfile, unittest, wave
from pathlib import Path
import numpy as np
import bunty
from preflight import check
from render import captions
from new_film import create


class BuntyTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.path = Path(self.tmp.name) / "lesson.json"
        self.spec = check(Path("episodes/bunty-can/lesson.json"))
        self.path.write_text(json.dumps(self.spec))

    def test_clean(self):
        rows = bunty.requests(self.spec)
        self.assertEqual(len(rows), 8)
        self.assertTrue(rows[0]["request"]["text"].startswith("[curious]"))
        self.assertEqual(rows[0]["request"]["voice_id"], "7b9mYhmnp0y2qSH1FnBL")
        self.assertNotIn("[", rows[0]["caption"])
        self.spec["model_id"] = "eleven_multilingual_v2"
        self.assertNotIn("[", bunty.requests(self.spec)[0]["request"]["text"])

    def test_invalid_voice(self):
        self.spec["voice"] = "some-other-voice"
        with self.assertRaises(ValueError):
            bunty.requests(self.spec)

    def test_stale(self):
        a = bunty.requests(self.spec)
        self.spec["performance"]["hook"]["spoken"] = "Naya hook!"
        b = bunty.requests(self.spec)
        self.assertNotEqual(a[0]["stem"], b[0]["stem"])
        self.assertEqual(a[1:], b[1:])

    def test_missing(self):
        with self.assertRaisesRegex(ValueError, "Expected one audio"):
            bunty.prepare(self.path)

    def test_spoken_tags(self):
        self.spec["scenes"][0][2] = "[laughs] Arre"
        with self.assertRaises(ValueError):
            bunty.requests(self.spec)

    def test_sidecar(self):
        p = self.path.with_suffix(".words.json")
        p.write_text('[{"text":"Accha!","start":0.1,"end":0.4}]')
        self.assertEqual(bunty.timing("Accha!", np.ones(24000), p)[1], "provided")
        with self.assertRaises(ValueError):
            bunty.timing("Different", np.ones(24000), p)

    def test_silent(self):
        p = self.path.with_suffix(".wav")
        with wave.open(str(p), "wb") as f:
            f.setparams((1, 2, 24000, 0, "NONE", ""))
            f.writeframes(bytes(48000))
        with self.assertRaisesRegex(ValueError, "Silent"):
            bunty.decode(p)

    def test_import(self):
        for row in bunty.plan(self.path):
            p = self.path.parent / "takes" / (row["stem"] + ".wav")
            with wave.open(str(p), "wb") as f:
                f.setparams((1, 2, 24000, 0, "NONE", ""))
                f.writeframes(
                    (np.sin(np.arange(24000) * 0.15) * 3000).astype("<i2").tobytes()
                )
        bunty.prepare(self.path)
        out = self.path.parent / "build"
        beats, words = [
            json.loads((out / f"{name}.json").read_text())
            for name in ("beats", "words")
        ]
        self.assertAlmostEqual(beats[1]["start"], 1.32)
        self.assertIn("estimated", (out / "VoiceReport.txt").read_text())
        cues = captions(words, beats, self.spec["scenes"], literal=True)
        self.assertEqual(
            " ".join(c[2] for c in cues), " ".join(r[2] for r in self.spec["scenes"])
        )

    def test_new(self):
        create("Friendly", self.path.parent, bunty=True)
        spec = json.loads((self.path.parent / "friendly/lesson.json").read_text())
        self.assertEqual(spec["voice"], bunty.BUNTY)
