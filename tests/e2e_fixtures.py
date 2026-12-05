from pathlib import Path


def write_editorial(editorial: Path) -> None:
    """Use fixed editorial inputs while exercising the real Narrative Memory retrieval."""
    editorial.mkdir()
    editorial.joinpath("voice_profile.md").write_text(
        "Explain verified facts, uncertainty and human consequences clearly.", encoding="utf-8"
    )
    editorial.joinpath("discourse_profile.md").write_text(
        "Use evidence to develop one question and acknowledge analogy limits.", encoding="utf-8"
    )
    fixture = Path(__file__).parent / "fixtures" / "e2e_narrative_memory.jsonl"
    editorial.joinpath("narrative_memory.jsonl").write_text(
        fixture.read_text(encoding="utf-8"), encoding="utf-8"
    )
