"""Tests of the spec contract validator, scripts/check_design.py.

Run from the repository root:

    python3 -m unittest discover -s scripts/tests

The fixtures are small designs under scripts/tests/fixtures/. valid-en and
valid-fr pass; valid-parts-en and valid-parts-fr are the same designs with
their functional requirements split into parts, and pass too. Every rule of
the contract has a mutation of a valid fixture that must make it fail. The
expected JSON outputs of the valid fixtures are the conformance files that
another implementation of the contract can compare itself against.
"""

from __future__ import annotations

import contextlib
import io
import json
import re
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(SCRIPTS))

import check_design  # noqa: E402

ROOT = SCRIPTS.parent
FIXTURES = Path(__file__).resolve().parent / "fixtures"
CONTRACT = json.loads((ROOT / "docs" / "spec-contract.json").read_text(encoding="utf-8"))
CODES = [rule["code"] for rule in CONTRACT["rules"]]


def run(argv):
    """Run the validator; return (exit code, JSON result)."""
    out = io.StringIO()
    with contextlib.redirect_stdout(out):
        code = check_design.main([*argv, "--format", "json"])
    return code, json.loads(out.getvalue())


class Copy:
    """A temporary copy of a fixture, edited by a list of operations."""

    def __init__(self, fixture: str, operations=()):
        self.fixture = fixture
        self.operations = operations

    def __enter__(self) -> Path:
        self.tmp = tempfile.TemporaryDirectory()
        project = Path(self.tmp.name) / self.fixture
        shutil.copytree(FIXTURES / self.fixture, project)
        for operation in self.operations:
            kind, rel = operation[0], operation[1]
            path = project / rel
            if kind == "delete":
                path.unlink()
                continue
            text = path.read_text(encoding="utf-8")
            old, new = operation[2], operation[3]
            if text.count(old) != 1:
                raise AssertionError(f"{rel}: {old!r} occurs {text.count(old)} times")
            path.write_text(text.replace(old, new), encoding="utf-8")
        return project

    def __exit__(self, *exc) -> None:
        self.tmp.cleanup()


T = "design/traceability.md"

# The invalid designs are data, so that another implementation of the contract can replay them.
MUTATIONS = json.loads((FIXTURES / "mutations.json").read_text(encoding="utf-8"))
CASES = MUTATIONS["cases"]


def edits(rule: str, index: int = 0):
    """The operations of the n-th blocking case of a rule on the default fixture."""
    cases = [c for c in CASES if c["rule"] == rule and c["expect"] == "blocking" and "fixture" not in c]
    return [tuple(op) for op in cases[index]["operations"]]


S, D = "design/STATE.md", "design/01-scoping.md"
F, Q = "design/02-functional-requirements.md", "design/03-quality-requirements.md"


def blocking(result, rule):
    return [f for f in result["findings"] if f["rule"] == rule and f["severity"] == "blocking"]


class ValidFixtures(unittest.TestCase):

    def check_valid(self, fixture: str) -> None:
        code, result = run(["--project", str(FIXTURES / fixture)])
        self.assertEqual(code, 0, [f for f in result["findings"] if f["severity"] == "blocking"])
        self.assertEqual(result["verdict"], "valid")
        expected = json.loads((FIXTURES / f"{fixture}.expected.json").read_text(encoding="utf-8"))
        self.assertEqual(result, expected, f"regenerate {fixture}.expected.json only after review")

    def test_valid_en(self):
        self.check_valid("valid-en")

    def test_valid_fr(self):
        self.check_valid("valid-fr")

    def test_valid_parts_en(self):
        self.check_valid("valid-parts-en")

    def test_valid_parts_fr(self):
        self.check_valid("valid-parts-fr")

    def test_parts_do_not_change_the_design(self):
        """Split into parts, a design reads the same: only the file and line of its elements move."""
        def without_place(result):
            return [{k: v for k, v in e.items() if k not in ("file", "line")} for e in result["elements"]]
        for lang in ("en", "fr"):
            with self.subTest(lang=lang):
                _, whole = run(["--project", str(FIXTURES / f"valid-{lang}")])
                _, split = run(["--project", str(FIXTURES / f"valid-parts-{lang}")])
                self.assertEqual(without_place(split), without_place(whole))
                self.assertEqual(split["findings"], whole["findings"])
                files = {e["file"] for e in split["elements"]}
                self.assertTrue(any(f.startswith("02-functional-requirements/") for f in files), files)

    def test_matrix_is_stable(self):
        with Copy("valid-en") as project:
            before = (project / T).read_text(encoding="utf-8")
            code, _ = run(["--project", str(project), "--write-matrix"])
            self.assertEqual(code, 0)
            self.assertEqual((project / T).read_text(encoding="utf-8"), before)

    def test_a_marker_of_another_version_alone_is_up_to_date(self):
        operations = [("replace", T, "<!-- spec-contract:matrix:begin 1.1 -->", "<!-- spec-contract:matrix:begin 1.0 -->")]
        with Copy("valid-en", operations) as project:
            code, result = run(["--project", str(project)])
            self.assertEqual(code, 0)
            self.assertNotIn("matrix-stale", {f["rule"] for f in result["findings"]})

    def test_write_matrix_repairs_it(self):
        with Copy("valid-en", edits("matrix-stale")) as project:
            self.assertEqual(run(["--project", str(project)])[0], 1)
            self.assertEqual(run(["--project", str(project), "--write-matrix"])[0], 0)


class EveryRuleFails(unittest.TestCase):
    """Each rule of the catalog has a case that must fail."""

    def test_every_rule_has_a_failing_case(self):
        """A case with the severity of the catalog: warning for a rule marked warning (§ 2.3)."""
        covered = {(case["rule"], case["expect"]) for case in CASES}
        for rule in CONTRACT["rules"]:
            severity = "warning" if rule.get("warning") else "blocking"
            with self.subTest(rule=rule["code"]):
                self.assertIn((rule["code"], severity), covered)

    def test_every_rule_is_implemented(self):
        source = (SCRIPTS / "check_design.py").read_text(encoding="utf-8")
        for code in CODES:
            self.assertIn(f'"{code}"', source, f"{code} is in the contract but never reported")

    def test_mutations(self):
        for case in CASES:
            code, expect = case["rule"], case["expect"]
            operations = [tuple(op) for op in case["operations"]]
            fixture = case.get("fixture", MUTATIONS["fixture"])
            with self.subTest(rule=code, expect=expect, fixture=fixture), Copy(fixture, operations) as project:
                exit_code, result = run(["--project", str(project), *case["args"]])
                found = [f for f in result["findings"] if f["rule"] == code and f["severity"] == expect
                         and f["file"] == case.get("file", f["file"]) and f["line"] == case.get("line", f["line"])]
                self.assertTrue(found, f"{code} did not report {expect}: {result['findings']}")
                self.assertEqual(exit_code, 1 if expect == "blocking" else 0, f"{code}: {result['findings']}")


class GatesAndProfiles(unittest.TestCase):

    def unapproved_g3(self):
        return [("replace", S, "| 2026-01-20 | Approved | QS-2", "| | | QS-2"),
                ("replace", Q, "| Approved | 1.0 | 2026-01-20 |", "| Proposed | 1.0 | 2026-01-20 |"),
                ("replace", Q, "- **Status**: Approved\n- **Characteristic**: Performance",
                 "- **Status**: Proposed\n- **Characteristic**: Performance"),
                ("replace", Q, "- **Status**: Approved\n- **Characteristic**: Interaction",
                 "- **Status**: Proposed\n- **Characteristic**: Interaction")]

    def test_rules_of_a_gate_not_approved_are_pending(self):
        with Copy("valid-en", self.unapproved_g3()) as project:
            code, result = run(["--project", str(project), "--write-matrix"])
            self.assertEqual(code, 0, result["findings"])
            pending = {f["rule"] for f in result["findings"] if f["severity"] == "pending"}
            self.assertIn("qs-measure", pending)

    def test_target_gate_makes_them_blocking(self):
        with Copy("valid-en", self.unapproved_g3()) as project:
            code, result = run(["--project", str(project), "--gate", "G3", "--write-matrix"])
            self.assertEqual(code, 1)
            self.assertTrue(blocking(result, "qs-measure"))

    def test_waiver_naming_a_rule_waives_only_that_rule(self):
        operations = [("replace", S, "QS-2: its measure", "QS-2 qs-measure: its measure")]
        with Copy("valid-en", operations) as project:
            code, result = run(["--project", str(project)])
            self.assertEqual(code, 1)
            self.assertTrue(blocking(result, "field-empty"))
            waived = [f for f in result["findings"] if f["severity"] == "waived"]
            self.assertEqual([f["rule"] for f in waived], ["qs-measure"])

    def test_light_profile_keeps_star_rules_only(self):
        operations = [("replace", S, "| Profile | Product (decision-maker, 2026-01-05) |", "| Profile | Prototype |"),
                      ("replace", F, "- **Rationale**: courts are scarce at peak hours.", "- **Rationale**:"),
                      ("replace", F, "- **Verifies**: UC-2\n", "- **Verifies**: UC-1\n")]
        with Copy("valid-en", operations) as project:
            code, result = run(["--project", str(project)])
            rules = {f["rule"] for f in result["findings"]}
            self.assertNotIn("field-empty", rules)
            self.assertNotIn("uc-has-ac", rules, "UC-2 is Should: a light profile asks AC of Must only")
            self.assertTrue(blocking(result, "matrix-stale"))
            self.assertEqual(code, 1)


class Parts(unittest.TestCase):
    """A deliverable split into parts (spec contract § 3.1)."""

    P2 = "design/02-functional-requirements/02-cancellation.md"

    def test_threshold_in_a_part_takes_the_gate_of_its_deliverable(self):
        operations = [("replace", self.P2, '  Then the court "C1" is free on 2026-03-10 at 18:00\n```\n',
                       '  Then the court "C1" is free on 2026-03-10 at 18:00\n```\n\n'
                       "| Event | Delay |\n|---|---|\n| Late cancellation | [threshold to be set] |\n")]
        with Copy("valid-parts-en", operations) as project:
            code, result = run(["--project", str(project)])
            found = blocking(result, "threshold-has-od")
            self.assertEqual([(f["file"], f["line"], f["gate"]) for f in found],
                             [("02-functional-requirements/02-cancellation.md", 40, "G2")])
            self.assertEqual(code, 1)

    def test_an_unlisted_part_is_still_read(self):
        operations = [("replace", "design/02-functional-requirements.md",
                       "- [Cancellation](02-functional-requirements/02-cancellation.md): UC-2 and its criterion.\n", "")]
        with Copy("valid-parts-en", operations) as project:
            code, result = run(["--project", str(project)])
            self.assertEqual(code, 0, result["findings"])
            self.assertIn("UC-2", {e["id"] for e in result["elements"]})

    def test_a_subfolder_is_not_read(self):
        with Copy("valid-parts-en") as project:
            nested = project / "design" / "02-functional-requirements" / "draft"
            nested.mkdir()
            (nested / "notes.md").write_text("### UC-1 — Book a court\n", encoding="utf-8")
            code, result = run(["--project", str(project)])
            self.assertEqual(code, 0, result["findings"])
            self.assertEqual(result["summary"]["warning"], 0)


class FieldValues(unittest.TestCase):
    """Where the value of a field ends (spec contract § 4, rule 3)."""

    RULE = ("- **Rule**: When a member books a slot, the system must refuse it if the court is "
            "already held for that slot.\n")
    E1 = ("  - BR-1.E1 (nominal) — Given court C1 free at 18:00, when Alice books it, "
          "then the booking succeeds.\n")

    def findings_of(self, operations, rule):
        with Copy("valid-en", operations) as project:
            code, result = run(["--project", str(project)])
            return code, [f for f in result["findings"] if f["rule"] == rule and f.get("element") == "BR-1"]

    def test_an_indented_table_continues_a_field(self):
        table = "- **Rule**:\n  | Court | Slot | Outcome |\n  |---|---|---|\n  | held | same | refused |\n"
        code, found = self.findings_of([("replace", F, self.RULE, table)], "field-empty")
        self.assertEqual(found, [])
        self.assertEqual(code, 0)

    def test_an_indented_table_in_an_example_keeps_the_examples_after_it(self):
        table = self.E1 + "    | Court | Time |\n    |---|---|\n    | C1 | 18:00 |\n"
        code, found = self.findings_of([("replace", F, self.E1, table)], "br-must-complete")
        self.assertEqual(found, [])
        self.assertEqual(code, 0)

    def test_a_table_at_the_margin_after_a_blank_line_ends_the_field(self):
        operations = [("replace", F, "- **Use cases**: UC-1\n\n### BR-2 ",
                       "- **Use cases**: UC-1\n\n| Court | Slot |\n|---|---|\n| C1 | 18:00 |\n\n### BR-2 ")]
        with Copy("valid-en", operations) as project:
            code, result = run(["--project", str(project)])
            self.assertEqual(code, 0, result["findings"])


class ExitCodes(unittest.TestCase):

    def test_missing_spec_format_is_3(self):
        with Copy("valid-en", [("replace", "design.config.yaml", "spec_format: 1\n", "")]) as project:
            code, result = run(["--project", str(project)])
            self.assertEqual(code, 3)
            self.assertEqual(result["verdict"], "error")

    def test_unknown_spec_format_is_3(self):
        with Copy("valid-en", [("replace", "design.config.yaml", "spec_format: 1", "spec_format: 2")]) as project:
            self.assertEqual(run(["--project", str(project)])[0], 3)

    def test_no_configuration_is_3(self):
        with Copy("valid-en") as project:
            self.assertEqual(run([str(project / "design")])[0], 3)

    def test_explicit_config(self):
        with Copy("valid-en") as project:
            code, _ = run([str(project / "design"), "--config", str(project / "design.config.yaml")])
            self.assertEqual(code, 0)

    def test_missing_directory_is_2(self):
        with Copy("valid-en", [("replace", "design.config.yaml", "output_dir: design", "output_dir: nowhere")]) as project:
            self.assertEqual(run(["--project", str(project)])[0], 2)

    def test_unknown_language_is_2(self):
        with Copy("valid-en", [("replace", "design.config.yaml", "language: en", "language: de")]) as project:
            self.assertEqual(run(["--project", str(project)])[0], 2)


class Gherkin(unittest.TestCase):

    contract = check_design.load_contract()

    def errors(self, text: str):
        _, errors = check_design.parse_gherkin(text.strip("\n").splitlines(), "AC-1", self.contract)
        return " | ".join(message for _, message in errors)

    def test_valid(self):
        self.assertEqual(self.errors("@AC-1\nScenario: s\n  Given a\n  When b\n  Then c\n  But d"), "")

    def test_rejections(self):
        cases = {
            "# language: fr\n@AC-1\nScenario: s\n  Given a\n  When b\n  Then c": "language",
            "@AC-1\nScenario Outline: s\n  Given a\n  When b\n  Then c": "subset",
            "@AC-1\nBackground:\n  Given a\nScenario: s\n  When b\n  Then c": "subset",
            "@AC-1\nScenario: s\n  Soit a\n  When b\n  Then c": "English",
            "@AC-1\nScenario: s\n  When b\n  Given a\n  Then c": "Given…",
            "@AC-1\nScenario: s\n  Given a\n  When b\n  Then c\nScenario: t\n  Given a": "more than one",
            "@AC-2\nScenario: s\n  Given a\n  When b\n  Then c": "@AC-1",
            "@AC-1 @BR-3\nScenario: s\n  Given a\n  When b\n  Then c": "Verifies",
            "@AC-1\nScenario: s\n  Given a\n  When b\n  Then c\n    \"\"\"\n    text": "not closed",
            "@AC-1\nScenario: s\n  And a\n  When b\n  Then c": "first step",
        }
        for text, expected in cases.items():
            with self.subTest(expected=expected):
                self.assertIn(expected, self.errors(text))


class ContractConsistency(unittest.TestCase):
    """The contract, the templates, the sheet and the checklists say the same thing."""

    contract = check_design.load_contract()

    def tree(self, lang: str) -> Path:
        return ROOT if lang == "en" else ROOT / "fr"

    def test_templates_match_the_contract(self):
        for lang in ("en", "fr"):
            for prefix, spec in self.contract.elements.items():
                if prefix == "ADR":
                    continue
                path = self.tree(lang) / "templates" / spec["file"]
                doc = check_design.Doc(spec["file"], path.read_text(encoding="utf-8"))
                with self.subTest(lang=lang, prefix=prefix):
                    if spec["form"] == "row":
                        heading = next(h for h in doc.headings if f"(`{prefix}-n`)" in h[2])
                        table = doc.first_table_after(heading[0])
                        self.assertTrue(check_design.header_matches(table.header, spec["columns"], lang))
                        cells = table.header
                        for cell, column in zip(cells, spec["columns"]):
                            self.assertTrue(check_design.header_norm(cell).startswith(
                                check_design.header_norm(column["labels"][lang][0])), cell)
                    else:
                        start = next(h[0] for h in doc.headings if h[2].startswith(f"{prefix}-1 — "))
                        end = doc.next_heading(start, 3)
                        labels = [m.group("label") for m in
                                  (check_design.FIELD.match(line) for line in doc.lines[start + 1:end]) if m]
                        expected = [f["labels"][lang][0] for f in spec["fields"]]
                        self.assertEqual(labels, expected)
            adr = check_design.Doc("adr.md", (self.tree(lang) / "templates" / "adr.md").read_text(encoding="utf-8"))
            self.assertTrue(check_design.header_matches(adr.tables[0].header,
                                                        self.contract.elements["ADR"]["header"], lang))
            label = self.contract.elements["ADR"]["fields"][0]["labels"][lang][0]
            self.assertIn(f"- **{label}**", adr.text)

    def test_template_matrix_is_the_empty_matrix(self):
        for lang in ("en", "fr"):
            text = (self.tree(lang) / "templates" / "traceability.md").read_text(encoding="utf-8")
            self.assertIn(check_design.build_matrix(None, lang, self.contract), text)

    def test_template_config_declares_the_format(self):
        for lang in ("en", "fr"):
            config = check_design.read_config(self.tree(lang) / "templates" / "design.config.yaml")
            self.assertEqual(config["spec_format"], str(self.contract.spec_format))

    def test_sheet_lists_the_rule_catalog(self):
        for lang in ("en", "fr"):
            text = (self.tree(lang) / "docs" / "spec-contract.md").read_text(encoding="utf-8")
            rows = re.findall(r"^\| `([a-z-]+)` \|\s*([^|]*?)\s*\|\s*([^|]*?)\s*\|", text, flags=re.M)
            listed = {code: (gate.strip(), star.strip()) for code, gate, star in rows}
            for rule in self.contract.data["rules"]:
                with self.subTest(lang=lang, rule=rule["code"]):
                    self.assertIn(rule["code"], listed)
                    gate, star = listed[rule["code"]]
                    expected_gate = rule["gate"] or "—"
                    if rule["gate"] == "element":
                        expected_gate = {"en": "of the element", "fr": "de l'élément"}[lang]
                    self.assertEqual(gate, expected_gate)
                    self.assertEqual(star, "★" if rule["star"] else "")

    def test_checklists_cite_existing_rules(self):
        gate_rules = {r["code"] for r in self.contract.data["rules"] if r["gate"] is not None}
        for lang in ("en", "fr"):
            cited = set()
            for path in sorted((self.tree(lang) / "docs").glob("[01][0-9]-*.md")):
                text = path.read_text(encoding="utf-8")
                for line in text.splitlines():
                    if "*machine" not in line:
                        continue
                    after = line.split("*machine", 1)[1].split("*judg", 1)[0].split("*jugement", 1)[0]
                    for code in re.findall(r"`([a-z][a-z0-9-]*)`", after):
                        with self.subTest(lang=lang, file=path.name, code=code):
                            self.assertIn(code, self.contract.rules)
                        cited.add(code)
            with self.subTest(lang=lang):
                self.assertEqual(sorted(gate_rules - cited), [], "rules tied to a gate that no checklist cites")


if __name__ == "__main__":
    unittest.main()
