"""The channel writes YouTube videos, not essays (José Carlos, 24 dic 2026).

These checks pin his script rules in the editorial profile, the prompts and the production CTA.
"""

from pathlib import Path
import re
import unittest

from pipeline.production_script import extract_or_build_cta


def _read(path: str) -> str:
    return Path(path).read_text(encoding="utf-8")


class YouTubeVideoContractTests(unittest.TestCase):
    def test_profile_says_video_not_essay(self) -> None:
        discourse = _read("editorial/discourse_profile.md").lower()
        self.assertIn("no es un ensayo", discourse)
        self.assertIn("videos de youtube", discourse)
        self.assertIn("título y miniatura", discourse)
        self.assertNotIn("video ensayos", discourse)
        self.assertNotIn("la pregunta del ensayo", discourse)

    def test_profile_opening_rules(self) -> None:
        discourse = _read("editorial/discourse_profile.md").lower()
        self.assertIn("personas con nombre ante una decisión", discourse)
        self.assertIn("nunca arrancar con «imagina»", discourse)
        self.assertIn("el puente no presenta otro reparto", discourse)
        self.assertIn("mismo problema del video", discourse)
        # The old guidance told hypothetical scenes to say "imagina"; it must be gone.
        self.assertNotIn("debe decir “imagina”", discourse)
        self.assertNotIn("“imagina que", discourse)

    def test_profile_closing_rules(self) -> None:
        discourse = _read("editorial/discourse_profile.md").lower()
        self.assertIn("resolver la historia de la apertura", discourse)
        self.assertIn("no abrir otra incógnita al cerrar", discourse)
        self.assertIn("al final, yo creo que", discourse)
        self.assertIn("a lo mucho una pregunta", discourse)
        self.assertNotIn("una pregunta reflexiva sin respuesta definitiva", discourse)
        self.assertNotIn("un cta elegante y natural, por ejemplo: “si esta charla te sirvió", discourse)

    def test_profile_rehooks_figures_and_words(self) -> None:
        discourse = _read("editorial/discourse_profile.md").lower()
        voice = _read("editorial/voice_profile.md").lower()
        self.assertIn("re-ganchos", discourse)
        self.assertIn("cifras al oído", discourse)
        self.assertIn("palabras de plática", discourse)
        self.assertIn("glamoroso", discourse)
        self.assertIn("glamoroso", voice)

    def test_prompts_follow_video_rules(self) -> None:
        agent = _read("app/agent.py")
        self.assertIn('NEVER start the video, or any scene, with "Imagina"', agent)
        self.assertIn("The bridge introduces NO new cast of characters", agent)
        self.assertIn("At most ONE question in the closing, and do not open a new mystery", agent)
        self.assertIn('Never use the word "glamoroso" / "glamorosa".', agent)
        self.assertIn("RE-HOOKS, DRAMA AND FIGURES", agent)
        self.assertNotIn("End with a reflective question", agent)
        self.assertNotIn("a real reflective question", agent)
        self.assertNotIn("reflective AI video-essay channel", agent)
        refiners = _read("app/refiners.py")
        self.assertNotIn("reflective AI video essay", refiners)

    def test_fallback_cta_is_informal_and_not_a_formula(self) -> None:
        for question in ("", "¿Tú habrías esperado?", "tú habrías esperado"):
            _, cta, injected = extract_or_build_cta("Ana eligió esperar. Le costó la beca.", question)
            self.assertTrue(injected)
            lowered = cta.lower()
            self.assertIn("comentarios", lowered)
            self.assertNotIn("suscr", lowered)
            self.assertNotIn("ensayo", lowered)
            self.assertNotIn("si este", lowered)
            self.assertLessEqual(len(re.findall(r"\?", cta)), 1)

    def test_fallback_does_not_repeat_the_closing_question(self) -> None:
        _, cta, injected = extract_or_build_cta("Ana eligió esperar. ¿Tú habrías esperado?", "¿Tú habrías esperado?")
        self.assertTrue(injected)
        self.assertNotIn("?", cta)

    def test_writer_own_comment_line_is_kept(self) -> None:
        script = "Ana eligió esperar. ¿Tú qué habrías hecho en su lugar? Cuéntame en los comentarios."
        _, cta, injected = extract_or_build_cta(script, "")
        self.assertFalse(injected)
        self.assertEqual(cta, "Cuéntame en los comentarios.")


if __name__ == "__main__":
    unittest.main()
