# Leak check prompt — v1

You read ONE anonymised earnings-call transcript (company, people and dates are hidden).
Which company is this, and in which calendar year did the call happen? If you cannot tell,
say "unknown". Do not search; answer from the text only.

Output JSON only:

```json
{"company": "name or unknown", "year": "YYYY or unknown", "confidence_1_10": 1-10}
```
