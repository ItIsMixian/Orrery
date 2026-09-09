from __future__ import annotations

import hashlib
import re
from pathlib import Path
import sys
import unittest
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "packages/project-orrery-core/src"))
from project_orrery_core.planning_context import _plan_blocks


BLOCK = ('<a id="package-A"></a>\n### Package A: Example\n\n'
         'Package ID: A\nPurpose: Preserve exact source identity.\n'
         'Related decisions: [Decision](../decisions/0001-example.md)\n')


def variants(text):
    yield "lf", text
    yield "crlf", text.replace("\n", "\r\n")
    yield "mixed", "".join(line + ("\r\n" if index % 2 else "\n")
                           for index, line in enumerate(text.splitlines()))


def heading_variants(text):
    yield from variants(text)
    untitled = re.sub(r"^(### Package [A-Za-z0-9._-]+): [^\n]+", r"\1", text, flags=re.M)
    for name, raw in variants(untitled):
        yield "untitled-" + name, raw


class PlanPackageLineEndingTests(unittest.TestCase):
    def setUp(self):
        self.process_guard = mock.patch("subprocess.run", side_effect=AssertionError("pure parser launched process"))
        self.process_guard.start()
        self.addCleanup(self.process_guard.stop)

    def test_lf_crlf_and_mixed_are_equivalent_without_mutating_source(self):
        expected = {"A": {"purpose": "Preserve exact source identity.", "anchor": "package-A",
                          "title": "Example", "decision_links": "[Decision](../decisions/0001-example.md)"}}
        source_hashes = set()
        for name, raw in variants(BLOCK):
            with self.subTest(name=name):
                original = raw.encode("utf-8")
                source_hashes.add(hashlib.sha256(original).hexdigest())
                self.assertEqual(_plan_blocks(raw), expected)
                self.assertEqual(raw.encode("utf-8"), original)
        self.assertEqual(len(source_hashes), 3)

    def test_fenced_fake_blocks_do_not_define_or_duplicate_packages(self):
        fake = BLOCK.replace("package-A", "package-FAKE").replace("Package A:", "Package FAKE:").replace("Package ID: A", "Package ID: FAKE")
        for name, raw in heading_variants("```markdown\n" + fake + BLOCK + "```\n" + BLOCK):
            with self.subTest(name=name):
                self.assertEqual(set(_plan_blocks(raw)), {"A"})
                self.assertEqual(_plan_blocks(raw)["A"]["purpose"], _plan_blocks(BLOCK)["A"]["purpose"])
        for name, raw in heading_variants("```markdown\n" + fake + "```\n"):
            with self.subTest(name=name):
                self.assertEqual(_plan_blocks(raw), {})

    def test_duplicate_blocks_and_duplicate_ids_are_rejected(self):
        for invalid in (BLOCK + BLOCK, BLOCK.replace("Package ID: A", "Package ID: A\nPackage ID: A")):
            for name, raw in heading_variants(invalid):
                with self.subTest(name=name, invalid=invalid), self.assertRaisesRegex(ValueError, "ambiguous-block"):
                    _plan_blocks(raw)

    def test_adjacent_distinct_packages_are_both_read(self):
        second = BLOCK.replace("package-A", "package-B").replace("Package A:", "Package B:").replace("Package ID: A", "Package ID: B")
        expected = {**_plan_blocks(BLOCK), **_plan_blocks(second)}
        for name, raw in variants(BLOCK + second):
            with self.subTest(name=name):
                self.assertEqual(_plan_blocks(raw), expected)

    def test_untitled_adjacent_packages_and_mixed_headings(self):
        untitled = BLOCK.replace("Package A: Example", "Package A")
        second = untitled.replace("package-A", "package-B").replace("Package A", "Package B").replace("Package ID: A", "Package ID: B")
        for first in (BLOCK, untitled):
            for last in (second, second.replace("Package B\n", "Package B: Second\n")):
                for name, raw in variants(first + last):
                    with self.subTest(name=name, first=first, last=last):
                        self.assertEqual(_plan_blocks(raw), {**_plan_blocks(first), **_plan_blocks(last)})
                        self.assertEqual(_plan_blocks(raw)["A"]["title"], "A" if first == untitled else "Example")

    def test_signed_q4_fragment_preserves_purpose_and_raw_bytes(self):
        # Exact declaration from debt-closeout.md at 279800f; no Git or live source reads.
        fragment = ('<a id="package-Q4"></a>\n### Package Q4\n\n'
                    'Package ID: Q4\nPurpose: 按需读取相关任务变化并安全核对登记，使正式记录可以进入当前观测台。\n')
        for name, raw in variants(fragment):
            with self.subTest(name=name):
                original = raw.encode("utf-8")
                source_hash = hashlib.sha256(original).hexdigest()
                self.assertEqual(_plan_blocks(raw), {"Q4": {
                    "purpose": "按需读取相关任务变化并安全核对登记，使正式记录可以进入当前观测台。",
                    "anchor": "package-Q4", "title": "Q4", "decision_links": ""}})
                self.assertEqual(raw.encode("utf-8"), original)
                self.assertEqual(hashlib.sha256(raw.encode("utf-8")).hexdigest(), source_hash)

    def test_non_package_anchor_does_not_end_body(self):
        invalid = BLOCK + '<a id="notes"></a>\nPurpose: Duplicate remains in the same body.\n'
        for name, raw in heading_variants(invalid):
            with self.subTest(name=name), self.assertRaisesRegex(ValueError, "ambiguous-block"):
                _plan_blocks(raw)

    def test_wrong_id_and_anchor_are_rejected(self):
        for invalid in (BLOCK.replace("Package ID: A", "Package ID: B"),
                        BLOCK.replace('id="package-A"', 'id="package-B"')):
            for name, raw in heading_variants(invalid):
                with self.subTest(name=name, invalid=invalid), self.assertRaisesRegex(ValueError, "ambiguous-block"):
                    _plan_blocks(raw)

    def test_missing_or_duplicate_purpose_is_rejected(self):
        purpose = "Purpose: Preserve exact source identity.\n"
        for invalid in (BLOCK.replace(purpose, ""), BLOCK.replace(purpose, purpose + purpose)):
            for name, raw in heading_variants(invalid):
                with self.subTest(name=name, invalid=invalid), self.assertRaisesRegex(ValueError, "ambiguous-block"):
                    _plan_blocks(raw)

    def test_isolated_carriage_return_in_id_is_not_normalized(self):
        with self.assertRaisesRegex(ValueError, "ambiguous-block"):
            _plan_blocks(BLOCK.replace("Package ID: A", "Package ID: A\rB"))


if __name__ == "__main__":
    unittest.main()
