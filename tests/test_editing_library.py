from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path

from PIL import Image

from pipeline.editing_library import build_library, export, file_digest


class EditingLibraryTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.episode = self.root / "episode"
        self.episode.mkdir()
        self.rows, self.credits, self.timeline = [], [], []

    def add(self, cue, *, name, provider="pexels", license_name="Pexels License",
            role="context", write_file=True, source="https://www.pexels.com/photo/item-1/",
            credit=True, size=(1280, 720), provenance=None, excerpt="Texto"):
        row = {"file": name, "provider": provider, "license": license_name, "license_valid": True,
               "asset_type": "image", "source_url": source}
        if provenance:
            row["media_provenance"] = provenance
        if name:
            self.rows.append(row)
            if credit:
                self.credits.append({**row, "creator": "Test"})
        if name and write_file:
            Image.new("RGB", size, (225, 210, 130)).save(self.episode / name)
        self.timeline.append({"cue_id": cue, "start_seconds": 1, "end_seconds": 4,
                              "section": {"section_key": "opening", "evidence_ids": ["proof"] if role == "evidence" else []},
                              "script_anchor": {"excerpt": excerpt}, "director": {"visual_role": role},
                              "media": {"file": name}})

    def inputs(self):
        for file, payload in [
            ("edit_manifest.json", {"episode_date": "2026-09-25", "timing": {"basis": "estimated"}, "timeline": self.timeline}),
            ("manifest.json", self.rows), ("credits.json", {"entries": self.credits}),
        ]:
            (self.episode / file).write_text(json.dumps(payload), encoding="utf-8")

    def test_groups_physical_stock_and_distinguishes_evidence(self):
        self.add("slot_001", name="context.png")
        self.add("slot_002", name="generic.png", role="evidence")
        self.add("slot_003", name="missing.png", write_file=False)
        self.add("slot_004", name="exact.png", role="evidence",
                 provenance={"relation": "exact", "source_asset_id": "catalogue:item-4"})
        self.inputs()
        bundle = build_library(self.episode)
        self.assertEqual(bundle["summary"]["status"], {"MISSING_OR_BROKEN": 1, "READY_FOR_LOCAL_EDIT": 2, "REVIEW": 1})
        self.assertIn("generic_media_not_documentary_evidence", bundle["cues"][1]["problems"])
        self.assertEqual(bundle["cues"][0]["details"]["sha256"], file_digest(self.episode / "context.png"))
        self.assertEqual(len(bundle["summary"]["reused_physical_media"]), 1)
        self.assertEqual(bundle["cues"][3]["asset_class"], "documentary_candidate")

    def test_does_not_confuse_files_placeholders_or_credits(self):
        self.add("slot_001", name="fallback.png", provider="generated_fallback", license_name="Generated locally", source="")
        self.add("slot_002", name="unknown.png", credit=False)
        self.add("slot_003", name="upscale.png", size=(512, 288))
        self.add("slot_004", name="broken.png", write_file=False)
        (self.episode / "broken.png").write_text("not an image", encoding="utf-8")
        self.inputs()
        rows = build_library(self.episode)["cues"]
        self.assertIn("placeholder_never_edit_ready", rows[0]["problems"])
        self.assertIn("rights_or_credit_needs_review", rows[1]["problems"])
        self.assertIn("below_720_short_edge", rows[2]["problems"])
        self.assertEqual(rows[3]["status"], "MISSING_OR_BROKEN")

    def test_rejects_traversal_and_unsafe_links_and_keeps_bytes_out(self):
        self.add("slot_001", name="../not-allowed.png", write_file=False, source="javascript:alert(1)",
                 excerpt="@formula <img onerror=evil>")
        self.inputs()
        out = self.root / "handoff"
        bundle = export(self.episode, out)
        self.assertFalse(bundle["contains_media_bytes"])
        self.assertIn("unreadable_or_unsafe_media_path", bundle["cues"][0]["problems"])
        self.assertEqual({p.name for p in out.iterdir()}, {"index.html", "library.json", "cues.csv"})
        page = (out / "index.html").read_text(encoding="utf-8")
        self.assertNotIn("javascript:", page)
        self.assertIn("&lt;img", page)
        self.assertIn("'@formula", (out / "cues.csv").read_text(encoding="utf-8-sig"))
        with self.assertRaises(ValueError):
            export(self.episode, out)
        with self.assertRaises(ValueError):
            export(self.episode, self.episode / "not-canonical")

    def test_coverage_deduplicates_bytes_and_overlapping_seconds_without_moving_status(self):
        self.add("slot_001", name="a.png")
        self.add("slot_002", name="b.png")
        self.add("slot_003", name="c.png", role="evidence")
        self.timeline[0]["start_seconds"], self.timeline[0]["end_seconds"] = 0, 4
        self.timeline[1]["start_seconds"], self.timeline[1]["end_seconds"] = 2, 6
        self.timeline[2]["start_seconds"], self.timeline[2]["end_seconds"] = 6, 10
        self.inputs()
        bundle = build_library(self.episode, {"unique_ready_assets": 5})
        report = bundle["coverage"]
        self.assertEqual(bundle["summary"]["status"], {"READY_FOR_LOCAL_EDIT": 2, "REVIEW": 1})
        self.assertEqual(report["unique_ready_by_type"], {"image": 1})
        self.assertEqual(report["ready_cue_seconds"], 6)
        self.assertEqual(report["planned_cue_seconds"], 10)
        self.assertEqual(report["targets"]["planned_coverage_percent"]["observed"], 60)
        self.assertEqual(report["targets"]["unique_ready_assets"], {"observed": 1, "target": 5, "gap": 4})
        self.assertEqual(report["evidence_cues_without_ready_documentary"], ["slot_003"])
        self.assertEqual(report["sections"][0]["open_cue_ids"], ["slot_003"])
        with self.assertRaisesRegex(ValueError, "invalid coverage targets"):
            build_library(self.episode, {"planned_coverage_percent": 101})
