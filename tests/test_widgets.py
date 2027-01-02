import copy
import importlib.util
import json
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("check_widgets", ROOT / "scripts/check_widgets.py")
checker = importlib.util.module_from_spec(spec)
spec.loader.exec_module(checker)


class WidgetContractTests(unittest.TestCase):
    def setUp(self):
        self.data = json.loads((ROOT / "fixtures/widget-evidence.json").read_text())

    def test_candidate_fixture(self):
        checker.validate(self.data)

    def test_static_launch_all_states(self):
        for rule in self.data["states"].values():
            rule["primaryAction"] = "open_app"
            rule["labelKey"] = "widget.play"
        self.data["refresh"] = "none"
        checker.validate(self.data)

    def test_private_field_and_unknown_data(self):
        for field in ["title", "score", "photo", "progress", "account"]:
            with self.subTest(field=field):
                broken = copy.deepcopy(self.data)
                broken["states"]["ready"]["display"].append(field)
                with self.assertRaises(ValueError):
                    checker.validate(broken)
        self.data["states"]["ready"]["privateValue"] = "synthetic"
        with self.assertRaises(ValueError):
            checker.validate(self.data)

    def test_stale_and_empty_cannot_resume(self):
        for state in ["stale", "empty"]:
            broken = copy.deepcopy(self.data)
            broken["states"][state]["primaryAction"] = "resume_playback"
            with self.assertRaises(ValueError):
                checker.validate(broken)

    def test_action_requires_explicit_tap_and_fresh_resolution(self):
        for field in ["explicitTap", "resolveAtExecution"]:
            broken = copy.deepcopy(self.data)
            broken["states"]["ready"][field] = False
            with self.assertRaises(ValueError):
                checker.validate(broken)

    def test_no_native_claim_from_web_or_missing_host(self):
        self.data["platform"] = "web"
        with self.assertRaises(ValueError):
            checker.validate(self.data)
        self.data["surface"] = "in_app"
        checker.validate(self.data)
        self.data["surface"] = "unavailable"
        with self.assertRaises(ValueError):
            checker.validate(self.data)
        self.data["status"] = "pending"
        self.data["refresh"] = "none"
        self.data["states"] = {}
        self.data["layout"] = {"compact": False, "expanded": False}
        self.data["locales"] = []
        self.data["evidence"]["source"] = "missing"
        self.data["receipts"] = {}
        checker.validate(self.data)

    def test_verified_requires_every_check(self):
        self.data["status"] = "verified"
        with self.assertRaises(ValueError):
            checker.validate(self.data)
        self.data["evidence"] = {key: "verified" for key in self.data["evidence"]}
        with self.assertRaises(ValueError):
            checker.validate(self.data)
        self.data["locales"] = sorted(checker.LANGUAGES)
        with self.assertRaises(ValueError):
            checker.validate(self.data)
        self.data["receipts"] = {key: "synthetic-" + key.lower() for key in self.data["evidence"]}
        checker.validate(self.data)
        self.data["evidence"]["hostLifecycle"] = "not_applicable"
        self.data["receipts"].pop("hostLifecycle")
        with self.assertRaises(ValueError):
            checker.validate(self.data)

    def test_layout_and_locale(self):
        self.data["layout"]["compact"] = False
        with self.assertRaises(ValueError):
            checker.validate(self.data)
        self.data["layout"]["compact"] = True
        self.data["locales"] = ["ar"]
        with self.assertRaises(ValueError):
            checker.validate(self.data)
        self.data["locales"] = ["en", "en"]
        with self.assertRaises(ValueError):
            checker.validate(self.data)

    def test_no_periodic_refresh(self):
        self.data["refresh"] = "periodic"
        with self.assertRaises(ValueError):
            checker.validate(self.data)


if __name__ == "__main__":
    unittest.main()
