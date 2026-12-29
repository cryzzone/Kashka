import hashlib
import io
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import setup_kashka as setup


DATA = b"abcdefgh"
POINTER = b"version https://git-lfs.github.com/spec/v1\n"


def response(data, start=None):
    stream = io.BytesIO(data)
    stream.status = 200 if start is None else 206
    stream.headers = {}
    if start is not None:
        stream.headers["Content-Range"] = f"bytes {start}-7/8"
    return stream


class DownloadTests(unittest.TestCase):
    def setUp(self):
        root = Path(self.enterContext(tempfile.TemporaryDirectory()))
        (root / "config.json").touch()
        self.model = root / "model.safetensors"
        self.model.write_bytes(POINTER)
        self.part = root / "model.safetensors.part"
        self.enterContext(patch.multiple(setup, MODEL=self.model, SIZE=len(DATA),
                                         SHA=hashlib.sha256(DATA).hexdigest()))
        self.open = self.enterContext(patch.object(setup, "urlopen"))

    def test_zip_then_offline(self):
        self.open.return_value = response(DATA)
        setup.ensure_model()
        setup.ensure_model()
        self.open.assert_called_once()
        self.assertEqual(self.open.call_args.args[0].full_url, setup.HF_URL)
        self.assertEqual(self.model.read_bytes(), DATA)

    def test_timeout_and_retry_on_next_launch(self):
        self.open.side_effect = [response(DATA[:3]), TimeoutError(), response(DATA[3:], 3)]
        with self.assertRaises(SystemExit):
            setup.ensure_model()
        self.assertEqual(self.model.read_bytes(), POINTER)
        self.assertEqual(self.part.read_bytes(), DATA[:3])
        setup.ensure_model()
        requests = [call.args[0] for call in self.open.call_args_list]
        self.assertEqual([r.full_url for r in requests],
                         [setup.HF_URL, setup.GITHUB_URL, setup.HF_URL])
        self.assertEqual([r.get_header("Range") for r in requests], [None, "bytes=3-", "bytes=3-"])
        self.assertEqual(self.model.read_bytes(), DATA)
        self.assertFalse(self.part.exists())

    def test_timeout_falls_back_when_range_ignored(self):
        self.part.write_bytes(DATA[:2])
        self.open.side_effect = [TimeoutError(), response(DATA)]
        setup.ensure_model()
        self.assertEqual(self.model.read_bytes(), DATA)

    def test_bad_hash_never_installed(self):
        self.open.side_effect = [response(b"bad data"), response(b"bad data")]
        with self.assertRaises(SystemExit):
            setup.ensure_model()
        self.assertEqual(self.model.read_bytes(), POINTER)
        self.assertFalse(self.part.exists())
