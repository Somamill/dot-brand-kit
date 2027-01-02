"""The web foundation must follow the same interaction tokens as the native kit."""
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]


class WebInteractionTests(unittest.TestCase):
    def test_generated_web_interaction_roles_follow_changed_canonical_values(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            for name in ('foundation', 'products', 'scripts', 'Sources'):
                shutil.copytree(ROOT / name, root / name)
            shutil.copyfile(ROOT / 'CATALOGUE.md', root / 'CATALOGUE.md')
            path = root / 'foundation/tokens.json'
            tokens = json.loads(path.read_text())
            tokens['interaction'].update(minTarget=52, focusWidth=4)
            path.write_text(json.dumps(tokens))
            subprocess.run([sys.executable, str(root / 'scripts/foundation.py')],
                           check=True, capture_output=True, text=True)
            css = (root / 'foundation/tokens.css').read_text()
            swift = (root / 'Sources/DotFoundation/DotMetrics.swift').read_text()
            self.assertIn('--dot-minTarget: 52px;', css)
            self.assertIn('--dot-focusWidth: 4px;', css)
            self.assertIn('minimumTarget: Double = 52', swift)
            subprocess.run([sys.executable, str(root / 'scripts/foundation.py'), '--check'],
                           check=True, capture_output=True, text=True)

    def test_invalid_interaction_dimensions_do_not_change_outputs(self):
        for key, value in (('focusWidth', 1), ('minTarget', 20),
                           ('focusWidth', True), ('focusWidth', float('inf'))):
            with self.subTest(key=key, value=value), tempfile.TemporaryDirectory() as directory:
                root = Path(directory)
                for name in ('foundation', 'products', 'scripts', 'Sources'):
                    shutil.copytree(ROOT / name, root / name)
                shutil.copyfile(ROOT / 'CATALOGUE.md', root / 'CATALOGUE.md')
                path = root / 'foundation/tokens.json'
                output = root / 'foundation/tokens.css'
                before = output.read_bytes()
                tokens = json.loads(path.read_text())
                tokens['interaction'][key] = value
                path.write_text(json.dumps(tokens))
                for flags in ([], ['-O']):
                    result = subprocess.run([sys.executable, *flags, str(root / 'scripts/foundation.py')],
                                            capture_output=True, text=True)
                    self.assertNotEqual(result.returncode, 0)
                    self.assertEqual(output.read_bytes(), before)

    def test_controls_consume_exported_roles_in_both_hit_target_axes(self):
        css = (ROOT / 'foundation/components.css').read_text()
        self.assertIn('min-block-size: var(--dot-minTarget, 44px);', css)
        self.assertIn('min-inline-size: var(--dot-minTarget, 44px);', css)
        self.assertIn('outline: var(--dot-focusWidth, 2px) solid var(--dot-accent);', css)


if __name__ == '__main__':
    unittest.main()
