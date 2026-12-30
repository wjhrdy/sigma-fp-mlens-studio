#!/usr/bin/env python3
"""Tests for lens_db.json and self-contained out/mlens-studio.html."""
import base64
import gzip
import hashlib
import json
import pathlib
import re
import subprocess
import sys
import tempfile
import unittest

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

STL_SRC = HERE / "assets" / "Leica_6bit_V5C4.stl"


class TestStudio(unittest.TestCase):
    def test_lens_db_valid_and_comprehensive(self):
        db_path = HERE / "lens_db.json"
        self.assertTrue(db_path.is_file(), "lens_db.json missing")
        db = json.loads(db_path.read_text("utf-8"))

        leica_codes = db["leica_codes"]
        proven36 = [c for c in leica_codes if c.get("proven36")]
        self.assertEqual(len(proven36), 36)
        self.assertEqual(len({c["code"] for c in leica_codes}), len(leica_codes))

        lenses = db["lenses"]
        self.assertGreaterEqual(len(lenses), 150, f"expected >=150 lenses, got {len(lenses)}")
        seen_models = set()
        for l in lenses:
            make = l["make"]
            model = l["model"]
            focal = float(l["focal"])
            fnum = float(l["fnum"])
            code = int(l["recommended_code"])
            self.assertTrue(make.isascii() and 1 <= len(make) <= 20, f"bad make: {make!r}")
            self.assertTrue(model.isascii() and 1 <= len(model) <= 60, f"bad model: {model!r}")
            self.assertNotIn(",", make)
            self.assertNotIn(",", model)
            self.assertGreater(focal, 0)
            self.assertGreater(fnum, 0)
            self.assertTrue(1 <= code <= 63, f"bad code: {code}")
            self.assertNotIn(model, seen_models, f"duplicate model: {model}")
            seen_models.add(model)

    def test_build_studio_html_and_embedded_stl_integrity(self):
        import build_studio

        with tempfile.TemporaryDirectory() as td:
            out_html = pathlib.Path(td) / "mlens-studio.html"
            build_studio.build(out_html)
            html = out_html.read_text("utf-8")

            # Attribution & license requirements
            self.assertIn("yukosteel", html)
            self.assertIn("CC BY-NC-SA 4.0", html)
            self.assertIn(
                "https://www.printables.com/model/911935-leica-m-lens-6bit-coding-m-mount-frame-template-wi",
                html,
            )

            # Embedded gzip+base64 STL round-trip matches source byte-for-byte
            m = re.search(r'const STL_GZIP_B64 = "([A-Za-z0-9+/=]+)";', html)
            self.assertIsNotNone(m, "STL_GZIP_B64 missing from HTML")
            decoded = gzip.decompress(base64.b64decode(m.group(1)))
            self.assertEqual(
                hashlib.sha256(decoded).hexdigest(),
                hashlib.sha256(STL_SRC.read_bytes()).hexdigest(),
            )

    def test_studio_js_parser_and_sanitizer_match_c_contract(self):
        """Run the actual JS parser/sanitizer/formatter from mlens-studio.html in Node."""
        import build_studio

        with tempfile.TemporaryDirectory() as td:
            out_html = pathlib.Path(td) / "mlens-studio.html"
            build_studio.build(out_html)
            html = out_html.read_text("utf-8")
            m = re.search(r"<script>\n(.*?)\n// --- Add Lens Database Modal ---", html, re.S)
            self.assertIsNotNone(m)
            js_core = m.group(1)

            probe = js_core + """
const out = {};
out.sanMake = sanitizeAsciiField("Voigtl\\u00e4nder,\\x07\\tCo.  " + "X".repeat(30), 20);
out.sanModel = sanitizeAsciiField("Lens,With\\x01Control " + "Y".repeat(80), 60);
out.fmtZeroFnum = formatNum("0.001", "2.0", 0.01, 99.99, 2);
out.fmtZeroFocal = formatNum("0.04", "50.0", 0.1, 9999.9, 1);
out.fmtSci = formatNum("1e21", "50.0", 0.1, 9999.9, 1);
out.fmtGoodFocal = formatNum("28", "50.0", 0.1, 9999.9, 1);
out.fmtGoodFnum = formatNum("1.45", "2.0", 0.01, 99.99, 2);

const badTxt = [
  "# comment",
  "26abc, Make, Model, 28, 2.0",
  "26, Make, Model, 28mm, 2.0",
  "26, Make, Model, 28, Infinity",
  "26, Make, Model, 0.04, 2.0",
  "26, Make, Model, 28, 0.001",
  "26, Make, Model, 1e21, 2.0",
  "26, Voigtlander, Voigtlander APO-Lanthar 28mm F2, 28.0, 2.0",
].join("\\n");
const p = parseMlensTxt(badTxt);
out.parsedCount = p.entries.length;
out.skippedCount = p.skipped;
out.parsedModel = p.entries[0] ? p.entries[0].model : null;
out.maxBytesConst = typeof MLENS_MAX_BYTES === "number" ? MLENS_MAX_BYTES : 0;
console.log(JSON.stringify(out));
"""
            # Stub localStorage so loadState() runs cleanly in Node
            harness = "const localStorage = { getItem: () => null, setItem: () => {} };\n" + probe
            raw = subprocess.check_output(["node", "-e", harness], text=True)
            res = json.loads(raw)

            self.assertEqual(res["sanMake"], "Voigtlander Co. XXXX")
            self.assertEqual(len(res["sanModel"]), 60)
            self.assertNotIn(",", res["sanModel"])
            self.assertEqual(res["fmtZeroFnum"], "2.0")
            self.assertEqual(res["fmtZeroFocal"], "50.0")
            self.assertEqual(res["fmtSci"], "50.0")
            self.assertEqual(res["fmtGoodFocal"], "28.0")
            self.assertEqual(res["fmtGoodFnum"], "1.45")
            self.assertEqual(res["parsedCount"], 1)
            self.assertEqual(res["skippedCount"], 6)
            self.assertEqual(res["parsedModel"], "Voigtlander APO-Lanthar 28mm F2")
            self.assertGreaterEqual(res["maxBytesConst"], 8188)


if __name__ == "__main__":
    unittest.main()
