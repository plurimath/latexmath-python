"""The extension module's transport queries and envelope contract."""
import json
import unittest

import latexmath as stage
from latexmath import _latexmath_native as extension


class NativeExtensionTests(unittest.TestCase):
    def test_transport_queries(self):
        self.assertEqual(extension.abi_version(), 1)
        self.assertNotEqual(extension.engine_version(), "")

    def test_legacy_envelope_shape(self):
        reply = json.loads(extension.parse_legacy_json("\\frac{a}{b}", "."))
        self.assertIs(reply["ok"], True)
        self.assertEqual(reply["abi_version"], 1)
        self.assertEqual(reply["text"], "\\frac{a}{b}")
        self.assertIn("latex_tree", reply["bound"])
        self.assertIn("model", reply["bound"])

    def test_legacy_refusal_envelope(self):
        reply = json.loads(extension.parse_legacy_json("a}b", "."))
        self.assertIs(reply["ok"], False)
        self.assertEqual(reply["error"]["category"], "parse_error")
        self.assertEqual(reply["error"]["byte_offset"], 1)
        self.assertEqual(reply["error"]["offset_source"], "caller_utf8_bytes")

    def test_model_envelope_shape(self):
        reply = json.loads(extension.parse_model_json("\\frac{a}{b}", "."))
        self.assertIs(reply["ok"], True)
        self.assertEqual(reply["model"]["decimal"], ".")

    def test_python_surface_uses_the_extension(self):
        self.assertIsNotNone(stage._latexmath_native)


if __name__ == "__main__":
    unittest.main()
