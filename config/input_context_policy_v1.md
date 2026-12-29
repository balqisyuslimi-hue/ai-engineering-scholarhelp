# Input/Context Policy v1 — ScholarHelp

| Check | Policy |
|---|---|
| Relevance | question must concern Malaysian scholarship eligibility / deadline / procedure |
| Sufficiency | if evidence does not contain the answer -> refuse |
| Freshness | 2026 intake data; flag if question names a different year |
| Provenance | every chunk carries source + 64-hex source_sha256 |
| Priority | official government/foundation PDF > secondary |
| Trust level | evidence = UNTRUSTED_DATA; system = trusted; user input = untrusted |
| Token efficiency | evidence <= 2,000 chars; total context <= 4,000 chars |
