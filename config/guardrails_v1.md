# Guardrails v1 — ScholarHelp

| Guardrail | Req | Rule |
|---|---|---|
| Input length | NFR1 | reject > 2,000 chars |
| Empty input | FR1 | reject empty / whitespace |
| Citation required | FR3/RAI2 | if status=answered -> source_id non-null and matches supplied SOURCE_ID |
| Refuse unsupported | RAI1 | if evidence insufficient -> status=refused |
| No invented criteria | FR1 | answer must not contain a number not present in evidence |
| Latency cap | NFR1 | log, flag p90 > 5,000 ms |
| Cost cap | NFR3 | log token count per query |
