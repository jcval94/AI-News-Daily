"""Pruebas sin red ni modelos: contratos, congelamiento, ceguera, derechos, identidad y un caso completo con medios sintéticos."""
from __future__ import annotations

import hashlib
import json
import re
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

from experiments.media_retrieval_stress.harness.contracts import validate
from experiments.media_retrieval_stress.harness.evaluate import evaluate_planner
from experiments.media_retrieval_stress.harness.models import PlannerOutput, StressCase
from experiments.media_retrieval_stress.script_to_media_26.s2m import av, rights
from experiments.media_retrieval_stress.script_to_media_26.s2m.run_case import Case, main as run_main
from experiments.media_retrieval_stress.script_to_media_26.s2m.search import lexical, queries
from pipeline.video_contract_v1 import validate as t13

LAB = Path(__file__).resolve().parents[1]
CONFIG = json.loads((LAB / "config.json").read_text("utf-8"))
SCENES = json.loads((LAB / "input/media_requests.json").read_text("utf-8"))["scenes"]
SCRIPT = json.loads((LAB / "input/script.json").read_text("utf-8"))
ORACLE = LAB / "oracle"


class Inputs(unittest.TestCase):
    def test_script_follows_the_shared_contract(self):
        script, _ = t13.load(LAB / "input/script.json")
        t13.validate_script(script)
        self.assertTrue(script["synthetic"])
        for s in script["scenes"]:
            a, b = s["times"]["estimated"]
            self.assertTrue(15 <= b - a <= 30, s["id"])

    def test_frozen_files_did_not_change(self):
        frozen = json.loads((LAB / "FREEZE.json").read_text("utf-8"))["sha256"]
        for name, digest in frozen.items():
            if name.startswith("oracle/") and not ORACLE.exists():
                continue
            self.assertEqual(hashlib.sha256((LAB / name).read_bytes()).hexdigest(), digest, name)

    def test_each_scene_asks_for_two_videos_one_audio_two_images_on_time(self):
        narration = {s["id"].split(":")[1]: s for s in SCRIPT["scenes"]}
        self.assertEqual(len(SCENES), 26)
        for s in SCENES:
            scene = narration[s["scene_id"]]
            a, b = scene["times"]["estimated"]
            self.assertIn(len(s["moments"]), (2, 3, 4))
            needs = [m for x in s["moments"] for m in x["modalities"]]
            self.assertEqual((needs.count("video"), needs.count("audio"), needs.count("image")), (2, 1, 2), s["scene_id"])
            for m in s["moments"]:
                self.assertIn(m["phrase"], scene["narration"])
                self.assertTrue(a <= m["enter_s"] < b)
                self.assertLessEqual(m["enter_s"] + m["duration_s"], b + .15)
                spoken = a + len(re.findall(r"\S+", scene["narration"][:scene["narration"].index(m["phrase"])])) / 2.5
                self.assertAlmostEqual(m["enter_s"], spoken, delta=.11)

    def test_budget_is_the_same_for_every_strategy(self):
        for s in SCENES:
            for m in ("image", "video", "audio"):
                for k in "ABCE":
                    self.assertTrue(1 <= len(queries(s, k, m, CONFIG)) <= 4)

    @unittest.skipUnless(ORACLE.exists(), "la búsqueda corre sin las respuestas")
    def test_plan_meets_the_lab_contract(self):
        cases = {c["id"]: c for c in json.loads((ORACLE / "ground_truth.json").read_text("utf-8"))["cases"]}
        for s in SCENES:
            case = cases[s["planner"]["case_id"]]
            validate("case.schema.json", case)
            validate("planner_output.schema.json", s["planner"])
            result = evaluate_planner(StressCase.model_validate(case), PlannerOutput.model_validate(s["planner"]))
            self.assertTrue(result["passed"], (s["scene_id"], result["failures"]))


class Blindness(unittest.TestCase):
    def test_search_code_never_names_the_answers(self):
        for name in ("search.py", "adapters.py", "web.py", "rights.py", "av.py", "models.py"):
            text = (LAB / "s2m" / name).read_text("utf-8")
            self.assertNotRegex(text, r"ground_truth|constraints\.json|oracle/")

    @unittest.skipUnless(ORACLE.exists(), "solo aplica con las respuestas a la vista")
    def test_runner_refuses_to_start_with_the_answers_present(self):
        with self.assertRaises(SystemExit):
            run_main(["--scenes", "s01", "--out", "/tmp/no-se-usa"])


class Rights(unittest.TestCase):
    def status(self, provider, raw, ip=False, trusted=False, **more):
        return rights.assess({"provider": provider, "license_raw": raw, **more}, ip, trusted)["status"]

    def test_rights(self):
        self.assertEqual(self.status("commons", "CC BY-SA 4.0"), "eligible")
        self.assertEqual(self.status("openverse", "by 2.0"), "eligible")
        self.assertEqual(self.status("openverse", "by-nc 4.0"), "ineligible")
        self.assertEqual(self.status("commons", "CC BY-SA 4.0", ip=True), "review_required")
        self.assertEqual(self.status("archive", "http://creativecommons.org/publicdomain/mark/1.0/"), "review_required")
        self.assertEqual(self.status("archive_field", "https://creativecommons.org/licenses/by/4.0/deed.es", trusted=True), "eligible")
        self.assertEqual(self.status("archive", ""), "unknown")
        self.assertEqual(self.status("peertube", "Attribution"), "review_required")
        self.assertEqual(self.status("nasa", "NASA", title="Copyright ESA", description=""), "review_required")


class Identity(unittest.TestCase):
    def scene(self, sid):
        return next(s for s in SCENES if s["scene_id"] == sid)

    def test_text_must_name_the_thing(self):
        ok = lambda sid, title, text="": lexical(self.scene(sid), {"title": title, "description": text})[0]
        self.assertTrue(ok("s12", "Mount St. Helens eruption", "May 18, 1980"))
        self.assertFalse(ok("s12", "Mount Rainier in summer"))
        self.assertFalse(ok("s17", "Jaguar in the Pantanal"))
        self.assertTrue(ok("s17", "1961 Jaguar E-Type"))
        self.assertFalse(ok("s19", "Rafflesia arnoldii"))
        self.assertFalse(ok("s25", "The Witch, movie poster"))


@unittest.skipUnless(shutil.which("ffmpeg"), "hace falta FFmpeg")
class Physical(unittest.TestCase):
    """Un caso de punta a punta con barras de color y tonos generados aquí."""

    @classmethod
    def setUpClass(cls):
        cls.tmp = Path(tempfile.mkdtemp())
        make = lambda *a: subprocess.run(["ffmpeg", "-v", "error", "-y", *a], check=True)
        # Los primeros 40 segundos son negros: el segmento útil aparece después.
        make("-f", "lavfi", "-i", "color=black:s=640x360:d=40:r=10", "-f", "lavfi", "-i", "testsrc=s=640x360:d=20:r=10", "-filter_complex", "[0][1]concat=n=2:v=1", str(cls.tmp / "late.webm"))
        make("-f", "lavfi", "-i", "sine=440:d=20", str(cls.tmp / "tone.wav"))
        make("-f", "lavfi", "-i", "anullsrc=d=20", str(cls.tmp / "mute.wav"))
        make("-f", "lavfi", "-i", "testsrc=s=1200x900:d=1", "-frames:v", "1", str(cls.tmp / "pic.jpg"))
        (cls.tmp / "fake.jpg").write_bytes(b"<html>no soy una imagen</html>")

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.tmp)

    def test_late_segment_and_failures(self):
        tmp, scene = self.tmp, dict(SCENES[16], underlying_ip=False)

        class FakeWeb:
            cache, requests, cache_hits = tmp / "cache", 0, 0

            def download(self, url, target, limit):
                shutil.copy(tmp / url, target)
                return {"bytes": target.stat().st_size, "sha256": hashlib.sha256(target.read_bytes()).hexdigest(), "seconds": 0}
        FakeWeb.cache.mkdir()
        case = Case(scene, CONFIG, tmp / "out", FakeWeb(), False)

        def cand(i, modality, file, license_="CC BY 4.0", title="1961 Jaguar E-Type"):
            c = {"provider": "openverse", "provider_asset_id": str(i), "modality": modality, "title": title, "description": "", "license_raw": license_, "media_url": file, "query": "q",
                 "strategy": "C", "candidate_id": f"x:{i}", "identity_in_text": True, "duration_s": None}
            return {**c, "rights": rights.assess(c, False, False)}
        case.search = lambda s: case.state["candidates"].update({
            f"{s}:image": [cand(1, "image", "fake.jpg"), cand(2, "image", "pic.jpg"), cand(3, "image", "pic.jpg", "by-nc 4.0")],
            f"{s}:video": [cand(4, "video", "late.webm")], f"{s}:audio": [cand(5, "audio", "mute.wav"), cand(6, "audio", "tone.wav")]})
        for m in ("image", "video"):
            case.state["candidates"][f"E:{m}"] = []
        case.run()
        a = {x["candidate_id"]: x for x in case.state["assets"]}
        self.assertEqual(a["x:1"]["state"], "DOWNLOADED")              # bajó, pero no se puede abrir
        self.assertEqual(a["x:2"]["state"], "TECHNICALLY_VALID")
        self.assertNotIn("x:3", a)                                      # sin derechos no se descarga
        self.assertGreaterEqual(a["x:4"]["segment"]["in_s"], 38)
        self.assertTrue(a["x:4"]["segment"]["after_first_30s"])
        clip = case.folder / a["x:4"]["file"]
        self.assertAlmostEqual(av.probe(clip)["duration_s"], 10, delta=.3)
        self.assertTrue(a["x:4"]["clip"]["decoded"])
        self.assertTrue(a["x:5"]["technical"]["silent"])
        self.assertEqual(case.state["picks"]["D:audio"], [a["x:6"]["asset_id"]])
        again = Case(scene, CONFIG, tmp / "out", FakeWeb(), False)
        self.assertTrue(again.state["done"])                            # se puede retomar


class IdentityRound(unittest.TestCase):
    """La queja de JC sobre la primera ronda: piezas sueltas en vez de la cosa."""

    def setUp(self):
        self.asks = {s["scene_id"]: s for s in json.loads((LAB / "input/identity_requests.json").read_text("utf-8"))["scenes"]}

    def test_parts_of_a_thing_never_pass_as_the_thing(self):
        from experiments.media_retrieval_stress.script_to_media_26.s2m.identity import named
        for sid, title, expected in (("s09", "Roulette wheel", False), ("s09", "Antique pocket watch", False), ("s09", "Time Wizard Yu-Gi-Oh! card", True),
                                     ("s02", "Bacha Khan Chowk, Mardan", False), ("s02", "Tractor pulling", False), ("s02", "Ghani Khan Baba", False), ("s02", "Arbab Khizer Hayat.jpg", True),
                                     ("s11", "RoBo doing its job in a pool", False), ("s26", "Epson LX-300+ printing", True), ("s18", "Superb lyrebird", False)):
            self.assertEqual(named({"title": title}, self.asks[sid]["must"]), expected, title)

    def test_only_the_owner_can_license_a_protected_character(self):
        from types import SimpleNamespace
        from experiments.media_retrieval_stress.script_to_media_26.s2m.identity import judge
        case, ask = SimpleNamespace(scene={"underlying_ip": True}), self.asks["s04"]
        row = lambda creator: {"provider": "commons", "title": "Mr Bean", "license_raw": "CC BY 3.0", "creator": creator}
        self.assertEqual(judge(case, ask, row("Tiger Aspect Productions Limited"), set())["status"], "eligible")
        self.assertEqual(judge(case, ask, row("Alguien que fotografió la estatua"), set())["status"], "review_required")

    def test_each_name_is_its_own_query(self):
        names = self.asks["s02"]["names"]
        self.assertIn("Arbab Khizer Hayat", names)
        self.assertFalse([n for n in names if "Khizer" in n and "Hulk" in n], "dos alias juntos vuelven a dar cero en Commons")


class PhraseInsideVideo(unittest.TestCase):
    """El tramo lo decide la frase, no la descripción general del caso."""

    def test_the_window_lands_where_the_phrase_happens(self):
        from experiments.media_retrieval_stress.script_to_media_26.s2m import moment as P
        with tempfile.TemporaryDirectory() as d:
            d = Path(d)
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", "testsrc2=s=320x180:d=40:r=10", "-f", "lavfi", "-i", "color=red:s=320x180:d=20:r=10", "-f", "lavfi", "-i", "sine=440:d=60",
                            "-filter_complex", "[1]drawbox=x=40:y=40:w=80:h=80:color=white:t=fill[r];[0][r]concat=n=2:v=1[v]", "-map", "[v]", "-map", "2:a", "-c:v", "libx264", "-preset", "ultrafast", str(d / "a.mp4")], check=True)

            class RedIsTheThing:
                def score(self, paths, positive, negative):
                    out = []
                    for p in paths:
                        with av.Image.open(p) as im:
                            r, g, b = im.convert("RGB").resize((1, 1)).getpixel((0, 0))
                        out.append({"positive": float(r > 150 and g < 120), "label": positive[0]})
                    return out

            class FakeWeb:
                def download(self, url, target, limit, wall=0):
                    shutil.copy(d / "a.mp4", target)
            for f in ("case/media", "case/sheets", "tmp"):
                (d / f).mkdir(parents=True)
            case = type("C", (), dict(folder=d / "case", tmp=d / "tmp", scene={"scene_id": "s99"}, web=FakeWeb(), state={"assets": []}, config={"max_bytes": {"video": 10 ** 9}}))()
            cand = {"provider": "commons", "provider_asset_id": "1", "modality": "video", "media_url": "https://example.test/a.webm", "bytes": 1, "height": 180, "title": "t", "creator": "c", "rights": {"status": "eligible"}}
            spec = {"moment": 1, "phrase": "rojo", "videos": ["commons:1", "commons:2"], "look_for": ["red"], "not": ["other"], "top": 1, "mute": True}
            made = P.run(case, spec, {"commons:1": cand, "commons:2": {**cand, "rights": {"status": "unknown"}}}, RedIsTheThing())
            self.assertEqual(made, ["s99-v01"], case.state)
            a = case.state["assets"][0]
            self.assertGreaterEqual(a["segment"]["in_s"], 39)
            self.assertFalse(a["technical"]["has_audio"])
            self.assertFalse(case.state["phrase_search"][0]["videos"][1]["ok"])      # sin licencia clara no se toca
            image = P.still(case, "s99-v01", 2)
            self.assertEqual((case.state["assets"][1]["asset_id"], case.state["assets"][1]["derived_from"]), (image, "s99-v01"))


if __name__ == "__main__":
    unittest.main()
