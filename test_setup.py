import hashlib
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch, call

import install_speech
import setup_studio


class SetupTests(unittest.TestCase):
    def test_detection(self):
        with patch("setup_studio.sys.platform", "linux"), patch(
            "setup_studio.sys.version_info", (3, 12)
        ), patch("subprocess.check_output") as query:
            for version, memory, expected in [
                ("12.8", "8192", True),
                ("13.0", "24576", True),
                ("12.7", "8192", False),
                ("12.8", "4096", False),
                ("unknown", "8192", False),
            ]:
                query.side_effect = [f"CUDA Version: {version}", memory]
                self.assertEqual(setup_studio.compatible(), expected)
            query.side_effect = FileNotFoundError()
            self.assertFalse(setup_studio.compatible())

    def test_auto_installs_only_on_gpu(self):
        with patch("setup_studio.fetch"), patch("setup_studio.install") as install, patch(
            "setup_studio.compatible"
        ) as gpu, patch("setup_studio.venv.create"), patch("subprocess.run") as run:
            gpu.return_value = False
            setup_studio.setup("auto")
            install.assert_called_once_with("supertonic3")
            self.assertEqual(run.call_count, 1)
            gpu.return_value = True
            setup_studio.setup("auto")
            self.assertEqual(install.call_args, call("maya2", download=True))
            self.assertEqual(run.call_args.args[0][-1], "requirements-maya2.txt")

    def test_offline_missing_and_verified_download(self):
        spec = dict(repo="org/model", revision="pinned", files={
            "one": dict(size=3, digest=hashlib.sha256(b"abc").hexdigest())
        })
        with tempfile.TemporaryDirectory() as tmp, patch.object(
            install_speech, "ROOT", Path(tmp)
        ), patch.object(install_speech, "MODELS", {"mimi": spec}), patch(
            "subprocess.run"
        ) as run:
            path = Path(tmp) / "models/mimi/one"
            with self.assertRaises(FileNotFoundError):
                install_speech.install("mimi")
            run.assert_not_called()
            def transfer(args, check):
                self.assertTrue(check)
                self.assertEqual(args[-1], "https://huggingface.co/org/model/resolve/pinned/one")
                Path(args[-2]).write_bytes(b"bad")
            run.side_effect = transfer
            with self.assertRaises(ValueError):
                install_speech.install("mimi", download=True)
            self.assertFalse(path.exists())
            path.with_name("one.partial").write_bytes(b"abc")
            install_speech.install("mimi", download=True)
            install_speech.install("mimi", check=True)
            self.assertEqual(path.read_bytes(), b"abc")
            self.assertEqual(run.call_count, 1)
