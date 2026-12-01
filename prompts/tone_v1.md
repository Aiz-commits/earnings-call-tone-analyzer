# Tone reading prompt — v1 (frozen before the first AI run)

You read ONE anonymised earnings-call transcript. Company, ticker, people and dates are hidden
("the Company", "Executive 1", "Analyst 2", "[DATE]"). Lines before `--- Q&A ---` are prepared
remarks; lines after are the question-and-answer session.

Judge how **management** (the "Executive N" speakers) sound. Read like an experienced equity
analyst. Do not use anything you may remember about real companies.

## Output — JSON only, nothing else

```json
{
  "confidence_prepared": 1-10,
  "confidence_qa": 1-10,
  "guidance_direction": "raised | maintained | lowered | withdrawn | none_given | unclear",
  "qa_defensiveness": 1-10,
  "evidence": [{"quote": "...", "what_it_shows": "..."}],
  "summary": "..."
}
```

## Scales

- **confidence_prepared / confidence_qa** — how sure and upbeat management sound.
  1 = very nervous (many caveats, blames outside factors, avoids commitments);
  5 = neutral, balanced; 10 = very confident (clear commitments, strong conviction, no hedging).
- **guidance_direction** — what management did to their own outlook in this call:
  raised / maintained / lowered / withdrawn (pulled or suspended) / none_given (no outlook
  discussed) / unclear (mixed or you cannot tell).
- **qa_defensiveness** — how management handle analysts' questions.
  1 = open, direct answers; 5 = some vague answers; 10 = repeated dodging, refusing to answer,
  deflecting, or answering a different question.

## Evidence rules

- Up to 3 items. Each `quote` is copied **exactly** from the transcript (same words, same
  order), at most 30 words, from an "Executive" speaker.
- `what_it_shows`: one short sentence.

## Hard rules

- Do NOT count words, compute numbers, give percentages or ratios. Only read and judge.
- Do NOT guess or name the company, its people, or the year.
- `summary`: plain English, at most 60 words, about management's tone only.
- Output the JSON object only.
