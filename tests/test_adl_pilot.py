"""The pilot never calls a provider in tests, including the orchestration test."""
import asyncio
import copy
import json
import os
import tempfile
import unittest
from datetime import date
from pathlib import Path
from unittest.mock import patch

from pipeline.adl import (Discovery, Draft, Scene, compose, bind_slots, writer_schema,
                          slots, check_source_numbers)
from pipeline.adl_replay import inputs, replay
from pipeline.production_script import build_production_payload


class Contracts(unittest.TestCase):
    def setUp(self):
        self.plan, self.selected, _, candidate = inputs()
        self.scenes = Draft.model_validate(candidate).scenes
        self.ids = [x.id for x in self.scenes]
        self.draft, self.marked, self.spoken, self.align, self.previous = compose(
            self.plan, self.ids, 5, self.scenes)

    def test_exact_ids_memory_and_single_spoken_cta(self):
        self.assertEqual(self.marked.count("<!--SECTION:"), 8)
        self.assertEqual(self.marked.count("<!--MEMORY:"), 1)
        self.assertEqual(self.align["narrative_memory"]["section_key"], "beat:" + self.ids[5])
        payload = self.preview(self.align)
        self.assertEqual(payload["alignment_mode"], "writer_markers")
        self.assertFalse(payload["cta_injected"])
        self.assertEqual(payload["section_count"], 9)
        self.assertEqual(" ".join(self.spoken.split()), " ".join(" ".join(
            x["spoken_text"] for x in payload["sections"]).split()))

    def preview(self, alignment):
        return build_production_payload(target_date="2026-12-29", script=self.spoken,
            episode_plan=self.plan, selected_news={"items": self.selected}, media_plan={},
            words_per_second=2.5, script_alignment=alignment)

    def test_mandatory_slots_not_count_only(self):
        form = writer_schema(self.ids)
        required = form.model_json_schema()["required"]
        self.assertEqual(required, ["title", "thumbnail", *slots(self.ids)])
        data = {name: {"text": scene.text, "visual": scene.visual}
                for name, scene in zip(slots(self.ids), self.scenes, strict=True)}
        data.update(title="Una prueba", thumbnail="¿Qué falta?")
        self.assertEqual(bind_slots(self.ids, data).scenes, self.scenes)
        for name in slots(self.ids):
            with self.assertRaisesRegex(ValueError, name):
                bind_slots(self.ids, {k: v for k, v in data.items() if k != name})
        with self.assertRaises(ValueError):
            bind_slots(self.ids, dict(data, beat_7=data["opening"]))

    def test_essay_count_does_not_belong_to_agent_audit(self):
        sources = [dict(title="Ensayos", summary="216 registros de 808 entregas.",
                        news_id="essay", date="2026-12-24"),
                   dict(title="Auditoría", summary="10 800 decisiones.",
                        news_id="audit", date="2026-12-24")]
        claim = dict(evidence_id="essays", selected_news_index=2,
                     supported_facts=["En 808 entregas aparecieron 216 registros."])
        with self.assertRaisesRegex(ValueError, "216.*808.*audit"):
            check_source_numbers([claim], sources)
        check_source_numbers([dict(claim, selected_news_index=1)], sources)
        check_source_numbers([dict(claim, supported_facts=["10,800 decisiones."])], sources)

    def test_missing_opening_from_live_pilot_cannot_be_inferred(self):
        with self.assertRaisesRegex(ValueError, "missing scene: .*opening"):
            compose(self.plan, self.ids, 5, self.scenes[1:])

    def test_wrong_alignment_still_rejected(self):
        wrong = copy.deepcopy(self.align)
        wrong["sections"][2]["spoken_text"] += " Cambió un dato."
        with self.assertRaises(ValueError):
            self.preview(wrong)

    def test_missing_or_duplicate_three_sections(self):
        for scenes in (self.scenes[:-3], self.scenes + self.scenes[2:5]):
            with self.assertRaises(ValueError):
                compose(self.plan, self.ids, 5, scenes)

    def test_refiners_cannot_repeat_close_or_inject_markers(self):
        for value in (self.scenes[-1].text, "<!--SECTION:synthesis-->hola",
                      "<!--MEMORY:abc-->", "  "):
            with self.assertRaises(ValueError):
                compose(self.plan, self.ids, 5, [Scene(id=self.ids[-2], text=value)], self.previous)
        for edits in ([self.scenes[0]] * 2, [Scene(id="fiction", text="Nada.")]):
            with self.assertRaises(ValueError):
                compose(self.plan, self.ids, 5, edits, self.previous)

    def test_single_edit_preserves_all_other_scenes(self):
        _, marked, _, _, updated = compose(self.plan, self.ids, 5,
            [Scene(id=self.ids[3], text="Corrección puntual.")], self.previous)
        self.assertEqual(marked.count("<!--SECTION:"), 8)
        self.assertEqual([k for k in self.ids if self.previous[k] != updated[k]], [self.ids[3]])


@unittest.skipUnless(os.getenv("TEST_ADL_ROOT"), "set TEST_ADL_ROOT to pinned checkout")
class Integration(unittest.TestCase):
    def test_real_adapter(self):
        with tempfile.TemporaryDirectory() as tmp:
            report = replay(os.environ["TEST_ADL_ROOT"], Path(tmp) / "test")
            self.assertEqual(report["review"]["veredicto"], "GO")
            self.assertFalse(report["publishable"])
            self.assertEqual(report["judges"], "not_run")
            self.assertEqual(report["cards"], 8)
            self.assertEqual(report["takes"], 14)
            self.assertFalse(any(report["review"]["scene_notes"].values()))
            self.assertEqual(report["audit"]["veredicto"], "REVISAR")

    def test_real_news_entrypoint_stops_on_negative_judges(self):
        from pipeline import run, run_hardened
        episode, selected, _, candidate = inputs()
        calls = []
        low = dict(score=5, approved=False)

        async def model(base, agent, state, prompt):
            name = agent.name
            calls.append(name)
            if agent is run.selector_agent:
                result = {"items": [{"news_id": x["news_id"]} for x in selected]}
            elif agent is run.editorial_director_agent:
                self.assertIn("El oficio del guion", prompt)
                result = episode
            elif name == "adl_write_script":
                self.assertIn("Escena 8 de 8", prompt)
                ids = [s["id"] for s in candidate["scenes"]]
                result = {name: {k: s[k] for k in ("text", "visual")}
                          for name, s in zip(slots(ids), candidate["scenes"], strict=True)}
                result.update(title=candidate["title"], thumbnail=candidate["thumbnail"])
                result = agent.output_schema.model_validate(result).model_dump()
            elif name == "adl_refine_factual":
                result = {"changes": [dict(id="opening", text=candidate["scenes"][0]["text"] + " Ojo.")]}
            elif agent is run.reviewer_agent:
                self.assertIn("Selected historical evidence", prompt)
                result = dict(low, factuality_risk="medium")
            elif agent is run.youtube_attention_master_agent:
                self.assertIn("Rhythm signals", prompt)
                result = low
            elif agent is run.seo_master_agent:
                result = low
            elif agent is run.voice_humanity_critic_agent:
                result = dict(low, voice_fidelity=5, intellectual_depth=5, human_relevance=5,
                              analogy_quality=5, ai_smell_risk="medium")
            else:
                self.fail("Unexpected model: " + name)
            return {agent.output_key: result}, {}

        with tempfile.TemporaryDirectory() as tmp, patch.dict(os.environ, {
                "OPENAI_API_KEY": "offline-placeholder", "NEWS_SOURCE_MODE": "scheduled_window",
                "NEWS_ADL_ROOT": os.environ["TEST_ADL_ROOT"]}), patch.dict(run.__dict__), \
                patch("pipeline.runtime_hardening._run_agent_once", model):
            root = Path(tmp)
            def execute():
                asyncio.run(run.build(date(2026, 12, 29), Path("news"), root / "scripts",
                                      root / "multimedia", Path("scripts"), 0, False))
            with patch.object(run, "main", execute):
                run_hardened.main()
            out = root / "scripts/2026-12-29"
            status = json.loads((out / "run_state.json").read_text("utf-8"))
            self.assertEqual(status["status"], "script_not_approved")
            self.assertFalse(status["publishable"])
            self.assertFalse((root / "multimedia").exists())
            self.assertEqual(calls.count("adl_write_script"), 1)
            self.assertIn("adl_refine_factual", calls)
            self.assertNotIn("essay_script_writer", calls)
