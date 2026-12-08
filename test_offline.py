import hashlib, json, os, tempfile, unittest
from pathlib import Path
from unittest.mock import patch, Mock
import numpy as np
import install_speech, offline_voice, narrate
from new_film import create
from preflight import check
from speech_example import example


class LocalSpeech(unittest.TestCase):
    def setUp(self):
        work = tempfile.TemporaryDirectory()
        self.addCleanup(work.cleanup)
        self.base = Path(work.name)

    def test_scaffold(self):
        create("Smart lock", self.base, provider="maya2", language="hi")
        spec = json.loads((self.base / "smart-lock/lesson.json").read_text())
        self.assertEqual((spec["voice"], spec["language"]), ("Ahana", "hi"))
        self.assertEqual(set(spec["actors"].values()), {"Ahana"})

    def test_examples(self):
        for engine in offline_voice.DEFAULTS:
            for lang in ("hi", "en"):
                path = example(engine, lang, self.base)
                items = offline_voice.plan(check(path))
                self.assertEqual(len(items), 8)
                self.assertEqual(items[0]["request"]["lang"], lang)
                if lang == "hi":
                    self.assertIn("कैन", items[0]["request"]["text"])
                    self.assertIn("can", items[0]["caption"])
                with self.assertRaises(FileExistsError):
                    example(engine, lang, self.base)

    def test_bad_requests(self):
        path = example("supertonic3", "hi", self.base)
        for changes in [
            {"tag": "laughs"},
            {"language": "fr"},
            {"pause": -1},
            {"spoken": "only roman"},
            {"spoken": "[हँसी]"},
        ]:
            spec = check(path)
            spec["performance"]["hook"].update(changes)
            with self.assertRaises(ValueError):
                offline_voice.plan(spec)

    def test_cache_and_timing(self):
        path = example("supertonic3", "hi", self.base)
        spec = check(path)
        spec["scenes"] = spec["scenes"][:1]
        spec["performance"] = {"hook": spec["performance"]["hook"]}
        path.write_text(json.dumps(spec))
        fake = Mock(return_value=(np.sin(np.arange(24000) * 0.1), 24000))
        with patch("offline_voice.load", return_value=fake):
            narrate.prepare(path)
            spec["performance"]["hook"]["pause"] = 0.42
            path.write_text(json.dumps(spec))
            narrate.prepare(path)
            self.assertEqual(fake.call_count, 1)
            beat = json.loads((path.parent / "build/beats.json").read_text())[0]
            self.assertEqual(beat["pause"], 0.42)
            self.assertAlmostEqual(beat["speech_end"], 1, places=2)
            spec["performance"]["hook"].update(
                language="en", spoken="Where did this drop come from?"
            )
            path.write_text(json.dumps(spec))
            narrate.prepare(path)
            self.assertEqual(fake.call_count, 2)

    def test_local_maya(self):
        root = self.base / "maya2"
        (root / "voices").mkdir(parents=True)
        (root / "voices/voices.json").write_text(
            json.dumps(
                {"voices": [dict(name="Ahana", mode="named", langs=["hi", "en"])]}
            )
        )
        torch = Mock()
        torch.cuda.get_device_properties.return_value.total_memory = 8 * 1024**3
        api = Mock()
        tts = api.Maya3TTS.from_pretrained.return_value
        tts.generate.return_value = np.zeros(24000)
        with patch.dict(os.environ), patch.dict(
            "sys.modules", torch=torch, maya3=api
        ), patch("offline_voice.sys.platform", "linux"), patch(
            "offline_voice.install", return_value=root
        ) as verify:
            synth = offline_voice.load("maya2")
            verify.assert_called_once_with("maya2")
            self.assertEqual(os.environ["HF_HUB_OFFLINE"], "1")
            self.assertEqual(os.environ["MAYA3_MIMI_DIR"], str(self.base / "mimi"))
            self.assertEqual(os.environ["MAYA3_ECAPA_DIR"], str(self.base / "ecapa"))
            synth("पानी", "Ahana", "hi", 1)
            tts.generate.assert_called_once_with(
                "पानी", voice="Ahana", lang="hi", seed=42
            )
            with self.assertRaises(ValueError):
                synth("Hi", "Unknown", "en", 1)

    def test_offline_integrity(self):
        fixture = {
            "files": {"one": {"size": 3, "digest": hashlib.sha256(b"abc").hexdigest()}}
        }
        with patch.object(install_speech, "ROOT", self.base), patch.object(
            install_speech, "MODELS", dict.fromkeys(["maya2", "mimi", "ecapa"], fixture)
        ), patch("subprocess.run") as run:
            for name in ("maya2", "mimi", "ecapa"):
                folder = self.base / "models" / name
                folder.mkdir(parents=True)
                (folder / "one").write_bytes(b"abc")
            install_speech.install("maya2", True)
            (self.base / "models/ecapa/one").write_bytes(b"bad")
            with self.assertRaises(ValueError):
                install_speech.install("maya2", True)
            run.assert_not_called()

    def test_restore_parts(self):
        path = self.base / "model"
        meta = {"size": 7, "digest": hashlib.sha256(b"abcdefg").hexdigest()}
        with patch.object(install_speech, "PART_SIZE", 4):
            (self.base / "model.part-000").write_bytes(b"abcd")
            with self.assertRaisesRegex(ValueError, "missing or truncated"):
                install_speech.restore(path, meta)
            (self.base / "model.part-001").write_bytes(b"bad")
            with self.assertRaisesRegex(ValueError, "Corrupt"):
                install_speech.restore(path, meta)
            self.assertFalse(path.exists())
            self.assertFalse(list(self.base.glob(".joining-*")))
            (self.base / "model.part-001").write_bytes(b"efg")
            install_speech.restore(path, meta)
            self.assertEqual(path.read_bytes(), b"abcdefg")
            self.assertEqual((self.base / "model.part-000").read_bytes(), b"abcd")
