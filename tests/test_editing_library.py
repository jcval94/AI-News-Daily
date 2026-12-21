from __future__ import annotations

import json
import shutil
import subprocess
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
            Image.new("RGB", size, (225, 210, len(self.rows))).save(self.episode / name)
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
                 provider="commons", license_name="CC0", source="https://example.org/item-4",
                 provenance={"relation": "exact", "source_asset_id": "catalogue:item-4"})
        self.inputs()
        bundle = build_library(self.episode)
        self.assertEqual(bundle["summary"]["status"], {"MISSING_OR_BROKEN": 1, "READY_FOR_LOCAL_EDIT": 2, "REVIEW": 1})
        self.assertIn("generic_media_not_documentary_evidence", bundle["cues"][1]["problems"])
        self.assertEqual(bundle["cues"][0]["details"]["sha256"], file_digest(self.episode / "context.png"))
        self.assertEqual(bundle["summary"]["reused_physical_media"], [])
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

    def test_coverage_merges_overlapping_seconds_without_moving_status(self):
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
        self.assertEqual(report["unique_ready_by_type"], {"image": 2})
        self.assertEqual(report["ready_cue_seconds"], 6)
        self.assertEqual(report["planned_cue_seconds"], 10)
        self.assertEqual(report["targets"]["planned_coverage_percent"]["observed"], 60)
        self.assertEqual(report["targets"]["unique_ready_assets"], {"observed": 2, "target": 5, "gap": 3})
        self.assertEqual(report["evidence_cues_without_ready_documentary"], ["slot_003"])
        self.assertEqual(report["sections"][0]["open_cue_ids"], ["slot_003"])
        with self.assertRaisesRegex(ValueError, "invalid coverage targets"):
            build_library(self.episode, {"planned_coverage_percent": 101})

    def check_blocked(self, reason, status="REVIEW"):
        self.inputs()
        bundle = build_library(self.episode)
        self.assertEqual(bundle["coverage"]["ready_cue_seconds"], 0)
        for cue in bundle["cues"]:
            self.assertEqual(cue["status"], status)
            self.assertIn(reason, cue["problems"])

    def test_conflicting_hashes_in_all_three_inputs(self):
        self.add("a", name="a.png")
        self.rows[0]["rendition_id"] = file_digest(self.episode / "a.png")
        for row in (self.rows[0], self.timeline[0]["media"], self.credits[0]):
            with self.subTest(fields=list(row)):
                row["sha256"] = "0" * 64
                self.check_blocked("recorded_hash_mismatch", "MISSING_OR_BROKEN")
                del row["sha256"]

    def test_discordant_rights_identity_and_edit_blockers(self):
        self.add("a", name="a.png")
        for key, value, reason in [
            ("creator", "Other", "credit_creator_mismatch"),
            ("license", "CC0", "credit_license_mismatch"),
            ("source_url", "https://example.org/other", "credit_source_url_mismatch"),
            ("provider", "commons", "credit_provider_mismatch"),
            ("shot_number", 42, "credit_shot_number_mismatch"),
            ("requires_attribution", True, "attribution_flag_mismatch"),
        ]:
            with self.subTest(key=key):
                self.rows[0].update(creator="Test", shot_number=1)
                self.credits[0] = {**self.rows[0], key: value}
                self.check_blocked(reason)
        self.credits[0] = self.rows[0].copy()
        for key, value in (("blockers", ["pending"]), ("usable_for_edit", False), ("available", False)):
            self.timeline[0]["media"] = {"file": "a.png", key: value}
            self.check_blocked("edit_manifest_not_usable")
        self.timeline[0]["media"] = {"file": "a.png", "license": "CC0"}
        self.check_blocked("edit_license_mismatch")

    def test_unknown_licenses_and_required_attribution(self):
        self.add("a", name="a.png", provider="commons", source="https://example.org/item")
        for name in ("Unknown", "Not public domain", "CC BY NC", "CC BY-ND 4.0"):
            with self.subTest(name=name):
                self.rows[0]["license"] = self.credits[0]["license"] = name
                self.check_blocked("unknown_or_incompatible_license")
        self.rows[0]["license"] = self.credits[0]["license"] = "CC BY 4.0"
        self.check_blocked("incomplete_attribution")
        self.credits[0].update(requires_attribution=True, creator=" ")
        self.check_blocked("incomplete_attribution")
        self.credits[0]["creator"] = "Photographer"
        self.inputs()
        self.assertEqual(build_library(self.episode)["cues"][0]["status"], "READY_FOR_LOCAL_EDIT")

    def test_overlapping_evidence_context_and_stock_with_exact_tag(self):
        exact = {"relation": "exact", "source_asset_id": "catalogue:123"}
        self.add("context", name="a.png")
        self.add("proof", name="b.png", role="evidence", provenance=exact,
                 provider="commons", source="https://example.org/123", license_name="Public domain")
        self.add("stock", name="c.png", role="evidence", provenance=exact)
        self.timeline[0].update(start_seconds=0, end_seconds=6)
        self.timeline[1].update(start_seconds=2, end_seconds=5)
        self.timeline[2].update(start_seconds=4, end_seconds=8)
        self.inputs()
        data = export(self.episode, self.root / "out")
        report = data["coverage"]
        self.assertEqual(report["intervals"], {
            "planned": [[0, 8]], "ready": [[0, 6]], "context_ready": [[0, 6]],
            "evidence_planned": [[2, 8]], "evidence_ready": [[2, 5]],
        })
        self.assertEqual(report["ready_cue_seconds"], 6)
        self.assertEqual(report["evidence_ready_seconds"], 3)
        self.assertEqual(report["evidence_cues_without_ready_documentary"], ["stock"])
        self.assertEqual(data["cues"][2]["status"], "REVIEW")
        self.assertIn("generic_media_not_documentary_evidence", data["cues"][2]["problems"])
        for filename in ("index.html", "cues.csv", "library.json"):
            self.assertIn("generic_media_not_documentary_evidence", (self.root / "out" / filename).read_text())

    def test_duplicate_rows_cues_and_identical_bytes_fail_closed(self):
        self.add("a", name="a.png")
        self.rows.append(self.rows[0].copy())
        self.check_blocked("duplicate_manifest_file", "MISSING_OR_BROKEN")
        self.rows.pop()
        self.credits.append(self.credits[0].copy())
        self.check_blocked("duplicate_credit_file")
        self.credits.pop()
        self.add("a", name="b.png")
        self.check_blocked("duplicate_cue_id", "MISSING_OR_BROKEN")
        self.timeline[1]["cue_id"] = "b"
        shutil.copyfile(self.episode / "a.png", self.episode / "b.png")
        self.check_blocked("duplicate_physical_media")
        summary = build_library(self.episode)["summary"]
        self.assertEqual(summary["reused_physical_media"][0]["cue_ids"], ["a", "b"])
        self.timeline[1]["media"]["file"] = "a.png"
        self.check_blocked("duplicate_physical_media")

    @unittest.skipUnless(shutil.which("ffmpeg") and shutil.which("ffprobe"), "requires FFmpeg")
    def test_video_duration_excludes_audio_and_applies_offset(self):
        self.add("movie", name="clip.mp4", write_file=False)
        self.rows[0]["asset_type"] = self.credits[0]["asset_type"] = "video"
        clip = self.episode / "clip.mp4"
        subprocess.run(["ffmpeg", "-v", "error", "-f", "lavfi", "-i", "color=s=1280x720:r=10:d=1",
                        "-f", "lavfi", "-i", "anullsrc=d=4", "-c:v", "mpeg4", "-c:a", "aac", str(clip)],
                       check=True)
        self.check_blocked("clip_too_short_for_cue", "MISSING_OR_BROKEN")
        self.timeline[0].update(start_seconds=19.5, end_seconds=20.25)
        self.rows[0]["original_offset_seconds"] = 0.26
        self.check_blocked("clip_too_short_for_cue", "MISSING_OR_BROKEN")
        self.rows[0]["original_offset_seconds"] = 0.25
        self.inputs()
        bundle = build_library(self.episode)
        self.assertEqual(bundle["coverage"]["ready_opening_video_seconds"], 0.5)
        self.assertEqual(bundle["cues"][0]["details"]["duration_seconds"], 1)
        clip.write_bytes(b"bad video")
        self.check_blocked("video_decode_failed", "MISSING_OR_BROKEN")

    def test_manifest_must_match_segment_but_search_retries_are_not_blockers(self):
        self.add("a", name="a.png")
        self.rows[0].update(start_seconds=0, errors=["earlier search HTTP 429"])
        self.check_blocked("manifest_segment_mismatch", "MISSING_OR_BROKEN")
        self.rows[0].update(start_seconds=1, evidence_ids=["unexpected"])
        self.check_blocked("evidence_ids_mismatch")
        self.rows[0]["evidence_ids"] = []
        self.timeline[0]["media"].update(usable_for_edit=True, errors=self.rows[0]["errors"])
        self.inputs()
        self.assertEqual(build_library(self.episode)["cues"][0]["status"], "READY_FOR_LOCAL_EDIT")
