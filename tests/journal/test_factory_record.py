"""factory_record.v1: structural checks on the example records, stdlib only.

The schema (schemas/factory_record.v1.schema.json) states the shape; these
checks enforce the rules the schema cannot express: handoffs must carry
continuation and verification, every continuation prerequisite must name an
action in the same record, and a columnar table must round-trip to rows.
Each rule has a negative case that must fail (AGENTS.md Test Quality Rules).
"""
import copy
import json
import pathlib
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[2]
EXAMPLES = ROOT / "schemas" / "examples"
RECORD_TYPES = {"handoff", "decision_set", "todo", "po_intelligence", "engineering_intelligence"}
REQUIRED = ["schema_version", "record_type", "record_id", "producer", "workstream", "date", "sources"]


def problems(record):
    out = []
    for key in REQUIRED:
        if key not in record:
            out.append(f"missing {key}")
    if record.get("schema_version") != "factory_record.v1":
        out.append("schema_version")
    if record.get("record_type") not in RECORD_TYPES:
        out.append("record_type")
    if record.get("record_type") == "handoff":
        if "continuation" not in record:
            out.append("handoff without continuation")
        if "verification" not in record:
            out.append("handoff without verification")
    if record.get("record_type") == "po_intelligence":
        if not record.get("decisions") and not record.get("table"):
            out.append("po_intelligence without content")
    cont = record.get("continuation", {})
    ids = {a["id"] for a in cont.get("next_actions", [])}
    for action in cont.get("next_actions", []):
        for pre in action.get("prerequisites", []):
            if pre not in ids:
                out.append(f"prerequisite {pre} not in record")
        if action.get("owner") not in ("owner", "agent"):
            out.append("owner")
    table = record.get("table")
    if table:
        width = len(table["columns"])
        for row in table["rows"]:
            if len(row) != width:
                out.append("table row width")
    return out


def rows_from_table(table):
    return [dict(zip(table["columns"], row)) for row in table["rows"]]


class FactoryRecordExamples(unittest.TestCase):
    def load(self, name):
        return json.loads((EXAMPLES / name).read_text(encoding="utf-8"))

    def test_handoff_example_is_structurally_valid(self):
        self.assertEqual(problems(self.load("factory_record.v1.handoff.example.json")), [])

    def test_decision_set_example_is_structurally_valid(self):
        self.assertEqual(problems(self.load("factory_record.v1.decision_set.example.json")), [])

    def test_columnar_table_round_trips(self):
        table = self.load("factory_record.v1.decision_set.example.json")["table"]
        rows = rows_from_table(table)
        back = {"columns": table["columns"], "rows": [[r[c] for c in table["columns"]] for r in rows]}
        self.assertEqual(back, table)
        self.assertEqual(len(rows), len(table["rows"]))

    # Negative cases: each rule must fail on the defect it names.
    def test_handoff_without_continuation_fails(self):
        record = self.load("factory_record.v1.handoff.example.json")
        del record["continuation"]
        self.assertIn("handoff without continuation", problems(record))

    def test_unresolved_prerequisite_fails(self):
        record = self.load("factory_record.v1.handoff.example.json")
        record["continuation"]["next_actions"][1]["prerequisites"] = ["no-such-action"]
        self.assertIn("prerequisite no-such-action not in record", problems(record))

    def test_ragged_table_fails(self):
        record = self.load("factory_record.v1.decision_set.example.json")
        record = copy.deepcopy(record)
        record["table"]["rows"][0] = record["table"]["rows"][0][:2]
        self.assertIn("table row width", problems(record))

    def test_pointer_only_po_intelligence_fails(self):
        # F-0206: a po_intelligence record that only points at RC1-RC12 outside
        # itself must fail. Its content (decisions or a table) must be inside it.
        record = self.load("factory_record.v1.decision_set.example.json")
        record = copy.deepcopy(record)
        record["record_type"] = "po_intelligence"
        record.pop("decisions", None)
        record.pop("table", None)
        record["references_outside_record"] = ["RC1-RC12 recommendations"]
        self.assertIn("po_intelligence without content", problems(record))


if __name__ == "__main__":
    unittest.main()
