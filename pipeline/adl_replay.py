"""Real Dec 29 selection and plan, Jake-authored candidate. Offline, no approval."""
import argparse
import json
from pathlib import Path

from pipeline.adl import Discovery, REVISION
from pipeline.core import PipelineConfig, estimate_spoken_duration_seconds
from pipeline.production_script import build_production_payload
from pipeline.news import parse_news_file
from pipeline.recording_pack import build_recording_pack, render_teleprompter, validate_payload


def inputs():
    directory = Path("evals/adl")
    data = json.loads((directory / "inputs.json").read_text("utf-8"))
    draft = json.loads((directory / "candidate.json").read_text("utf-8"))
    mem = [json.loads(line) for line in Path("editorial/narrative_memory.jsonl").read_text("utf-8").splitlines()
           if line.strip()]
    selected = data["selected"]
    for item in selected:
        name = item["source_locator"].split("#")[0]
        actual = next((n for n in parse_news_file(Path("news") / name) if n.news_id == item["news_id"]), None)
        if not actual or actual.url != item["url"] or actual.source_locator != item["source_locator"]:
            raise ValueError("source mismatch: " + name)
        item.update(title=actual.title, source=actual.source, summary=actual.summary, date=actual.date)
    return data["episode"], selected, [x for x in mem if x["id"] in data["memory_ids"]], draft


def replay(root, output):
    engine = Discovery(root)
    episode, selected, memories, candidate = inputs()
    cards = engine.prepare(episode, selected, memories)
    result, md, review, audit = engine.check(candidate)
    _, _, spoken, alignment, _ = result
    seconds = estimate_spoken_duration_seconds(spoken, PipelineConfig.from_env())
    payload = build_production_payload(
        target_date="2026-12-29", script=spoken, episode_plan=episode,
        selected_news={"items": selected}, media_plan={"segments": []},
        words_per_second=2.5, script_alignment=alignment,
    )
    if payload["cta_injected"] or not 420 <= seconds <= 1200:
        raise ValueError("CTA or duration failed")
    pack = build_recording_pack(episode_date="2026-12-29", script=spoken, script_sections=alignment,
                                edit_manifest={}, production_script=payload, words_per_second=2.5)
    validate_payload(pack, "recording_pack.schema.json")
    if " ".join(" ".join(t["spoken_text"] for t in pack["takes"]).split()) != " ".join(spoken.split()):
        raise ValueError("recording takes do not reconstruct narration")
    report = dict(adl=REVISION, mode="offline-jake-draft", cards=len(cards), takes=len(pack["takes"]),
                  seconds=seconds, review=review, audit=audit, publishable=False,
                  judges="not_run", cta_injected=payload["cta_injected"])
    output.mkdir(parents=True, exist_ok=False)
    (output / "teleprompter.html").write_text(render_teleprompter(pack), encoding="utf-8")
    (output / "guion.md").write_text(md, encoding="utf-8")
    (output / "locucion.txt").write_text(spoken + "\n", encoding="utf-8")
    for key, obj in [("report", report), ("script_sections", alignment), ("preview", payload)]:
        (output / (key + ".json")).write_text(json.dumps(obj, ensure_ascii=False, indent=2), encoding="utf-8")
    return report


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("checkout", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    report = replay(args.checkout, args.output)
    print(report["cards"], report["seconds"], report["review"]["veredicto"], "NOT APPROVED")
