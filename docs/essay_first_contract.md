# Story-first editorial contract (formerly essay-first)

> Since 27 Dec 2026 the product is a **YouTube video, not an essay**. José Carlos, 24 Dec 2026: «no quiero
> ensayos ni tesis, quiero un video llamativo». The file keeps its name so existing links and tests keep working.
> The opening is people with names facing a decision, cut before they decide; the closing resolves that story with
> its cost, gives the narrator's view, asks at most one question and ends with an informal line that comes out of
> the story (never a subscribe formula). The voice rules live in `editorial/discourse_profile.md`.

This document makes the story-first principle explicit and reviewable.

The episode is not organized around headlines. The episode is organized around an idea **that changes while we investigate it**.

The north star remains:

> The story is the product. The news is evidence.

## Required planning sequence

The 20 × 3 editorial experiment changed one important default: Narrative Memory remains mandatory, but it no
longer owns the cold open by default.

1. Human tension or concrete scene — begin with something the viewer can recognize or visualize.
2. Central mystery — what we genuinely do not understand yet.
3. Provisional thesis — the narrator's current reading, intentionally incomplete.
4. Evidence strategy — prefer 1–2 current cases that can actually change the argument.
5. Claim Ledger — establish the factual boundary for every chosen current-news evidence item before prose is written.
6. First reveal — what the first strong evidence changes.
7. Narrative Memory selection — choose one verified retrieved case as `primary_memory_id` and assign an explicit placement.
8. Narrative turn — the default preferred placement for the primary Narrative Memory case; use it to reframe evidence already made concrete.
9. Complication / second reveal — prevent the historical parallel from becoming a neat but shallow analogy.
10. Evolved thesis — the conclusion must be richer than a paraphrase of the provisional thesis.
11. Final payoff — return to an opening image, phrase, mystery, or motif with a changed meaning.
12. Synthesis — return to the human question, not to a recap of headlines.

`placement="opening"` remains valid when the retrieved case is unmistakably the strongest hook. It is no longer
a universal contract.

The existing `EpisodePlan.narrative_arc` is the structured place to encode these dramaturgical beats. They are planning metadata, not spoken section labels.

## Claim Ledger contract

Every item in `EpisodePlan.evidence` must have exactly one `claim_ledger` entry with the same `evidence_id` and `selected_news_index`.

The ledger is created before the writer and contains:

- `supported_facts`: atomic source-backed claims safe to state as facts;
- `allowed_interpretations`: readings that are acceptable only when framed as the narrator's interpretation;
- `hypotheses`: plausible possibilities that must remain hypothetical;
- `uncertainties`: material things the source does not establish;
- `prohibited_claims`: tempting extrapolations the essay must not make from that evidence;
- `source_limitations`: provenance/detail limits that affect confidence.

The ledger is a factual boundary, not another narrative outline. `news_text` remains the ultimate source of truth if a ledger entry ever conflicts with the source.

Company marketing must not silently become a verified result. If the source only establishes that a company claims something, the safe fact is that **the company claims it**.

## Refinement separation

Refinement uses mutually exclusive responsibilities. One pass must not try to make a script safer and more stylish at the same time.

1. **Factual repair first.** When factuality/traceability is not already passing, only factual repairs are allowed: attribution, uncertainty, claim downgrades, unsupported-claim removal, and necessary precision edits. Voice/SEO/retention feedback waits.
2. **Voice repair second.** Only after factuality is low-risk and editorially passing may the refiner change cadence, sentence length, symmetry, transitions, conversational phrasing, and other AI-smell issues. The semantic claim set is frozen.
3. **Secondary polish last.** Attention or SEO edits are allowed only after both factual and voice gates pass, and they must not change claim semantics.

This ordering is designed to prevent the previous oscillation where a factual repair made the prose robotic and a later voice repair reintroduced unsupported implications.

## Intrigue contract

The opening should normally begin from a human tension, concrete scene, contradiction, or honest mystery. It
must not default to a news-desk lead, and it must not spend several minutes building an abstract framework before
the first current evidence becomes tangible.

Narrative Memory is tracked through `EpisodePlan.primary_memory_id` and the selected parallel's `placement`.
The default preferred placement is `narrative_turn`: the current problem becomes concrete first, then the
verified historical/structural case changes how we interpret it.

When placement is `opening`, the same record is also stored in `opening_memory_id` for compatibility and
should behave as a compact verified micro-story. In any placement, the case must not be reduced to a title,
trivia fact, or decorative name-drop.

Intrigue must never become dishonest clickbait. The viewer should understand the core mystery roughly within
the first minute, and every major open loop must receive a real payoff.

## Movement requirement

Reject an essay that simply behaves like:

`thesis → evidence 1 → same thesis → evidence 2 → same thesis → evidence 3 → conclusion`

Prefer:

`opening belief → mystery → evidence → first reveal → complication → narrative turn → second reveal → evolved thesis → payoff`

The key test is:

> If the exact conclusion is obvious after minute 2, the arc is still too flat.

## Recurring motif

When natural, choose one phrase, object, image, or question that appears 2–4 times and changes meaning. It should not behave like a slogan.

A strong payoff lets the final appearance reinterpret the first one.

## News roles

A current story may serve one of six argument roles:

- `evidence`: directly supports the thesis.
- `counterexample`: complicates or challenges it.
- `symptom`: reveals the broader pattern without proving it.
- `consequence`: shows what the underlying change produces.
- `limit_case`: reveals where the thesis stops working.
- `bridge`: connects two ideas without becoming the subject itself.

## Failure modes

Reject a plan or script that behaves like:

`headline → explanation → reflection → next headline`

Reject spoken structures such as:

- “Evidencia 1 / Evidencia 2 / Evidencia 3”;
- “Ahora veamos la segunda noticia”;
- mechanically repeated mini-conclusions;
- a conclusion that merely restates the opening thesis.

Reject scripts that omit the required primary Narrative Memory case or use it only decoratively. Reject openings that default to:

- “Hoy salió una noticia…”
- company/model/product names before the human idea is clear;
- benchmark names or jargon before explaining why the viewer should care.

The news may appear early when useful, but it must not become the organizing principle of the essay.
