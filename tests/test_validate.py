import io
import unittest
from contextlib import redirect_stdout
from unittest.mock import patch

from scripts import validate


class ValidateTests(unittest.TestCase):
    @patch.object(validate, "os")
    @patch.object(validate.tempfile, "mkdtemp", return_value=".")
    @patch.object(validate.shutil, "which", return_value="ffmpeg")
    @patch.object(validate, "build_fixtures", return_value=(None, None, None))
    @patch.object(validate, "smoke", side_effect=[[], ["example failed"]])
    def test_smoke_reports_version_once_before_recipe_results(self, *_):
        output = io.StringIO()
        with patch.object(validate.subprocess, "run") as run, redirect_stdout(output):
            run.return_value.stdout = "ffmpeg version 7.1\nbuild details\n"
            status = validate.main(["validate.py", "--smoke", "extract-audio", "trim-lossless"])

        self.assertEqual(status, 1)
        lines = output.getvalue().splitlines()
        self.assertEqual(lines[0], "ffmpeg version 7.1")
        self.assertEqual(lines.count(lines[0]), 1)
        self.assertNotIn("build details", lines)
        self.assertIn("extract-audio.md (smoke-tested)", lines[1])
        self.assertTrue(lines[2].startswith("FAIL "))
        self.assertIn("trim-lossless.md", lines[2])
        run.assert_called_once()
        self.assertEqual(run.call_args.args[0], ["ffmpeg", "-version"])

    @patch.object(validate.tempfile, "mkdtemp", return_value=".")
    @patch.object(validate.shutil, "which", return_value=None)
    def test_structure_only_and_missing_ffmpeg_do_not_probe_version(self, *_):
        output = io.StringIO()
        with patch.object(validate.subprocess, "run") as run, redirect_stdout(output):
            self.assertEqual(validate.main(["validate.py", "extract-audio"]), 0)
            self.assertEqual(validate.main(["validate.py", "--smoke"]), 2)
        run.assert_not_called()
        self.assertIn("--smoke needs ffmpeg on PATH", output.getvalue())
