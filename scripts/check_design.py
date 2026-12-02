#!/usr/bin/env python3
"""Validate a design directory against the guide's spec contract.

The spec contract (docs/spec-contract.md, its data in docs/spec-contract.json)
makes the deliverables of a design directory readable by a tool: where each
element is defined, how its identifier, status, fields and links are written,
and which rules of the method hold without judgment. This script is its
reference validator. It uses the Python standard library only.

Usage:

    python3 scripts/check_design.py --project PROJECT_DIR
    python3 scripts/check_design.py DESIGN_DIR --config PROJECT_DIR/design.config.yaml
    python3 scripts/check_design.py --project PROJECT_DIR --gate G2 --format json
    python3 scripts/check_design.py --project PROJECT_DIR --write-matrix

A deliverable NN-name.md may be split into parts: the *.md files of the
folder NN-name/, read in alphabetical order after it. The entry file lists
each part with a link; its blocks may sit in the entry file or in any part.

A rule tied to a gate is blocking once that gate is recorded as approved in
STATE.md, or when --gate names that gate or a later one; until then, what it
finds is reported as pending. A waiver recorded on the gate turns a finding
into a waived one. A rule that is not marked with a star does not apply in a
light profile (Prototype, every gate but G12).

The validator proves form, links and executability: each acceptance criterion
is one valid English Gherkin scenario in its canonical form. It does not run
the scenarios, and it does not judge meaning: that stays with the gates and
the critical reviewer.

Exit codes:

    0  valid: no blocking finding
    1  invalid: at least one blocking finding
    2  input error: unreadable directory, configuration or contract
    3  format error: spec_format missing, or not supported by this validator
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from dataclasses import dataclass, field
from pathlib import Path
from typing import Dict, List, Optional, Tuple
from urllib.parse import unquote

ROOT = Path(__file__).resolve().parent.parent
CONTRACT_PATH = ROOT / "docs" / "spec-contract.json"

EXIT_VALID, EXIT_INVALID, EXIT_INPUT, EXIT_FORMAT = 0, 1, 2, 3

SPACES = re.compile(r"[ \t\u00a0\u202f]+")
LEADING_EMPHASIS = re.compile(r"^[\s*_`]+")
PAREN = re.compile(r"\([^)]*\)")
PLACEHOLDER = re.compile(r"<[^>]*>")
EMPTY_CHARS = re.compile(r"[\s*_`—–\-….]+")
FENCE_OPEN = re.compile(r"^ {0,3}(?P<mark>`{3,}|~{3,})\s*(?P<info>[^`\s]*)")
HEADING = re.compile(r"^(#{1,6})\s+(.*?)\s*#*\s*$")
SEPARATOR_CELL = re.compile(r"^:?-{3,}:?$")
DATE = re.compile(r"^\d{4}-\d{2}-\d{2}")
GATE_CELL = re.compile(r"^G(\d{1,2})$")
FIELD = re.compile(
    r"^- \*\*(?P<label>[^*]+?)\*\*(?:[ \u00a0]*\((?P<hint>[^)]*)\))?"
    r"[ \u00a0\u202f]*:[ \u00a0\u202f]?(?P<value>.*)$"
)
EXAMPLE = re.compile(
    r"^- (?P<id>[A-Z]+-\d+\.E\d+) \((?P<kind>[^)]+)\)[ \u00a0]*[—–-][ \u00a0]*(?P<text>.*)$"
)
DEFINITION = re.compile(r"^(?P<id>[A-Z]+-\d+)\s+—\s+(?P<title>\S.*)$")
LOOSE_DEFINITION = re.compile(r"^(?P<id>[A-Z]+-\d+)\b")
ANY_ID = re.compile(r"(?<![\w.\-/])(?P<prefix>[A-Z]{1,4})-(?P<num>\d+)(?![\w\-])")
WAIVER = re.compile(r"^(?P<id>[A-Z]+-\d+)(?:\s+(?P<rule>[a-z][a-z0-9-]*))?\s*:\s*(?P<reason>\S.*)$")
STEP = re.compile(r"^(?P<keyword>Given|When|Then|And|But|\*)\s+(?P<text>\S.*)$")
INLINE_LINK = re.compile(r"\[[^\]]*\]\(\s*(?:<(?P<angle>[^>]*)>|(?P<target>[^)\s]+))[^)]*\)")
CODE_SPAN = re.compile(r"`+[^`]*`+")
UNSUPPORTED_GHERKIN = re.compile(
    r"^(Feature|Rule|Background|Scenario Outline|Scenario Template|Examples|Scenarios)\s*:"
)


# --------------------------------------------------------------------------
# Small text helpers


def norm(text: str) -> str:
    """Compare text the way the contract does: spaces collapsed, case folded."""
    return SPACES.sub(" ", text.replace("’", "'")).strip().casefold()


def header_norm(cell: str) -> str:
    return norm(PAREN.sub("", cell.replace("*", "").replace("`", "")))


def is_empty(text: str) -> bool:
    """Empty, a dash, an ellipsis or a template placeholder such as <Title>."""
    return EMPTY_CHARS.sub("", PLACEHOLDER.sub("", text)) == ""


def head_match(value: str, entries: Dict[str, Dict[str, List[str]]], lang: str):
    """The closed value written at the head of a cell or field, then free prose."""
    text = norm(LEADING_EMPHASIS.sub("", value))
    candidates = sorted(
        ((norm(label), key) for key, labels in entries.items() for label in labels[lang]),
        key=lambda item: -len(item[0]),
    )
    for label, key in candidates:
        if text.startswith(label) and (len(text) == len(label) or not text[len(label)].isalnum()):
            return key
    return None


def split_cells(line: str) -> List[str]:
    """Split a table row on unescaped pipes, as GitHub does."""
    text = line.strip()
    if text.startswith("|"):
        text = text[1:]
    if text.endswith("|") and not text.endswith("\\|"):
        text = text[:-1]
    cells, buffer, index = [], [], 0
    while index < len(text):
        char = text[index]
        if char == "\\" and index + 1 < len(text) and text[index + 1] == "|":
            buffer.append("|")
            index += 2
            continue
        if char == "|":
            cells.append("".join(buffer).strip())
            buffer = []
        else:
            buffer.append(char)
        index += 1
    cells.append("".join(buffer).strip())
    return cells


def id_key(identifier: str, order: List[str]) -> Tuple[int, int, int]:
    prefix, _, rest = identifier.partition("-")
    number, _, example = rest.partition(".E")
    rank = order.index(prefix) if prefix in order else len(order)
    return rank, int(number) if number.isdigit() else 0, int(example) if example.isdigit() else 0


# --------------------------------------------------------------------------
# The contract


class Contract:
    """The data of docs/spec-contract.json, with the lookups the validator needs."""

    def __init__(self, data: dict):
        self.data = data
        self.spec_format: int = data["spec_format"]
        self.version: str = data["contract_version"]
        self.covered = set(data["covered_prefixes"])
        self.known: List[str] = data["known_prefixes"]
        self.elements: dict = data["elements"]
        self.tables: dict = data["tables"]
        self.vocab: dict = data["vocabulary"]
        self.rules: Dict[str, dict] = {rule["code"]: rule for rule in data["rules"]}
        self.deliverables: Dict[str, str] = data["deliverables"]
        alternatives = "|".join(sorted(self.known, key=len, reverse=True))
        self.id_token = re.compile(
            rf"(?<![\w.\-/])(?P<prefix>{alternatives})-(?P<num>\d+)(?:\.E(?P<ex>\d+))?(?![\w\-])"
        )
        self.range = re.compile(
            rf"(?<![\w\-])(?:{alternatives})-\d+\s*(?:à|to|–|—|-|…|\.\.\.?)\s*(?:{alternatives})-\d+"
        )

    def malformed(self, prefix: str, number: str) -> bool:
        if prefix == "ADR":
            return len(number) != 4
        if number.startswith("0"):
            return not (prefix == "INC" and number == "0")
        return False

    def gate_of(self, prefix: str) -> Optional[str]:
        spec = self.elements.get(prefix)
        return spec["gate"] if spec else None

    def marker(self, lang: str) -> re.Pattern:
        words = r"\s+".join(re.escape(word) for word in self.vocab["threshold_marker"][lang].split())
        return re.compile(r"\[\s*" + words + r"(?:\s*:[^\]]*)?\]", re.IGNORECASE)


# --------------------------------------------------------------------------
# Markdown model


@dataclass
class Table:
    start: int  # index of the header line
    header: List[str]
    rows: List[Tuple[int, List[str]]]  # (line index, cells)


class Doc:
    """A Markdown file: its lines, fences, comments, headings and tables."""

    def __init__(self, rel: str, text: str):
        self.rel = rel
        self.text = text
        self.lines = text.splitlines()
        count = len(self.lines)
        self.code = [False] * count
        self.comment = [False] * count
        self.fences: Dict[int, Tuple[int, str]] = {}  # start -> (end, info)
        self._scan_fences_and_comments()
        self.headings: List[Tuple[int, int, str]] = []
        for index, line in enumerate(self.lines):
            if self.code[index] or self.comment[index]:
                continue
            match = HEADING.match(line)
            if match:
                self.headings.append((index, len(match.group(1)), match.group(2)))
        self.tables = self._scan_tables()

    def _scan_fences_and_comments(self) -> None:
        index, count = 0, len(self.lines)
        while index < count:
            line = self.lines[index]
            match = FENCE_OPEN.match(line)
            if match:
                mark = match.group("mark")
                end = index + 1
                while end < count:
                    closing = self.lines[end].strip()
                    if closing.startswith(mark[0] * len(mark)) and set(closing) == {mark[0]}:
                        break
                    end += 1
                for covered in range(index, min(end, count - 1) + 1):
                    self.code[covered] = True
                self.fences[index] = (min(end, count - 1), match.group("info").lower())
                index = end + 1
                continue
            if "<!--" in line:
                end = index
                if "-->" not in line[line.index("<!--"):]:
                    end = index + 1
                    while end < count and "-->" not in self.lines[end]:
                        end += 1
                if line.strip().startswith("<!--"):
                    for covered in range(index, min(end, count - 1) + 1):
                        self.comment[covered] = True
                index = end + 1
                continue
            index += 1

    def _scan_tables(self) -> List[Table]:
        tables, index, count = [], 0, len(self.lines)
        while index < count:
            if self.code[index] or self.comment[index] or not self.lines[index].strip().startswith("|"):
                index += 1
                continue
            start = index
            while index < count and not self.code[index] and self.lines[index].strip().startswith("|"):
                index += 1
            block = list(range(start, index))
            if len(block) < 2:
                continue
            separator = split_cells(self.lines[block[1]])
            if not all(SEPARATOR_CELL.match(cell) for cell in separator):
                continue
            rows = [(line, split_cells(self.lines[line])) for line in block[2:]]
            tables.append(Table(start, split_cells(self.lines[start]), rows))
        return tables

    def heading_before(self, index: int) -> Optional[Tuple[int, int, str]]:
        found = None
        for heading in self.headings:
            if heading[0] < index:
                found = heading
            else:
                break
        return found

    def next_heading(self, index: int, max_level: int = 6) -> int:
        for start, level, _ in self.headings:
            if start > index and level <= max_level:
                return start
        return len(self.lines)

    def first_table_after(self, index: int) -> Optional[Table]:
        limit = self.next_heading(index)
        for table in self.tables:
            if index < table.start < limit:
                return table
        return None


def header_matches(header: List[str], columns: List[dict], lang: str) -> bool:
    if len(header) != len(columns):
        return False
    for cell, column in zip(header, columns):
        cell_text = header_norm(cell)
        if not any(cell_text.startswith(header_norm(label)) for label in column["labels"][lang]):
            return False
    return True


# --------------------------------------------------------------------------
# Elements and findings


@dataclass
class Field:
    key: str
    parts: List[Tuple[int, str]]  # (line number, text)

    @property
    def text(self) -> str:
        return "\n".join(part for _, part in self.parts).strip()

    @property
    def head(self) -> str:
        return self.parts[0][1] if self.parts else ""

    @property
    def line(self) -> int:
        return self.parts[0][0] if self.parts else 0


@dataclass
class Element:
    id: str
    prefix: str
    file: str
    line: int
    title: Optional[str] = None
    fields: Dict[str, Field] = field(default_factory=dict)
    status: Optional[str] = None
    superseded_by: Optional[str] = None
    priority: Optional[str] = None
    examples: List[dict] = field(default_factory=list)
    gherkin: Optional[dict] = None
    links: Dict[str, List[str]] = field(default_factory=dict)
    refs: List[Tuple[str, int]] = field(default_factory=list)  # every identifier cited

    def linked(self, key: str) -> List[str]:
        return self.links.get(key, [])


@dataclass
class Finding:
    rule: str
    message: str
    file: Optional[str] = None
    line: Optional[int] = None
    element: Optional[str] = None
    gate: Optional[str] = None
    severity: str = "blocking"
    warning: bool = False

    def as_dict(self) -> dict:
        return {
            "rule": self.rule, "severity": self.severity, "gate": self.gate,
            "element": self.element, "file": self.file, "line": self.line,
            "message": self.message,
        }


@dataclass
class Gate:
    number: int
    approved: bool
    date: Optional[str]
    waivers: List[dict]
    line: int


class InputError(Exception):
    """Unreadable input: exit code 2."""


class FormatError(Exception):
    """Missing or unsupported spec_format: exit code 3."""


# --------------------------------------------------------------------------
# Configuration


def read_config(path: Path) -> dict:
    """Read the subset of design.config.yaml that the contract uses.

    Only unindented `key: value` lines are read, plus the `id:` of each item
    under `sources:`. Comments after ` #` are dropped. The rest of the file is
    ignored, so a richer YAML stays allowed around these keys.
    """
    try:
        text = path.read_text(encoding="utf-8")
    except OSError as error:
        raise InputError(f"cannot read {path}: {error}") from error
    config: dict = {"sources": []}
    in_sources = False
    for raw in text.splitlines():
        line = re.sub(r"\s+#.*$", "", raw) if not raw.lstrip().startswith("#") else ""
        if not line.strip():
            continue
        if not line[0].isspace():
            match = re.match(r"^([A-Za-z_][A-Za-z0-9_]*):\s*(.*)$", line)
            if not match:
                raise InputError(f"{path}: unreadable line: {raw.strip()}")
            key, value = match.group(1), match.group(2).strip()
            if len(value) >= 2 and value[0] == value[-1] and value[0] in "'\"":
                value = value[1:-1]
            in_sources = key == "sources"
            if not in_sources:
                config[key] = value
            continue
        if in_sources:
            match = re.match(r"^\s*-?\s*id:\s*(\S+)\s*$", line)
            if match:
                config["sources"].append(match.group(1).strip("'\""))
    return config


# --------------------------------------------------------------------------
# The validator


class Design:
    """A design directory, parsed against the contract, with its findings."""

    def __init__(self, contract: Contract, design_dir: Path, lang: str, config: dict,
                 target_gate: Optional[str]):
        self.contract = contract
        self.dir = design_dir
        self.lang = lang
        self.config = config
        self.target = int(target_gate[1:]) if target_gate else None
        self.target_gate = target_gate
        self.findings: List[Finding] = []
        self.elements: Dict[str, Element] = {}
        self.docs: Dict[str, Doc] = {}
        self.gates: Dict[int, Gate] = {}
        self.profile: Optional[str] = None
        self.current_phase: Optional[int] = None
        self.deliverable_status: Dict[str, Optional[str]] = {}
        self.free_rows: List[Tuple[str, int, List[str], bool]] = []  # file, line, cells, threshold-exempt
        self.used_tables: Dict[str, set] = {}
        self.part_entry: Dict[str, str] = {}  # part path -> entry file of its deliverable
        self.marker = contract.marker(lang)

    # -- reporting

    def add(self, rule: str, message: str, file: Optional[str] = None, line: Optional[int] = None,
            element: Optional[str] = None, gate: Optional[str] = None, warning: bool = False) -> None:
        if rule not in self.contract.rules:
            raise KeyError(f"rule {rule} is not in the contract")
        self.findings.append(Finding(rule, message, file, line, element, gate, warning=warning))

    # -- loading

    def load(self, rel: str) -> Optional[Doc]:
        path = self.dir / rel
        if not path.is_file():
            return None
        try:
            doc = Doc(rel, path.read_text(encoding="utf-8"))
        except (OSError, UnicodeDecodeError) as error:
            raise InputError(f"cannot read {path}: {error}") from error
        self.docs[rel] = doc
        self.used_tables[rel] = set()
        return doc

    def load_parts(self, entry: Doc) -> List[Doc]:
        """The parts of a deliverable: the *.md files directly in the folder named after it.

        Every part is read, in alphabetical order. The entry file lists each one with a
        link; a part it does not list, or a link to a part that does not exist, is reported.
        """
        folder = entry.rel[:-len(".md")]
        directory = self.dir / folder
        names = sorted(p.name for p in directory.glob("*.md") if p.is_file()) if directory.is_dir() else []
        listed = set()
        for index, line in enumerate(entry.lines):
            if entry.code[index] or entry.comment[index]:
                continue
            for match in INLINE_LINK.finditer(CODE_SPAN.sub("", line)):
                target = unquote((match.group("angle") or match.group("target")).partition("#")[0])
                while target.startswith("./"):
                    target = target[2:]
                if not target.startswith(folder + "/"):
                    continue
                name = target[len(folder) + 1:]
                if name in names:
                    listed.add(name)
                else:
                    self.add("part-missing", f"{entry.rel} lists the part {target}, which is not a .md file "
                             f"directly in {folder}/", entry.rel, index + 1)
        parts = []
        for name in names:
            rel = f"{folder}/{name}"
            if name not in listed:
                self.add("part-unlisted", f"{rel} is a part of {entry.rel} but no link of {entry.rel} lists it",
                         rel)
            doc = self.load(rel)
            self.part_entry[rel] = entry.rel
            parts.append(doc)
        return parts

    def run(self) -> None:
        if not self.dir.is_dir():
            raise InputError(f"design directory not found: {self.dir}")
        state = self.load("STATE.md")
        if state is None:
            self.add("file-missing", "STATE.md is missing: the gates and registers cannot be read",
                     "STATE.md")
        else:
            self.parse_state(state)
        for gate, rel in sorted(self.contract.deliverables.items(), key=lambda item: int(item[0][1:])):
            doc = self.load(rel)
            if doc is None:
                if self.gate_blocks(gate):
                    self.add("file-missing", f"{rel} is missing although {gate} is approved or targeted",
                             rel, gate=None)
                continue
            self.parse_deliverable_header(doc, gate)
            self.parse_registers(doc)
            self.parse_blocks(doc)
            for part in self.load_parts(doc):
                self.parse_blocks(part, rel)
        if state is not None:
            self.parse_registers(state)
        self.parse_adrs()
        traceability = self.load("traceability.md")
        if traceability is None:
            self.add("file-missing", "traceability.md is missing", "traceability.md")
        self.check_inventory()
        for rel, doc in self.docs.items():
            self.collect_free_rows(doc)
        self.check_references()
        self.check_statuses()
        self.check_gate_rules()
        self.check_sources()
        if traceability is not None:
            self.check_matrix(traceability)

    # -- gates and profile

    def gate_blocks(self, gate: Optional[str]) -> bool:
        if gate is None:
            return True
        number = int(gate[1:])
        record = self.gates.get(number)
        if record and record.approved:
            return True
        return self.target is not None and number <= self.target

    def gate_approved(self, gate: str) -> bool:
        record = self.gates.get(int(gate[1:]))
        return bool(record and record.approved)

    def light(self, gate: str) -> bool:
        return self.profile == "prototype" and gate != "G12"

    # -- STATE.md

    def parse_state(self, doc: Doc) -> None:
        tables = self.contract.tables
        situation = gates = None
        for table in doc.tables:
            if situation is None and header_matches(table.header, tables["situation"], self.lang):
                situation = table
            elif gates is None and header_matches(table.header, tables["gates"], self.lang):
                gates = table
            elif header_matches(table.header, tables["log"], self.lang):
                for line, cells in table.rows:
                    self.free_rows.append((doc.rel, line + 1, cells, True))
                self.used_tables[doc.rel].add(table.start)
        if situation is None:
            self.add("table-malformed", "the Situation table (Key, Value) is missing", doc.rel)
        else:
            self.used_tables[doc.rel].add(situation.start)
            self.parse_situation(doc, situation)
        if gates is None:
            self.add("table-malformed", "the Gates table is missing or its header is not the contract's",
                     doc.rel)
        else:
            self.used_tables[doc.rel].add(gates.start)
            self.parse_gates(doc, gates)

    def parse_situation(self, doc: Doc, table: Table) -> None:
        keys = self.contract.tables["situation_keys"]
        for line, cells in table.rows:
            if len(cells) != 2:
                self.add("table-malformed", f"the row has {len(cells)} cells instead of 2", doc.rel, line + 1)
                continue
            key = head_match(cells[0], keys, self.lang)
            if key == "profile":
                self.profile = head_match(cells[1], self.contract.vocab["profile"], self.lang)
                if self.profile is None:
                    self.add("status-invalid", f"unknown profile: {cells[1]!r}", doc.rel, line + 1)
            elif key == "current_phase":
                match = re.match(r"^\s*(\d+)", cells[1])
                self.current_phase = int(match.group(1)) if match else None
            self.free_rows.append((doc.rel, line + 1, cells, False))

    def parse_gates(self, doc: Doc, table: Table) -> None:
        columns = self.contract.tables["gates"]
        for line, cells in table.rows:
            number = line + 1
            if len(cells) != len(columns):
                self.add("table-malformed", f"the row has {len(cells)} cells instead of {len(columns)}",
                         doc.rel, number)
                continue
            gate_cell, date_cell, decision_cell, waiver_cell, linked_cell = cells
            match = GATE_CELL.match(gate_cell.strip("* "))
            if not match:
                self.add("gate-record-invalid", f"unknown gate {gate_cell!r}", doc.rel, number)
                continue
            approved = False
            if not is_empty(decision_cell):
                if head_match(decision_cell, self.contract.vocab["gate_decision"], self.lang) == "approved":
                    approved = True
                else:
                    self.add("gate-record-invalid",
                             f"G{match.group(1)}: the decision must start with the approval word; "
                             f"found {decision_cell[:40]!r}", doc.rel, number)
            date = date_cell.strip() if DATE.match(date_cell.strip()) else None
            if approved and date is None:
                self.add("gate-record-invalid", f"G{match.group(1)} is approved without a date (YYYY-MM-DD)",
                         doc.rel, number)
            waivers = self.parse_waivers(waiver_cell, doc.rel, number, f"G{match.group(1)}")
            self.gates[int(match.group(1))] = Gate(int(match.group(1)), approved, date, waivers, number)
            self.check_link_cell(linked_cell, ["OD"], doc.rel, number, None)
            self.free_rows.append((doc.rel, number, cells, True))

    def parse_waivers(self, cell: str, rel: str, line: int, gate: str) -> List[dict]:
        if is_empty(cell) or head_match(cell, {"none": self.contract.vocab["none"]}, self.lang) == "none":
            return []
        waivers = []
        for entry in (part.strip() for part in cell.split(";")):
            if not entry:
                continue
            match = WAIVER.match(entry)
            if not match:
                self.add("gate-record-invalid",
                         f"{gate}: a waiver reads '<ID>[ <rule>]: <reason>'; found {entry[:50]!r}", rel, line)
                continue
            rule = match.group("rule")
            if rule and rule not in self.contract.rules:
                self.add("gate-record-invalid", f"{gate}: the waiver names an unknown rule {rule!r}", rel, line)
                continue
            waivers.append({"element": match.group("id"), "rule": rule, "reason": match.group("reason")})
        return waivers

    # -- deliverables

    def parse_deliverable_header(self, doc: Doc, gate: str) -> None:
        columns = self.contract.tables["deliverable_header"]
        table = doc.tables[0] if doc.tables else None
        if table is None or not header_matches(table.header, columns, self.lang) or not table.rows:
            self.add("table-malformed", "the header table (Status, Version, Date, Gate) is missing",
                     doc.rel, 1)
            self.deliverable_status[doc.rel] = None
            return
        self.used_tables[doc.rel].add(table.start)
        line, cells = table.rows[0]
        status = head_match(cells[0], self.contract.vocab["status"]["deliverable"], self.lang)
        if status is None:
            self.add("status-invalid", f"unknown deliverable status {cells[0]!r}", doc.rel, line + 1)
        self.deliverable_status[doc.rel] = status
        if status in ("approved", "revised") and not self.gate_approved(gate):
            self.add("approved-without-gate",
                     f"{doc.rel} is {status} but {gate} is not recorded as approved", doc.rel, line + 1)

    def register_element(self, element: Element) -> bool:
        if element.id in self.elements:
            first = self.elements[element.id]
            self.add("id-duplicate", f"{element.id} is already defined at {first.file}:{first.line}",
                     element.file, element.line, element.id)
            return False
        self.elements[element.id] = element
        return True

    def parse_registers(self, doc: Doc) -> None:
        for prefix, spec in self.contract.elements.items():
            if spec["form"] != "row" or spec["file"] != doc.rel:
                continue
            anchor = f"(`{prefix}-n`)"
            heading = next((h for h in doc.headings if anchor in h[2]), None)
            if heading is None:
                self.add("table-malformed",
                         f"no heading carries the anchor {anchor} of the {prefix} register", doc.rel)
                continue
            table = doc.first_table_after(heading[0])
            if table is None or not header_matches(table.header, spec["columns"], self.lang):
                labels = ", ".join(column["labels"][self.lang][0] for column in spec["columns"])
                self.add("table-malformed",
                         f"the {prefix} register must have the columns: {labels}", doc.rel, heading[0] + 1)
                if table is not None:
                    self.used_tables[doc.rel].add(table.start)
                continue
            self.used_tables[doc.rel].add(table.start)
            for line, cells in table.rows:
                self.parse_row(doc, prefix, spec, line + 1, cells)

    def parse_row(self, doc: Doc, prefix: str, spec: dict, number: int, cells: List[str]) -> None:
        columns = spec["columns"]
        if len(cells) != len(columns):
            self.add("table-malformed",
                     f"the row has {len(cells)} cells instead of {len(columns)} (escape a '|' in text as '\\|')",
                     doc.rel, number)
            return
        identifier = LEADING_EMPHASIS.sub("", cells[0]).strip("* ")
        match = re.fullmatch(r"([A-Z]+)-(\d+)", identifier)
        if not match or match.group(1) != prefix or self.contract.malformed(prefix, match.group(2)):
            self.add("id-malformed", f"the first cell of a {prefix} row must be its identifier; "
                     f"found {cells[0]!r}", doc.rel, number)
            return
        element = Element(identifier, prefix, doc.rel, number)
        for column, cell in zip(columns[1:], cells[1:]):
            element.fields[column["key"]] = Field(column["key"], [(number, cell)])
        self.finish_element(element, spec)
        self.register_element(element)

    def parse_blocks(self, doc: Doc, deliverable: Optional[str] = None) -> None:
        """The blocks of a deliverable, read from its entry file or from one of its parts."""
        deliverable = deliverable or doc.rel
        block_types = {prefix: spec for prefix, spec in self.contract.elements.items()
                       if spec["form"] == "block" and spec["file"] == deliverable}
        if not block_types:
            return
        for start, level, text in doc.headings:
            if level != 3:
                continue
            loose = LOOSE_DEFINITION.match(text)
            if not loose or loose.group("id").split("-")[0] not in block_types:
                continue
            match = DEFINITION.match(text)
            if not match:
                self.add("id-malformed", f"a definition heading reads '### X-n — Title'; found {text!r}",
                         doc.rel, start + 1)
                continue
            identifier = match.group("id")
            prefix, number = identifier.split("-")
            if self.contract.malformed(prefix, number):
                self.add("id-malformed", f"malformed identifier {identifier}", doc.rel, start + 1)
                continue
            element = Element(identifier, prefix, doc.rel, start + 1, match.group("title").strip())
            end = doc.next_heading(start, 3)
            gherkin = self.parse_fields(doc, start + 1, end, element, block_types[prefix])
            spec = block_types[prefix]
            for field_spec in spec["fields"]:
                if field_spec["key"] not in element.fields and not field_spec.get("optional"):
                    self.add("field-missing",
                             f"{identifier} has no field '{field_spec['labels'][self.lang][0]}'",
                             doc.rel, start + 1, identifier)
            if spec.get("gherkin"):
                self.parse_gherkin_blocks(doc, element, gherkin)
            self.finish_element(element, spec)
            self.register_element(element)

    def parse_fields(self, doc: Doc, start: int, end: int, element: Element, spec: dict,
                     only: Optional[set] = None) -> List[Tuple[int, List[str]]]:
        """Read the `- **Label**: value` lines of a block; return its gherkin fences."""
        by_label = {norm(label): f for f in spec["fields"] for label in f["labels"][self.lang]}
        current: Optional[Field] = None
        gherkin: List[Tuple[int, List[str]]] = []
        previous_blank = False
        index = start
        while index < end:
            line = doc.lines[index]
            if index in doc.fences:
                fence_end, info = doc.fences[index]
                if info == "gherkin":
                    gherkin.append((index + 1, doc.lines[index + 1:fence_end]))
                current, previous_blank = None, False
                index = fence_end + 1
                continue
            if doc.comment[index]:
                index += 1
                continue
            match = FIELD.match(line)
            if match:
                key_spec = by_label.get(norm(match.group("label")))
                if key_spec is None:
                    if only is None:
                        self.add("field-unknown",
                                 f"{element.id}: '{match.group('label')}' is not a field of a {element.prefix}",
                                 doc.rel, index + 1, element.id)
                    current = None
                elif key_spec["key"] in element.fields:
                    self.add("field-unknown", f"{element.id}: the field '{match.group('label')}' is repeated",
                             doc.rel, index + 1, element.id)
                    current = None
                else:
                    current = Field(key_spec["key"], [(index + 1, match.group("value"))])
                    element.fields[key_spec["key"]] = current
                previous_blank = False
                index += 1
                continue
            if line.startswith("- **") and only is None:
                self.add("field-unknown", f"{element.id}: a field line reads '- **Label**: value'",
                         doc.rel, index + 1, element.id)
                current = None
            elif not line.strip():
                previous_blank = True
                index += 1
                continue
            elif current is not None and (line[:1] in (" ", "\t") or not previous_blank) \
                    and not line.lstrip().startswith(("|", "#")):
                current.parts.append((index + 1, line))
            else:
                current = None
            previous_blank = False
            index += 1
        return gherkin

    def finish_element(self, element: Element, spec: dict) -> None:
        """Status, priority, examples, links and references of a parsed element."""
        lang = self.lang
        cycle = self.contract.vocab["status"][spec["status_cycle"]]
        columns = spec.get("columns") or spec.get("fields") or []
        status_field = element.fields.get("status")
        if status_field is not None and is_empty(status_field.text):
            self.add("status-invalid", f"{element.id} has no status", element.file, status_field.line, element.id)
        elif status_field is not None:
            element.status = head_match(status_field.head, cycle, lang)
            if element.status is None:
                self.add("status-invalid", f"{element.id}: unknown status {status_field.head.strip()!r}",
                         element.file, status_field.line, element.id)
            elif element.status == "superseded" and spec["status_cycle"] == "element":
                target = self.contract.id_token.search(status_field.text)
                if target is None:
                    self.add("status-invalid", f"{element.id}: 'superseded by' names no identifier",
                             element.file, status_field.line, element.id)
                else:
                    element.superseded_by = target.group(0)
        priority_field = element.fields.get("priority")
        if priority_field is not None and not is_empty(priority_field.text):
            element.priority = head_match(priority_field.head, self.contract.vocab["priority"], lang)
            if element.priority is None:
                self.add("status-invalid",
                         f"{element.id}: unknown priority {priority_field.head.strip()[:30]!r} "
                         "(Must, Should, Could, Won't)", element.file, priority_field.line, element.id)
        for column in columns:
            current = element.fields.get(column["key"])
            if current is None:
                continue
            for line, text in current.parts:
                for match in self.contract.id_token.finditer(text):
                    element.refs.append((match.group(0), line))
                    self.check_grammar(match, element.file, line, element.id)
            if column.get("kind") == "links":
                element.links[column["key"]] = self.check_link_cell(
                    current.text, column["targets"], element.file, current.line, element.id)
            if column.get("kind") == "examples":
                self.parse_examples(element, current)

    def check_grammar(self, match: re.Match, rel: str, line: int, element: Optional[str]) -> None:
        if self.contract.malformed(match.group("prefix"), match.group("num")):
            self.add("id-malformed", f"malformed identifier {match.group(0)} "
                     "(no leading zero; ADR on four digits)", rel, line, element)

    def check_link_cell(self, text: str, targets: List[str], rel: str, line: int,
                        element: Optional[str]) -> List[str]:
        found: List[str] = []
        for match in self.contract.id_token.finditer(text):
            identifier = f"{match.group('prefix')}-{match.group('num')}"
            if targets != ["*"] and match.group("prefix") not in targets:
                self.add("link-wrong-type", f"{element or 'this cell'} cites {identifier}; accepted: "
                         f"{', '.join(targets)}", rel, line, element)
                continue
            if identifier not in found:
                found.append(identifier)
        if targets != ["*"]:
            known = set(self.contract.known)
            for match in ANY_ID.finditer(text):
                if match.group("prefix") not in known:
                    self.add("id-malformed", f"unknown identifier prefix in {match.group(0)}",
                             rel, line, element)
        for match in self.contract.range.finditer(text):
            self.add("link-range", f"write every identifier of '{match.group(0)}' instead of a range",
                     rel, line, element)
        return found

    def parse_examples(self, element: Element, current: Field) -> None:
        kinds = self.contract.vocab["example_kind"]
        seen = set()
        for line, text in current.parts[1:]:
            stripped = text.strip()
            if not stripped.startswith("- "):
                if element.examples:
                    element.examples[-1]["text"] += " " + stripped
                continue
            match = EXAMPLE.match(stripped)
            if not match:
                self.add("example-malformed", f"{element.id}: an example reads "
                         f"'{element.id}.E1 (kind) — text'; found {stripped[:50]!r}",
                         element.file, line, element.id)
                continue
            parent, _, number = match.group("id").partition(".E")
            kind = head_match(match.group("kind"), kinds, self.lang)
            if parent != element.id:
                self.add("example-malformed", f"{match.group('id')} is written under {element.id}",
                         element.file, line, element.id)
            elif number in seen:
                self.add("example-malformed", f"{match.group('id')} is numbered twice",
                         element.file, line, element.id)
            elif kind is None:
                self.add("example-malformed", f"{match.group('id')}: unknown kind {match.group('kind')!r}",
                         element.file, line, element.id)
            else:
                seen.add(number)
                element.examples.append({"id": match.group("id"), "kind": kind,
                                         "text": match.group("text").strip()})

    # -- acceptance criteria

    def parse_gherkin_blocks(self, doc: Doc, element: Element,
                             blocks: List[Tuple[int, List[str]]]) -> None:
        if len(blocks) != 1:
            self.add("gherkin-invalid", f"{element.id} must hold exactly one ```gherkin block; "
                     f"found {len(blocks)}", doc.rel, element.line, element.id)
            return
        start, lines = blocks[0]
        scenario, errors = parse_gherkin(lines, element.id, self.contract)
        for offset, message in errors:
            self.add("gherkin-invalid", f"{element.id}: {message}", doc.rel, start + 1 + offset, element.id)
        if not errors:
            element.gherkin = scenario

    # -- ADR

    def parse_adrs(self) -> None:
        directory = self.dir / "adr"
        if not directory.is_dir():
            return
        spec = self.contract.elements["ADR"]
        for path in sorted(directory.glob("*.md")):
            rel = f"adr/{path.name}"
            doc = self.load(rel)
            name = re.match(r"^(ADR-(\d+))-[^/]+\.md$", path.name)
            if not name or len(name.group(2)) != 4:
                self.add("adr-invalid", f"an ADR file is named ADR-nnnn-title.md; found {path.name}", rel, 1)
                continue
            title = next((h for h in doc.headings if h[1] == 1), None)
            match = DEFINITION.match(title[2]) if title else None
            if match is None or match.group("id") != name.group(1):
                self.add("adr-invalid", f"the title reads '# {name.group(1)} — Title'", rel,
                         title[0] + 1 if title else 1, name.group(1))
                continue
            element = Element(name.group(1), "ADR", rel, title[0] + 1, match.group("title").strip())
            header = doc.tables[0] if doc.tables else None
            if header is None or not header_matches(header.header, spec["header"], self.lang) or not header.rows:
                self.add("adr-invalid", "the header table (Status, Date, Decision-maker, Supersedes, "
                         "Superseded by) is missing", rel, element.line, element.id)
                continue
            self.used_tables[rel].add(header.start)
            line, cells = header.rows[0]
            for column, cell in zip(spec["header"], cells):
                element.fields[column["key"]] = Field(column["key"], [(line + 1, cell)])
            self.parse_fields(doc, 0, len(doc.lines), element, spec, only={"requirements"})
            if "requirements" not in element.fields:
                self.add("field-missing", f"{element.id} has no field "
                         f"'{spec['fields'][0]['labels'][self.lang][0]}'", rel, element.line, element.id)
            self.finish_element(element, {"status_cycle": "adr", "columns": spec["header"] + spec["fields"]})
            self.register_element(element)
        self.check_adr_consistency()

    def check_adr_consistency(self) -> None:
        adrs = [e for e in self.elements.values() if e.prefix == "ADR"]
        for adr in adrs:
            status_field = adr.fields.get("status")
            line = status_field.line if status_field else adr.line
            if adr.status == "accepted":
                missing = [key for key in ("date", "decision_maker")
                           if key not in adr.fields or is_empty(adr.fields[key].text)]
                if missing:
                    self.add("adr-invalid", f"{adr.id} is accepted without its {' and '.join(missing)}",
                             adr.file, line, adr.id)
            successors = adr.linked("superseded_by")
            if adr.status == "superseded" and not successors:
                self.add("adr-invalid", f"{adr.id} is superseded but names no successor", adr.file, line, adr.id)
            for successor in successors:
                other = self.elements.get(successor)
                if other is not None and adr.id not in other.linked("supersedes"):
                    self.add("adr-invalid", f"{adr.id} is superseded by {successor}, which does not "
                             f"name it in 'Supersedes'", adr.file, line, adr.id)
            for previous in adr.linked("supersedes"):
                other = self.elements.get(previous)
                if other is not None and (other.status != "superseded" or adr.id not in other.linked("superseded_by")):
                    self.add("adr-invalid", f"{adr.id} supersedes {previous}, which is not marked "
                             f"superseded by {adr.id}", adr.file, line, adr.id)

    # -- free tables: references and thresholds outside the registers

    def collect_free_rows(self, doc: Doc) -> None:
        generated = self.generated_span(doc) if doc.rel == "traceability.md" else None
        for table in doc.tables:
            if table.start in self.used_tables.get(doc.rel, set()):
                continue
            if generated and generated[0] < table.start < generated[1]:
                continue
            for line, cells in table.rows:
                self.free_rows.append((doc.rel, line + 1, cells, False))

    def generated_span(self, doc: Doc) -> Optional[Tuple[int, int, Optional[str]]]:
        return matrix_span(doc.lines, self.contract)

    def check_references(self) -> None:
        def check(identifier: str, rel: str, line: int, element: Optional[str]) -> None:
            base, _, example = identifier.partition(".E")
            prefix = base.split("-")[0]
            if prefix not in self.contract.covered:
                return
            target = self.elements.get(base)
            if target is None:
                self.add("link-dangling", f"{identifier} is cited but defined nowhere", rel, line, element)
            elif example and not any(e["id"] == identifier for e in target.examples):
                self.add("link-dangling", f"{identifier} is cited but {base} has no such example",
                         rel, line, element)

        for element in list(self.elements.values()):
            for identifier, line in element.refs:
                check(identifier, element.file, line, element.id)
        for rel, line, cells, _ in self.free_rows:
            for cell in cells:
                for match in self.contract.id_token.finditer(cell):
                    self.check_grammar(match, rel, line, None)
                    check(match.group(0), rel, line, None)

    # -- statuses against gates

    def check_statuses(self) -> None:
        for element in self.elements.values():
            spec = self.contract.elements.get(element.prefix, {})
            if spec.get("status_cycle") == "element" and element.status == "approved" \
                    and not self.gate_approved(spec["gate"]):
                self.add("approved-without-gate",
                         f"{element.id} is approved but {spec['gate']} is not recorded as approved",
                         element.file, element.line, element.id)

    def active(self, element: Element) -> bool:
        return element.status not in self.contract.vocab["inactive_statuses"]

    def of(self, prefix: str, active_only: bool = True) -> List[Element]:
        found = [e for e in self.elements.values() if e.prefix == prefix and (self.active(e) or not active_only)]
        return sorted(found, key=lambda e: id_key(e.id, self.contract.known))

    # -- rules tied to a gate

    def check_gate_rules(self) -> None:
        self.rule_thresholds()
        self.rule_field_empty()
        self.rule_g1()
        self.rule_g2()
        self.rule_g3()
        self.rule_adr()

    def element_gate(self, element: Element) -> Optional[str]:
        return self.contract.gate_of(element.prefix)

    def rule_thresholds(self) -> None:
        open_ods = {e.id for e in self.of("OD", active_only=False) if e.status == "open"}
        blocked_by_open = set()
        for od in self.of("OD", active_only=False):
            if od.status == "open":
                blocked_by_open.update(od.linked("blocks"))
        for element in self.elements.values():
            if element.prefix == "OD":
                continue
            text = SPACES.sub(" ", " ".join(f.text for f in element.fields.values()))
            if not self.marker.search(text):
                continue
            cited = {identifier.partition(".E")[0] for identifier, _ in element.refs}
            if cited & open_ods or element.id in blocked_by_open:
                continue
            closed = sorted(c for c in cited if c.startswith("OD-"))
            hint = f" ({', '.join(closed)} is not open)" if closed else ""
            self.add("threshold-has-od", f"{element.id} holds a [{self.contract.vocab['threshold_marker'][self.lang]}] "
                     f"without an open OD cited in the element or blocking it{hint}",
                     element.file, element.line, element.id, self.element_gate(element))
        file_gates = {rel: gate for gate, rel in self.contract.deliverables.items()}
        for rel, line, cells, exempt in self.free_rows:
            if exempt:
                continue
            text = SPACES.sub(" ", " ".join(cells))
            if not self.marker.search(text):
                continue
            cited = {m.group(0).partition(".E")[0] for m in self.contract.id_token.finditer(text)}
            if cited & open_ods:
                continue
            deliverable = self.part_entry.get(rel, rel)
            self.add("threshold-has-od", "this row holds a threshold to be set without citing an open OD",
                     rel, line, None, file_gates.get(deliverable, "G6" if rel.startswith("adr/") else "G1"))

    def rule_field_empty(self) -> None:
        for element in sorted(self.elements.values(), key=lambda e: id_key(e.id, self.contract.known)):
            spec = self.contract.elements.get(element.prefix)
            if spec is None or not self.active(element) or element.priority == "wont":
                continue
            columns = spec.get("columns") or spec.get("fields") or []
            for column in columns:
                required = column.get("required") or column.get("required_when") == element.status
                current = element.fields.get(column["key"])
                if required and current is not None and is_empty(current.text):
                    self.add("field-empty", f"{element.id}: '{column['labels'][self.lang][0]}' is empty",
                             element.file, current.line, element.id, self.element_gate(element))

    def rule_g1(self) -> None:
        for bo in self.of("BO"):
            empty = [key for key in ("indicator", "target", "deadline")
                     if key in bo.fields and is_empty(bo.fields[key].text)]
            if empty:
                labels = {c["key"]: c["labels"][self.lang][0] for c in self.contract.elements["BO"]["columns"]}
                self.add("bo-measurable", f"{bo.id} has no {', '.join(labels[k] for k in empty)}",
                         bo.file, bo.line, bo.id, "G1")
        scoping = self.docs.get(self.contract.deliverables["G1"])
        if scoping is not None:
            self.rule_out_of_scope(scoping)
        if self.docs.get("STATE.md") is not None and self.profile not in ("prototype", "product", "critical"):
            self.add("profile-chosen", "the profile in STATE.md is not chosen", "STATE.md", None, None, "G1")

    def rule_out_of_scope(self, doc: Doc) -> None:
        labels = [norm(label) for label in self.contract.vocab["out_of_scope"][self.lang]]
        for index, line in enumerate(doc.lines):
            if doc.code[index] or doc.comment[index]:
                continue
            match = re.match(r"^\*\*(?P<label>[^*]+)\*\*", line)
            if not match or norm(match.group("label")) not in labels:
                continue
            items, cursor = 0, index + 1
            while cursor < len(doc.lines):
                text = doc.lines[cursor].strip()
                if text.startswith(("**", "#")) or (not text and cursor + 1 < len(doc.lines)
                                                    and doc.lines[cursor + 1].strip().startswith(("**", "#"))):
                    break
                if re.match(r"^[-*+] |^\d+\. ", text) and not is_empty(re.sub(r"^([-*+]|\d+\.) ", "", text)):
                    items += 1
                cursor += 1
            if items < 3:
                self.add("out-of-scope-listed", f"the out-of-scope list has {items} item(s); at least 3",
                         doc.rel, index + 1, None, "G1")
            return
        self.add("out-of-scope-listed", "no out-of-scope list was found", doc.rel, None, None, "G1")

    def rule_g2(self) -> None:
        acs = self.of("AC")
        for uc in self.of("UC"):
            if not any(self.active(self.elements[b]) for b in uc.linked("business_objectives") if b in self.elements):
                self.add("uc-has-bo", f"{uc.id} cites no active BO", uc.file, uc.line, uc.id, "G2")
            built = uc.priority == "must" if self.light("G2") else uc.priority != "wont"
            if built and not any(uc.id in ac.linked("verifies") for ac in acs):
                self.add("uc-has-ac", f"{uc.id} has no acceptance criterion", uc.file, uc.line, uc.id, "G2")
        for ac in acs:
            if not any(target.startswith("UC-") for target in ac.linked("verifies")):
                self.add("ac-cites-uc", f"{ac.id} verifies no use case", ac.file, ac.line, ac.id, "G2")
        for ir in self.of("IR"):
            if not ir.linked("use_cases"):
                self.add("ir-has-uc", f"{ir.id} cites no use case", ir.file, ir.line, ir.id, "G2")
        spec = self.contract.elements["BR"]
        for br in self.of("BR"):
            if br.priority != "must":
                continue
            empty = [c["labels"][self.lang][0] for c in spec["fields"]
                     if c.get("required") and (c["key"] not in br.fields or is_empty(br.fields[c["key"]].text))]
            kinds = {example["kind"] for example in br.examples}
            if "nominal" not in kinds:
                empty.append("nominal example")
            if not kinds & {"boundary", "failure"}:
                empty.append("boundary or failure example")
            if empty:
                self.add("br-must-complete", f"{br.id} (Must) lacks: {', '.join(empty)}",
                         br.file, br.line, br.id, "G2")

    def rule_g3(self) -> None:
        doc = self.docs.get(self.contract.deliverables["G3"])
        for qs in self.of("QS"):
            measure = qs.fields.get("response_measure")
            if measure is not None and is_empty(measure.text):
                self.add("qs-measure", f"{qs.id} has no response measure", qs.file, measure.line, qs.id, "G3")
        if doc is None:
            return
        tables = self.contract.tables
        found = {name: None for name in ("load_profile", "quality_coverage", "utility_tree")}
        for table in doc.tables:
            for name in found:
                if found[name] is None and header_matches(table.header, tables[name], self.lang):
                    found[name] = table
        load = found["load_profile"]
        if load is None:
            self.add("load-profile", "the load profile table is missing", doc.rel, None, None, "G3")
        else:
            for line, cells in load.rows:
                if len(cells) == len(tables["load_profile"]) and any(is_empty(cell) for cell in cells[1:]):
                    self.add("load-profile", f"the load profile row {cells[0]!r} has an empty cell",
                             doc.rel, line + 1, None, "G3")
        coverage = found["quality_coverage"]
        if coverage is None or len(coverage.rows) != 9:
            self.add("quality-characteristics", "the coverage table must list the nine characteristics",
                     doc.rel, coverage.start + 1 if coverage else None, None, "G3")
        else:
            for line, cells in coverage.rows:
                if len(cells) == 3 and is_empty(cells[1]) and is_empty(cells[2]):
                    self.add("quality-characteristics", f"{cells[0]!r} has neither a scenario nor a rationale",
                             doc.rel, line + 1, None, "G3")
        tree = found["utility_tree"]
        rated = set()
        if tree is not None:
            for line, cells in tree.rows:
                if len(cells) != 4:
                    continue
                if head_match(cells[3], self.contract.vocab["yes_no"], self.lang) is None:
                    continue
                rated.update(m.group(0) for m in self.contract.id_token.finditer(cells[0]))
        for qs in self.of("QS"):
            if qs.id not in rated:
                self.add("qs-significance", f"{qs.id} has no row in the utility tree saying whether it is "
                         "architecturally significant", qs.file, qs.line, qs.id, "G3")

    def rule_adr(self) -> None:
        for adr in self.of("ADR"):
            if adr.status in ("deprecated", "superseded"):
                continue
            if not any(t.split("-")[0] in ("QS", "C", "BR") for t in adr.linked("requirements")):
                self.add("adr-cites-requirement", f"{adr.id} cites no QS, C or BR that motivates it",
                         adr.file, adr.line, adr.id, "G6")

    # -- use case inventory

    def check_inventory(self) -> None:
        doc = self.docs.get(self.contract.deliverables["G2"])
        ucs = self.of("UC", active_only=False)
        if doc is None or not ucs:
            return
        table = next((t for t in doc.tables
                      if header_matches(t.header, self.contract.tables["uc_inventory"], self.lang)), None)
        if table is None:
            self.add("uc-inventory-mismatch", "the use case inventory (Id, Title) is missing", doc.rel)
            return
        self.used_tables[doc.rel].add(table.start)
        listed = {}
        for line, cells in table.rows:
            if len(cells) == 2:
                listed[LEADING_EMPHASIS.sub("", cells[0]).strip("* ")] = (line + 1, cells[1])
        for uc in ucs:
            if uc.id not in listed:
                self.add("uc-inventory-mismatch", f"{uc.id} is missing from the inventory",
                         doc.rel, table.start + 1, uc.id)
            elif norm(listed[uc.id][1]) != norm(uc.title or ""):
                self.add("uc-inventory-mismatch", f"the inventory titles {uc.id} {listed[uc.id][1]!r}, "
                         f"its heading {uc.title!r}", doc.rel, listed[uc.id][0], uc.id)
        for identifier, (line, _) in listed.items():
            if identifier not in self.elements or self.elements[identifier].prefix != "UC":
                self.add("uc-inventory-mismatch", f"the inventory lists {identifier}, which is not a use case "
                         "defined by a block", doc.rel, line)

    # -- sources

    def check_sources(self) -> None:
        for source in self.config.get("sources", []):
            if source not in self.elements:
                self.add("source-undeclared", f"{source} is declared in design.config.yaml but not in the "
                         "source register of STATE.md", "STATE.md")

    # -- traceability matrix

    def check_matrix(self, doc: Doc) -> None:
        span = self.generated_span(doc)
        command = "python3 scripts/check_design.py --write-matrix"
        if span is None:
            self.add("matrix-stale", f"traceability.md has no generated block; run: {command}", doc.rel)
            return
        current = doc.lines[span[0] + 1:span[1] + 1]
        if current == build_matrix(self, self.lang).split("\n")[1:]:
            # Up to date: a block that differs only by the version of its begin marker is
            # left as it is (spec contract § 9).
            return
        if span[2] != self.contract.version:
            # Generated under another version of the contract: its layout may have changed, so
            # the difference alone does not make the design invalid (spec contract § 2.3).
            self.add("matrix-stale", f"the generated matrix comes from contract {span[2] or 'unknown'}, not "
                     f"{self.contract.version}; regenerate it: {command}", doc.rel, span[0] + 1, warning=True)
            return
        self.add("matrix-stale", f"the generated matrix is out of date; run: {command}", doc.rel, span[0] + 1)

    # -- severity

    def classify(self) -> None:
        kept = []
        for finding in self.findings:
            rule = self.contract.rules[finding.rule]
            gate = finding.gate
            if finding.warning or rule.get("warning"):
                # A rule added by a minor version warns until the next major version (§ 2.3).
                if gate is None or self.gate_blocks(gate):
                    finding.severity = "warning"
                else:
                    finding.severity = "pending"
                kept.append(finding)
                continue
            if gate is not None:
                if self.light(gate) and not rule["star"]:
                    continue
                finding.severity = "blocking" if self.gate_blocks(gate) else "pending"
                record = self.gates.get(int(gate[1:]))
                if finding.severity == "blocking" and record is not None and record.approved:
                    for waiver in record.waivers:
                        if waiver["element"] == finding.element and waiver["rule"] in (None, finding.rule):
                            finding.severity = "waived"
            kept.append(finding)
        order = {"blocking": 0, "warning": 1, "waived": 2, "pending": 3}
        unique = {}
        for finding in kept:
            key = (finding.rule, finding.file, finding.line, finding.element, finding.message)
            unique.setdefault(key, finding)
        self.findings = sorted(unique.values(), key=lambda f: (
            order[f.severity], f.file or "", f.line or 0, f.rule, f.element or "", f.message))


# --------------------------------------------------------------------------
# Gherkin


def parse_gherkin(lines: List[str], ac_id: str, contract: Contract):
    """Parse the restricted Gherkin of an acceptance criterion into its canonical form."""
    errors: List[Tuple[int, str]] = []
    tags: List[str] = []
    title: Optional[str] = None
    steps: List[dict] = []
    doc_indent: Optional[int] = None
    doc_lines: List[str] = []
    for offset, raw in enumerate(lines):
        text = raw.strip()
        if doc_indent is not None:
            if text == '"""':
                steps[-1]["doc_string"] = "\n".join(doc_lines)
                doc_indent, doc_lines = None, []
            else:
                doc_lines.append(raw[doc_indent:].rstrip() if raw[:doc_indent].strip() == "" else raw.strip())
            continue
        if not text:
            continue
        if text.startswith("#"):
            if re.match(r"^#\s*language\s*:", text):
                errors.append((offset, "a '# language:' header is not allowed: Gherkin stays in English"))
            continue
        if text.startswith("@"):
            if title is not None:
                errors.append((offset, "tags come before the Scenario line"))
            tags.extend(text.split())
            continue
        if UNSUPPORTED_GHERKIN.match(text):
            errors.append((offset, f"'{text.split(':')[0]}' is outside the contract's subset (one Scenario)"))
            continue
        match = re.match(r"^(Scenario|Example)\s*:\s*(.*)$", text)
        if match:
            if title is not None:
                errors.append((offset, "more than one Scenario"))
            elif not match.group(2).strip():
                errors.append((offset, "the Scenario has no title"))
            title = match.group(2).strip()
            continue
        match = STEP.match(text)
        if match:
            if title is None:
                errors.append((offset, "a step comes before the Scenario line"))
            steps.append({"keyword": match.group("keyword"), "text": SPACES.sub(" ", match.group("text")).strip(),
                          "table": None, "doc_string": None})
            continue
        if text.startswith("|"):
            if not steps:
                errors.append((offset, "a table must follow a step"))
                continue
            row = split_cells(text)
            table = steps[-1]["table"]
            if table is None:
                steps[-1]["table"] = [row]
            elif len(row) != len(table[0]):
                errors.append((offset, "the rows of a step table must have the same number of cells"))
            else:
                table.append(row)
            continue
        if text == '"""':
            if not steps:
                errors.append((offset, "a doc string must follow a step"))
                continue
            doc_indent = len(raw) - len(raw.lstrip())
            continue
        errors.append((offset, f"unrecognised line {text[:40]!r}: keywords are English "
                       "(Scenario, Given, When, Then, And, But)"))
    if doc_indent is not None:
        errors.append((len(lines) - 1, "a doc string is not closed"))
    if title is None:
        errors.append((0, "no Scenario line"))
    expected = f"@{ac_id}"
    if expected not in tags:
        errors.append((0, f"the scenario must carry the tag {expected}"))
    for tag in tags:
        match = contract.id_token.fullmatch(tag[1:])
        if match and tag != expected:
            errors.append((0, f"the tag {tag} cites another identifier; links go in the 'Verifies' field"))
    if title is not None and not steps:
        errors.append((0, "the scenario has no step"))
    resolved, previous = [], None
    for step in steps:
        keyword = step["keyword"]
        if keyword in ("And", "But", "*"):
            if previous is None:
                errors.append((0, f"the first step cannot be '{keyword}'"))
                break
            keyword = previous
        resolved.append(keyword)
        previous = keyword
    sequence = "".join(k[0] for k in resolved)
    if steps and not re.fullmatch(r"G*W+T+", sequence):
        errors.append((0, "the steps must read Given…, then When…, then Then…"))
    return {"tags": tags, "title": title, "steps": steps}, errors


# --------------------------------------------------------------------------
# Traceability matrix


def build_matrix(design: Optional[Design], lang: str, contract: Optional[Contract] = None) -> str:
    """The generated block of traceability.md, from the links of the elements."""
    contract = contract or design.contract
    matrix = contract.data["matrix"]
    labels = matrix["labels"][lang]
    vocab = contract.vocab

    def label_of(entries: dict, key: Optional[str]) -> str:
        return entries[key][lang][0] if key in entries else "—"

    def items(ids: List[str]) -> str:
        unique = sorted(set(ids), key=lambda i: id_key(i, contract.known))
        return ", ".join(unique) if unique else "—"

    def of(prefix: str) -> List[Element]:
        return design.of(prefix, active_only=False) if design else []

    def active(element: Element) -> bool:
        return element.status not in vocab["inactive_statuses"]

    status_labels = vocab["status"]["element"]
    priority_labels = vocab["priority"]
    ucs, brs, irs, acs, qss, adrs = (of(p) for p in ("UC", "BR", "IR", "AC", "QS", "ADR"))
    out = [matrix["begin"].format(version=contract.version), "", f"*{labels['notice']}*", "", f"### {labels['use_cases']}", "",
           f"| {labels['uc']} | {labels['status']} | {labels['priority']} | {labels['bo']} | "
           f"{labels['br']} | {labels['ac']} | {labels['ir']} |",
           "|---|---|---|---|---|---|---|"]
    for uc in ucs:
        out.append(
            f"| {uc.id} | {label_of(status_labels, uc.status)} | {label_of(priority_labels, uc.priority)} | "
            f"{items(uc.linked('business_objectives'))} | "
            f"{items([b.id for b in brs if uc.id in b.linked('use_cases')])} | "
            f"{items([a.id for a in acs if uc.id in a.linked('verifies')])} | "
            f"{items([i.id for i in irs if uc.id in i.linked('use_cases')])} |")
    out += ["", f"### {labels['rules']}", "",
            f"| {labels['element']} | {labels['status']} | {labels['priority']} | {labels['uc_short']} | "
            f"{labels['examples']} | {labels['ac']} |",
            "|---|---|---|---|---|---|"]
    for element in sorted(brs + irs, key=lambda e: id_key(e.id, contract.known)):
        out.append(
            f"| {element.id} | {label_of(status_labels, element.status)} | "
            f"{label_of(priority_labels, element.priority)} | {items(element.linked('use_cases'))} | "
            f"{items([e['id'] for e in element.examples])} | "
            f"{items([a.id for a in acs if element.id in a.linked('verifies')])} |")
    out += ["", f"### {labels['quality']}", "",
            f"| {labels['qs']} | {labels['status']} | {labels['priority']} | {labels['origin']} | {labels['adr']} |",
            "|---|---|---|---|---|"]
    for qs in qss:
        out.append(
            f"| {qs.id} | {label_of(status_labels, qs.status)} | {label_of(priority_labels, qs.priority)} | "
            f"{items(qs.linked('links'))} | {items([a.id for a in adrs if qs.id in a.linked('requirements')])} |")
    orphans = []
    for uc in ucs:
        if active(uc) and not uc.linked("business_objectives"):
            orphans.append((uc.id, "BO-n"))
        if active(uc) and uc.priority != "wont" and not any(uc.id in a.linked("verifies") for a in acs if active(a)):
            orphans.append((uc.id, "AC-n"))
    for element in brs + irs:
        if active(element) and not element.linked("use_cases"):
            orphans.append((element.id, "UC-n"))
    for ac in acs:
        if active(ac) and not any(t.startswith("UC-") for t in ac.linked("verifies")):
            orphans.append((ac.id, "UC-n"))
    for qs in qss:
        if active(qs) and not qs.linked("links"):
            orphans.append((qs.id, "BO-n / C-n"))
    out += ["", f"### {labels['orphans']}", "", f"| {labels['element']} | {labels['missing']} |", "|---|---|"]
    for identifier, missing in sorted(orphans, key=lambda o: id_key(o[0], contract.known)):
        out.append(f"| {identifier} | {missing} |")
    out += ["", matrix["end"]]
    return "\n".join(out)


def matrix_span(lines: List[str], contract: Contract) -> Optional[Tuple[int, int, Optional[str]]]:
    """Where the generated block is, and the contract version its begin marker carries."""
    matrix = contract.data["matrix"]
    head, _, tail = matrix["begin"].partition("{version}")
    pattern = re.compile(r"^" + re.escape(head.rstrip()) + r"(?: (?P<version>\S+))?\s*" + re.escape(tail.strip()) + r"$")
    begin = version = None
    for index, line in enumerate(lines):
        match = pattern.match(line.strip())
        if match:
            begin, version = index, match.group("version")
            break
    end = next((i for i, line in enumerate(lines) if line.strip() == matrix["end"]), None)
    if begin is None or end is None or end < begin:
        return None
    return begin, end, version


def write_matrix(design: Design) -> None:
    path = design.dir / "traceability.md"
    text = path.read_text(encoding="utf-8") if path.is_file() else ""
    block = build_matrix(design, design.lang)
    lines = text.splitlines()
    span = matrix_span(lines, design.contract)
    if span is not None:
        lines[span[0]:span[1] + 1] = block.splitlines()
    else:
        lines += ["", *block.splitlines()]
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


# --------------------------------------------------------------------------
# Output


def element_dict(element: Element) -> dict:
    result = {
        "id": element.id, "type": element.prefix, "title": element.title,
        "file": element.file, "line": element.line, "status": element.status,
    }
    if element.superseded_by:
        result["superseded_by"] = element.superseded_by
    if element.priority:
        result["priority"] = element.priority
    result["fields"] = {key: value.text for key, value in element.fields.items()}
    result["links"] = dict(element.links)
    if element.examples:
        result["examples"] = element.examples
    if element.gherkin is not None:
        result["gherkin"] = element.gherkin
    return result


def report(design: Optional[Design], contract: Optional[Contract], code: int, errors: List[str],
           language: Optional[str], spec_format) -> dict:
    findings = design.findings if design else []
    summary = {severity: sum(1 for f in findings if f.severity == severity)
               for severity in ("blocking", "warning", "waived", "pending")}
    result = {
        "contract": {"spec_format": spec_format,
                     "contract_version": contract.version if contract else None},
        "verdict": {EXIT_VALID: "valid", EXIT_INVALID: "invalid"}.get(code, "error"),
        "exit_code": code,
        "errors": errors,
        "language": language,
        "profile": design.profile if design else None,
        "current_phase": design.current_phase if design else None,
        "target_gate": design.target_gate if design else None,
        "gates": {f"G{n}": {"approved": g.approved, "date": g.date, "waivers": g.waivers}
                  for n, g in sorted(design.gates.items())} if design else {},
        "summary": summary,
        "findings": [f.as_dict() for f in findings],
        "elements": [element_dict(e) for e in sorted(design.elements.values(),
                                                     key=lambda e: id_key(e.id, contract.known))]
        if design else [],
    }
    return result


def print_human(result: dict, show_pending: bool) -> None:
    for error in result["errors"]:
        print(f"error: {error}")
    for finding in result["findings"]:
        if finding["severity"] == "pending" and not show_pending:
            continue
        where = finding["file"] or "-"
        if finding["line"]:
            where += f":{finding['line']}"
        gate = f" {finding['gate']}" if finding["gate"] else ""
        print(f"{where}: {finding['severity']} [{finding['rule']}{gate}] {finding['message']}")
    summary = result["summary"]
    approved = [gate for gate, record in result["gates"].items() if record["approved"]]
    pending_hint = "" if show_pending or not summary["pending"] else " (list them with --pending)"
    print(f"{summary['blocking']} blocking, {summary['warning']} warning, {summary['waived']} waived, "
          f"{summary['pending']} pending"
          f"{pending_hint}; spec_format {result['contract']['spec_format']}, contract "
          f"{result['contract']['contract_version']}, language {result['language']}, profile "
          f"{result['profile']}, gates approved: {', '.join(approved) or 'none'}. "
          f"Verdict: {result['verdict']}.")


# --------------------------------------------------------------------------
# Entry point


def load_contract(path: Path = CONTRACT_PATH) -> Contract:
    try:
        return Contract(json.loads(path.read_text(encoding="utf-8")))
    except (OSError, ValueError, KeyError) as error:
        raise InputError(f"cannot read the contract {path}: {error}") from error


def resolve(args: argparse.Namespace) -> Tuple[Path, dict]:
    if args.project:
        project = Path(args.project)
        if not project.is_dir():
            raise InputError(f"project directory not found: {project}")
        config_path = Path(args.config) if args.config else project / "design.config.yaml"
        if not config_path.is_file():
            raise FormatError(f"{config_path} not found: spec_format is not declared")
        config = read_config(config_path)
        design_dir = Path(args.design_dir) if args.design_dir else project / config.get("output_dir", "design")
        return design_dir, config
    if not args.design_dir:
        raise InputError("give DESIGN_DIR or --project")
    if not args.config:
        raise FormatError("no configuration given (--config or --project): spec_format is not declared")
    config_path = Path(args.config)
    if not config_path.is_file():
        raise FormatError(f"{config_path} not found: spec_format is not declared")
    return Path(args.design_dir), read_config(config_path)


def main(argv: Optional[List[str]] = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("design_dir", nargs="?", metavar="DESIGN_DIR", help="the design directory")
    parser.add_argument("--project", metavar="DIR", help="project directory holding design.config.yaml")
    parser.add_argument("--config", metavar="FILE", help="path of design.config.yaml")
    parser.add_argument("--gate", metavar="Gn", help="check as if the gates up to Gn were being approved")
    parser.add_argument("--format", choices=("human", "json"), default="human")
    parser.add_argument("--pending", action="store_true", help="also list the pending findings")
    parser.add_argument("--write-matrix", action="store_true",
                        help="regenerate the generated block of traceability.md, then check")
    args = parser.parse_args(argv)

    contract = design = None
    language = spec_format = None
    errors: List[str] = []
    try:
        if args.gate and not GATE_CELL.match(args.gate):
            raise InputError(f"--gate expects G1 to G12; found {args.gate!r}")
        contract = load_contract()
        design_dir, config = resolve(args)
        raw_format = config.get("spec_format")
        if raw_format is None or raw_format == "":
            raise FormatError("design.config.yaml declares no spec_format")
        if not re.fullmatch(r"\d+", str(raw_format)):
            raise FormatError(f"spec_format must be an integer; found {raw_format!r}")
        spec_format = int(raw_format)
        if spec_format != contract.spec_format:
            raise FormatError(f"spec_format {spec_format} is not supported; this validator reads "
                              f"spec_format {contract.spec_format}")
        language = config.get("language") or "en"
        if language not in contract.data["languages"]:
            raise InputError(f"unknown language {language!r}; expected one of "
                             f"{', '.join(contract.data['languages'])}")
        design = Design(contract, design_dir, language, config, args.gate)
        design.run()
        if args.write_matrix and design.docs.get("traceability.md") is not None:
            write_matrix(design)
            design = Design(contract, design_dir, language, config, args.gate)
            design.run()
        design.classify()
        code = EXIT_INVALID if any(f.severity == "blocking" for f in design.findings) else EXIT_VALID
    except InputError as error:
        code, errors, design = EXIT_INPUT, [str(error)], None
    except FormatError as error:
        code, errors, design = EXIT_FORMAT, [str(error)], None

    result = report(design, contract, code, errors, language, spec_format)
    if args.format == "json":
        print(json.dumps(result, ensure_ascii=False, indent=2))
    else:
        print_human(result, args.pending)
    return code


if __name__ == "__main__":
    sys.exit(main())
