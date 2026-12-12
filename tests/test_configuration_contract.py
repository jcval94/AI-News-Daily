from __future__ import annotations

import re
import unittest
from pathlib import Path

from pipeline.core import PIPELINE_ENV_DEFAULTS, PipelineConfig


class ConfigurationContractTests(unittest.TestCase):
    def test_production_workflow_separates_editorial_outcomes_from_failures(self) -> None:
        workflow = Path(".github/workflows/build-video-kit.yml").read_text(encoding="utf-8")
        editorial = workflow.split("- name: Report controlled editorial outcome", 1)[1].split(
            "- name: Propagate production failure", 1
        )[0]
        failure = workflow.split("- name: Propagate production failure", 1)[1]

        for status in (
            "no_source_news",
            "no_relevant_news",
            "no_novel_essay_angle",
            "script_not_approved",
        ):
            self.assertIn(
                f"steps.episode_outcome.outputs.status == '{status}'",
                editorial,
                status,
            )
            self.assertNotIn(
                f"steps.episode_outcome.outputs.status == '{status}'",
                failure,
                status,
            )

        for status in ("missing_openai_secret", "failure"):
            self.assertIn(
                f"steps.episode_outcome.outputs.status == '{status}'",
                failure,
                status,
            )
        self.assertIn("controlled editorial outcome, not a system failure", editorial)
        self.assertIn("exit 1", failure)

    def test_editorial_regression_uses_semantic_latest_source_date(self) -> None:
        workflow = Path(".github/workflows/editorial-regression.yml").read_text(encoding="utf-8")
        self.assertIn("latest_source_date", workflow)
        self.assertIn("pipeline.source_naming", workflow)
        self.assertNotIn("-name '????-??-??.txt'", workflow)

    def test_news_ingestion_watchdog_detects_early_and_recovers_on_news_push(self) -> None:
        workflow = Path(".github/workflows/news-ingestion-watchdog.yml").read_text(encoding="utf-8")
        self.assertIn('cron: "30 16 * * *"', workflow)
        self.assertIn('cron: "0 20 * * *"', workflow)
        self.assertIn('- "news/**"', workflow)
        self.assertIn("pipeline.news_ingestion_health", workflow)
        self.assertIn("NEWS_INGESTION_MISSING", workflow)

    def test_production_preflight_is_wired_before_scheduled_runs(self) -> None:
        preflight = Path(".github/workflows/production-preflight.yml").read_text(encoding="utf-8")
        review = Path(".github/workflows/editorial-review-hub.yml").read_text(encoding="utf-8")
        build = Path(".github/workflows/build-video-kit.yml").read_text(encoding="utf-8")
        self.assertIn('cron: "0 23 * * 1,4"', preflight)
        self.assertIn("pipeline.production_preflight", preflight)
        self.assertIn("OPENAI_API_KEY", preflight)
        self.assertIn("- Production Preflight", review)
        self.assertIn("- News Ingestion Watchdog", review)
        self.assertIn("WORKFLOW_RUN_NAME", review)
        self.assertIn("EVENT_NAME", review)
        self.assertIn("Repository push: canonical production history is authoritative", review)
        self.assertIn("carries operational evidence, not an episode", review)
        self.assertIn("inspecting only triggering run", review)
        self.assertIn("Probe source quality and model availability", build)
        self.assertIn("steps.model_preflight.outcome == 'success'", build)

    def test_scheduled_rerun_preserves_original_target_date(self) -> None:
        workflow = Path(".github/workflows/build-video-kit.yml").read_text(encoding="utf-8")
        self.assertIn("actions: read", workflow)
        self.assertIn("github.run_attempt", workflow)
        self.assertIn("actions/runs/$GITHUB_RUN_ID", workflow)
        self.assertIn("ORIGINAL_CREATED_AT", workflow)
        from pipeline.scheduled_video_date import SCHEDULES

        self.assertEqual(set(re.findall(r'cron: "([^"]+)"', workflow)), set(SCHEDULES))
        self.assertIn("github.event.schedule", workflow)
        self.assertIn("pipeline.scheduled_video_date", workflow)
        self.assertIn("steps.script_date.outputs.resolution == 'ready'", workflow)
        self.assertIn("video-kit-date-diagnostic-", workflow)
        self.assertIn("schedule_date_unresolved", workflow)
        self.assertIn("git ls-tree HEAD", workflow)

    def test_python_floor_matches_ci_runtime(self) -> None:
        pyproject = Path("pyproject.toml").read_text(encoding="utf-8")
        self.assertIn('requires-python = ">=3.12"', pyproject)
        for path in Path(".github/workflows").glob("*.yml"):
            workflow = path.read_text(encoding="utf-8")
            if "actions/setup-python@" in workflow and "python-version:" in workflow:
                self.assertNotIn('python-version: "3.11"', workflow, path.name)

    def test_source_evidence_mode_is_explicit_and_validated(self) -> None:
        self.assertEqual(PipelineConfig().source_evidence_mode, "off")
        self.assertEqual(PipelineConfig(source_evidence_mode="retrieve").validated().source_evidence_mode, "retrieve")
        with self.assertRaisesRegex(ValueError, "SOURCE_EVIDENCE_MODE"):
            PipelineConfig(source_evidence_mode="unknown").validated()

    def test_live_regression_uses_same_source_mode_and_records_retrieval(self) -> None:
        workflow = Path(".github/workflows/editorial-regression.yml").read_text(encoding="utf-8")
        self.assertEqual(workflow.count("SOURCE_EVIDENCE_MODE: ${{ vars.SOURCE_EVIDENCE_MODE || 'retrieve' }}"), 2)
        self.assertIn('"pipeline/source_evidence.py"', workflow)
        self.assertIn("source_evidence.json", workflow)

    def test_every_pipeline_env_is_exposed_to_build_and_report(self) -> None:
        workflow = Path(".github/workflows/build-video-kit.yml").read_text(encoding="utf-8")
        for name in PIPELINE_ENV_DEFAULTS:
            if name == "MAX_MEDIA_DOWNLOADS":
                # The script/judge runtime intentionally receives zero media so it does not
                # pay for the legacy sparse planner. The real configurable budget belongs to
                # the dedicated dense-media stage and is then exposed again to the run report.
                self.assertIn("--max-media-downloads 0", workflow)
                self.assertIn("MAX_MEDIA: ${{ vars.MAX_MEDIA_DOWNLOADS || '54' }}", workflow)
                self.assertIn("MAX_MEDIA_DOWNLOADS: ${{ vars.MAX_MEDIA_DOWNLOADS || '54' }}", workflow)
                continue
            self.assertGreaterEqual(workflow.count(f"{name}:"), 2, name)


if __name__ == "__main__":
    unittest.main()
