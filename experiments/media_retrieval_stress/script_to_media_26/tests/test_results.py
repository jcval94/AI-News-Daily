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
        with mock.patch.object(B, "read", lambda p, d=None: decisions if str(p).endswith("decisions.json") else {"candidates": {"s17|commons:image1": 1, "s17|commons:image2": 0}} if str(p).endswith("relevance.json") else original(p, d)):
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


if __name__ == "__main__":
    unittest.main()
