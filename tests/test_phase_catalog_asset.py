"""Ensure the published machine-readable catalog matches the skill."""
import json
from pathlib import Path
import re
import unittest


ROOT = Path(__file__).resolve().parents[1]


class PhaseCatalogAsset(unittest.TestCase):
    def test_catalog_matches_skill(self):
        text = (ROOT / "SKILL.md").read_text(encoding="utf-8")
        catalog = json.loads((ROOT / "assets/phase-catalog.json").read_text(encoding="utf-8"))
        self.assertEqual(catalog["schemaVersion"], 1)
        table = text.split("## Phase catalog\n", 1)[1].split("## ", 1)[0]
        expected = []
        for line in table.splitlines():
            if line.startswith("| `"):
                phase_id, selection, skill, purpose, requirements, variants = (
                    cell.strip() for cell in line.strip("|").split("|")
                )
                expected.append({
                    "id": phase_id.strip("`"), "required": selection == "Required",
                    "skill": skill, "purpose": purpose, "requirements": requirements,
                    "variants": variants.split(", "),
                })
        self.assertGreater(len(expected), 0)
        self.assertEqual(
            [{key: phase[key] for key in expected[0]} for phase in catalog["phases"]],
            expected,
        )
        ids = [phase["id"] for phase in catalog["phases"]]
        self.assertEqual(len(ids), len(set(ids)))
        self.assertTrue({"team-mode", "memory-policy"}.issubset(ids))

    def test_standalone_actions_are_documented(self):
        text = (ROOT / "SKILL.md").read_text(encoding="utf-8")
        entrypoints = text.split("Existing standalone entrypoints", 1)[1].split("select only", 1)[0]
        documented = set(re.findall(r"`:(.*?)`", entrypoints))
        catalog = json.loads((ROOT / "assets/phase-catalog.json").read_text(encoding="utf-8"))
        aliases = {phase["id"]: phase["action"] for phase in catalog["phases"]}
        self.assertIsNone(aliases["roadmap"])
        self.assertEqual(aliases["agents"], "rules")
        self.assertEqual(aliases["visual-design"], "design")
        self.assertEqual(aliases["team-mode"], "team")
        self.assertEqual(aliases["memory-policy"], "memory")
        self.assertTrue(set(aliases.values()) - {None} <= documented)


if __name__ == "__main__":
    unittest.main()
