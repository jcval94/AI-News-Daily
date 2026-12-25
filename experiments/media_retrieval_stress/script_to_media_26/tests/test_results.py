"""Métricas, estados y galería con datos inventados. Nada de esto entra en los resultados."""
from __future__ import annotations

import json
import shutil
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from experiments.media_retrieval_stress.script_to_media_26.s2m import build as B

RIGHTS = {"license": "CC BY 4.0", "status": "eligible", "attribution": True, "reason": "x"}


def asset(i, modality, **more):
    return {"asset_id": f"s17-{modality[0]}{i:02d}", "candidate_id": f"commons:{modality}{i}", "scene_id": "s17", "modality": modality, "provider": "commons", "found_by": "C", "query": "q", "origin": "automatic",
            "state": "TECHNICALLY_VALID", "identity_in_text": True, "title": f"Prueba {modality} {i}", "creator": "Alguien", "source_url": "https://example.test/a", "rights": RIGHTS, "sha256": f"{modality}{i}", "bytes": 1000000,
            "seconds": 2, "technical": {"width": 1920, "height": 1080}, "semantic_auto": {"score": .9}, "file": f"media/{modality}{i}", **more}


class Results(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.tmp)
        (self.tmp / "s17").mkdir()
        assets = [asset(1, "image"), asset(2, "image"), asset(1, "video"), asset(2, "video", rights={**RIGHTS, "status": "review_required"}), asset(1, "audio", state="DOWNLOADED", file=None)]
        cands = [{"scene_id": "s17", "strategy": "C", "modality": "image", "rank": i, "provider": "commons", "searched_with": "commons", "query": "q", "candidate_id": f"commons:image{i}", "title": "t", "source_url": "u",
                  "identity_in_text": True, "lexical_score": 1, "rights": RIGHTS} for i in (1, 2)]
        case = {"scene_id": "s17", "queries": [{"scene_id": "s17", "strategy": "C", "modality": "image", "provider": "commons", "query": "q", "status": "ok", "count": 2, "seconds": 1}], "candidates": {"C:image": cands},
                "assets": assets, "acquisition": [], "picks": {"D:image": ["s17-i01", "s17-i02"], "D:video": ["s17-v01"], "E:video": ["s17-v02"], "D:audio": ["s17-a01"], "C:image": ["s17-i01", "s17-i02"]}}
        (self.tmp / "s17/case.json").write_text(json.dumps(case))
        decisions = {"assets": {"s17-i01": {"verdict": "exact", "why": "", "basis": "vista"}, "s17-i02": {"verdict": "reject", "why": "Serie 2", "basis": "vista"},
                                "s17-v01": {"verdict": "exact", "why": "", "basis": "vista"}, "s17-v02": {"verdict": "contextual", "why": "", "basis": "vista"}}}
        original = B.read
        with mock.patch.object(B, "read", lambda p, d=None: decisions if str(p).endswith("decisions.json") else {"candidates": {"s17|commons:image1": 1, "s17|commons:image2": 0}} if str(p).endswith("relevance.json") else {"scenes": {}} if str(p).endswith("placements.json") else original(p, d)):
            self.data = B.build(self.tmp)

    def test_states_never_hide_each_other(self):
        s = {a["asset_id"]: a["status"] for a in self.data["assets"]}
        self.assertEqual(s, {"s17-i01": "READY_FOR_LOCAL_EDIT", "s17-i02": "REJECTED", "s17-v01": "READY_FOR_LOCAL_EDIT", "s17-v02": "RIGHTS_PENDING", "s17-a01": "DOWNLOADED"})

    def test_counts_and_denominators(self):
        m = self.data["metrics"]
        self.assertEqual({k: m["by_modality"]["image"][k] for k in ("target", "downloaded", "valid", "delivered", "exact", "editable")}, {"target": 52, "downloaded": 2, "valid": 2, "delivered": 1, "exact": 1, "editable": 1})
        self.assertEqual(m["by_modality"]["audio"]["delivered"], 0)
        self.assertEqual(m["by_strategy"]["C"]["image"]["precision_at_5"], {"n": 1, "of": 2, "rate": .5})
        self.assertEqual(m["by_strategy"]["C"]["image"]["top1_correct"]["n"], 1)
        self.assertEqual(m["by_strategy"]["D"]["image"]["false_positives"], {"n": 1, "of": 2, "rate": .5})
        self.assertEqual(len(m["pending_scenes"]), 25)

    def test_contextual_goes_to_contextual_moments_and_gaps_have_a_reason(self):
        used = {n["asset_id"]: n for n in self.data["needs"] if n["asset_id"]}
        self.assertEqual(set(used), {"s17-i01", "s17-v01", "s17-v02"})
        self.assertEqual(used["s17-v02"]["coverage"], "contextual")
        self.assertEqual({(f["modality"], f["reason"]) for f in self.data["failures"]}, {("image", "no_paso_la_verificacion"), ("audio", "sin_candidatos")})
        self.assertFalse(any(g["counts_as_recovered"] for g in self.data["generated"]))

    def test_editorial_placement_is_reported_apart_from_the_machine(self):
        scene = {"scene_id": "s17", "moments": [{"moment_id": f"s17-m{i}", "phrase": f"f{i}", "enter_s": i, "duration_s": 4, "modalities": x, "need_kind": "exact", "editorial_alternative": ""} for i, x in ((1, ["image"]), (2, ["audio"]))]}
        files = [{**asset(i, "image"), "verdict": "exact"} for i in (1, 2, 3)]
        needs, placed = B.place(scene, files, [{"asset_id": "s17-i01", "moment": 1}, {"asset_id": "s17-i02", "moment": 2, "coverage": "contextual"}])
        self.assertEqual([(n["moment_id"], n["asset_id"], n["coverage"]) for n in needs], [("s17-m1", "s17-i01", "exact"), ("s17-m2", None, "none")])
        self.assertEqual([p["coverage"] for p in placed], ["exact", "contextual"])
        with self.assertRaises(ValueError):      # no se rellena por encima del objetivo
            B.place(scene, files, [{"asset_id": f"s17-i0{i}", "moment": 1} for i in (1, 2, 3)])
        with self.assertRaises(ValueError):      # lo rechazado no se coloca
            B.place(scene, [{**asset(1, "image"), "verdict": "reject"}], [{"asset_id": "s17-i01", "moment": 1}])

    def test_a_doubt_about_rights_blocks_editing(self):
        a = {**asset(1, "video"), "rights": RIGHTS}
        self.assertEqual(B.status(a, {"verdict": "exact"}), "READY_FOR_LOCAL_EDIT")
        self.assertEqual(B.status(a, {"verdict": "exact", "rights_hold": "el video dice «All rights reserved»"}), "RIGHTS_PENDING")

        self.assertEqual(B.status({**a, "creator": ""}, {"verdict": "exact"}), "RIGHTS_PENDING")      # CC BY sin autor: no hay a quién dar crédito
        self.assertEqual(B.status({**a, "creator": "", "rights": {**RIGHTS, "attribution": False}}, {"verdict": "exact"}), "READY_FOR_LOCAL_EDIT")

    def test_sound_taken_from_a_clip_stays_dependent(self):
        import subprocess
        from experiments.media_retrieval_stress.script_to_media_26.s2m import finish as F
        folder = self.tmp / "s17"
        for d in ("media", "sheets"):
            (folder / d).mkdir(exist_ok=True)
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", "color=red:s=64x64:d=5", "-f", "lavfi", "-i", "sine=440:d=5", "-shortest", str(folder / "media/s17-v01.mp4")], check=True)
        video = {**asset(1, "video"), "file": "media/s17-v01.mp4", "segment": {"in_s": 40.0, "out_s": 45.0}}
        case = mock.Mock(folder=folder, scene={}, config={"segment_seconds": {"audio": 12.0}, "frame_seconds": 5}, state={"assets": [video], "picks": {}})
        got = F.derive(case, {"scene_id": "s17", "derive_from": "s17-v01"}, None)
        self.assertEqual((got["asset_id"], got["derived_from"], got["origin"]), ("s17-a01", "s17-v01", "manual"))
        self.assertEqual((got["segment"]["in_s"], got["segment"]["after_first_30s"]), (40.0, True))
        self.assertEqual(got["rights"], video["rights"])


class SecondRound(unittest.TestCase):
    """La cosa misma o nada: lo que se entrega en la segunda ronda."""

    def setUp(self):
        self.lab = Path(B.HERE)
        self.review = json.loads((self.lab / "review/second_round.json").read_text("utf-8"))["scenes"]

    def test_no_loose_piece_survives(self):
        decisions = json.loads((self.lab / "review/decisions.json").read_text("utf-8"))["assets"]
        self.assertEqual(len(self.review), 26)
        for sid, s in self.review.items():
            for f in s["files"]:
                self.assertNotEqual(decisions[f["asset_id"]]["verdict"], "reject")
                self.assertTrue(f["level"] == "exacto" or f.get("detail"), f["asset_id"])      # «casi» siempre dice qué cambia
        for sid in ("s01", "s07", "s09", "s11"):                                               # ni barajas, ni ruletas, ni albercas
            self.assertEqual(self.review[sid]["files"], [])
            self.assertTrue(self.review[sid]["links"])

    def test_every_link_says_who_owns_it_and_what_to_do(self):
        for s in self.review.values():
            for x in s["links"]:
                self.assertTrue(x["url"].startswith("https://") and x["owner"] and x["license"] and x["how"], x["url"])
                self.assertIn(x["use"], ("libre", "permiso", "compra", "duda"))
                self.assertTrue(x["seen"] or not x["minutes"] or "Capítulo" in x["minutes"][0][1], x["url"])      # no hay minuto sin haberlo visto, salvo los capítulos que publica la propia página


if __name__ == "__main__":
    unittest.main()
