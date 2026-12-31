"""The consumer-vendored checker must reject bad tokens and stale exports."""
import runpy
import json
import pathlib
import shutil
import subprocess
import sys
import tempfile
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]
token_exports = runpy.run_path(str(ROOT / 'kit/check.py'))['token_exports']


class KitCheckTests(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory()
        self.addCleanup(self.temporary.cleanup)
        self.kit = pathlib.Path(self.temporary.name) / 'kit'
        shutil.copytree(ROOT / 'kit', self.kit, ignore=shutil.ignore_patterns('__pycache__'))

    def run_checker(self, optimized=False):
        flags = ['-O'] if optimized else []
        return subprocess.run([sys.executable, *flags, str(self.kit / 'check.py')],
                              capture_output=True, text=True)

    def assert_rejected(self, message):
        for optimized in (False, True):
            with self.subTest(optimized=optimized):
                result = self.run_checker(optimized)
                self.assertNotEqual(result.returncode, 0, result.stdout)
                self.assertIn(message, result.stderr)
                self.assertNotIn('dot. brand kit valid:', result.stdout)

    def test_valid_vendored_kit_does_not_need_generator(self):
        for optimized in (False, True):
            with self.subTest(optimized=optimized):
                result = self.run_checker(optimized)
                self.assertEqual(result.returncode, 0, result.stderr)
                self.assertIn('dot. brand kit valid:', result.stdout)

    def test_bad_contrast_rejected_even_if_exports_match(self):
        path = self.kit / 'tokens.json'
        tokens = json.loads(path.read_text())
        tokens['colors']['light']['text'] = tokens['colors']['light']['background']
        path.write_text(json.dumps(tokens))
        for name, content in token_exports(tokens).items():
            (self.kit / name).write_text(content)
        self.assert_rejected('contrast: light text on background')

    def test_boolean_spacing_rejected(self):
        path = self.kit / 'tokens.json'
        tokens = json.loads(path.read_text())
        tokens['spacing']['xs'] = True
        path.write_text(json.dumps(tokens))
        for name, content in token_exports(tokens).items():
            (self.kit / name).write_text(content)
        self.assert_rejected('invalid spacing')

    def test_stale_css_rejected(self):
        (self.kit / 'tokens.css').write_text('/* stale */\n')
        self.assert_rejected('stale generated export: tokens.css')

    def test_stale_typescript_rejected(self):
        (self.kit / 'tokens.ts').write_text('// stale\n')
        self.assert_rejected('stale generated export: tokens.ts')

    def test_missing_export_rejected(self):
        (self.kit / 'tokens.css').unlink()
        self.assert_rejected('missing or stale generated export: tokens.css')

    def test_active_svg_rejected(self):
        (self.kit / 'logos/unsafe.svg').write_text(
            '<svg xmlns="http://www.w3.org/2000/svg"><script/></svg>')
        self.assert_rejected('script in SVG: unsafe.svg')

    def test_empty_guideline_rejected(self):
        (self.kit / 'guidelines/copy.md').write_text('   ')
        self.assert_rejected('missing or empty guideline: copy')


if __name__ == '__main__':
    unittest.main()
