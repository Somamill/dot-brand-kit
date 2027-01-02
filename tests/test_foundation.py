"""The generated 2.x foundation must preserve its shared accessibility floor."""
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]


class FoundationTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        for name in ('foundation', 'products', 'scripts', 'Sources'):
            shutil.copytree(ROOT / name, self.root / name)
        shutil.copyfile(ROOT / 'CATALOGUE.md', self.root / 'CATALOGUE.md')

    def run_generator(self, *args, optimized=False):
        flags = ['-O'] if optimized else []
        return subprocess.run([sys.executable, *flags,
                               str(self.root / 'scripts/foundation.py'), *args],
                              capture_output=True, text=True)

    def mutate(self, change):
        path = self.root / 'foundation/tokens.json'
        tokens = json.loads(path.read_text())
        change(tokens)
        path.write_text(json.dumps(tokens))

    def reject(self, message):
        outputs = ('foundation/tokens.css', 'Sources/DotFoundation/DotMetrics.swift',
                   'products/index.json', 'CATALOGUE.md')
        original = {name: (self.root / name).read_bytes() for name in outputs}
        for optimized in (False, True):
            with self.subTest(optimized=optimized):
                result = self.run_generator(optimized=optimized)
                self.assertNotEqual(result.returncode, 0, result.stdout)
                self.assertIn(message, result.stderr)
                self.assertEqual({name: (self.root / name).read_bytes()
                                  for name in outputs}, original)

    def test_current_foundation_valid(self):
        for optimized in (False, True):
            result = self.run_generator('--check', optimized=optimized)
            self.assertEqual(result.returncode, 0, result.stderr)

    def test_body_text_cannot_match_background(self):
        self.mutate(lambda t: t['colors']['light'].update(text=t['colors']['light']['background']))
        self.reject('light text')

    def test_muted_dark_text_cannot_match_surface(self):
        self.mutate(lambda t: t['colors']['dark'].update(secondaryText=t['colors']['dark']['surface']))
        self.reject('dark secondaryText')

    def test_default_accent_action_foreground_contrast(self):
        self.mutate(lambda t: t['colors']['accent'].update(light=t['colors']['onAccent']['light']))
        self.reject('light accent')

    def test_border_invalid_color(self):
        self.mutate(lambda t: t['colors']['light'].update(border='not-a-color'))
        self.reject('light border')

    def test_spacing_must_be_nonnegative(self):
        self.mutate(lambda t: t['spacing'].update(xs=-4))
        self.reject('spacing xs')

    def test_radius_must_be_finite(self):
        self.mutate(lambda t: t['radius'].update(control=float('nan')))
        self.reject('radius control')

    def test_typography_size_rejects_boolean(self):
        self.mutate(lambda t: t['typography'].update(bodySize=True))
        self.reject('typography bodySize')

    def test_line_height_must_be_positive(self):
        self.mutate(lambda t: t['typography'].update(lineHeight=0))
        self.reject('typography lineHeight')

    def test_font_weight_must_be_in_css_range(self):
        self.mutate(lambda t: t['typography'].update(headingWeight=1200))
        self.reject('typography headingWeight')

    def test_shared_native_hit_target_floor(self):
        self.mutate(lambda t: t['interaction'].update(minTarget=20))
        self.reject('minTarget')


if __name__ == '__main__':
    unittest.main()
