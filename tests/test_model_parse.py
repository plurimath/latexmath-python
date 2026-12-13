"""The engine's portable model JSON against the pinned upstream cases."""
import json
from pathlib import Path
import unittest

import latexmath as stage


class ModelParseTests(unittest.TestCase):
    def test_pinned_models(self):
        rows = json.loads(Path(__file__).with_name("model-cases.json").read_text(encoding="utf-8"))
        for row in rows:
            with self.subTest(source=row["input"]):
                self.assertEqual(stage.parse_model_json(row["input"], decimal=row["decimal"]), row["model"])

    def test_native_rejection(self):
        with self.assertRaises(stage.ModelParseError) as error:
            stage.parse_model_json("\\frac{")
        self.assertIsInstance(error.exception.error, dict)
        self.assertTrue(error.exception.error.get("category"))

    def test_input_boundary(self):
        for source in [None, 7, b"x"]:
            with self.assertRaises(TypeError):
                stage.parse_model_json(source)
        with self.assertRaises(UnicodeEncodeError):
            stage.parse_model_json("\ud800")
        with self.assertRaises(ValueError):
            stage.parse_model_json("x\0y")
        with self.assertRaises(ValueError):
            stage.parse_model_json("x", decimal="bad")


if __name__ == "__main__":
    unittest.main()
