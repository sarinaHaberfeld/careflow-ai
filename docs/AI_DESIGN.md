# AI design

## Provider abstraction
`app/ai.py` exposes a common `analyze(text)` interface. `DemoProvider` is deterministic and needs no key. `OpenAIProvider` uses a server-side API key and requests JSON output. The API validates required fields before storing results.

## Retrieval and evidence
This initial version keeps the evidence surface deliberately narrow: it returns the source assessment as the evidence reference and includes a synthetic policy corpus as a documented extension point. A production RAG implementation should chunk approved facility policies, attach metadata (facility, version, effective date, section), enforce access controls before retrieval, and return exact citations. Do not treat semantic similarity as proof that a policy applies.

## Guardrails
The model can propose review candidates, but cannot diagnose, prescribe, assign tasks, or call tools. The API controls permissions and state changes. Missing information is surfaced explicitly. Human review is required before task creation. Evaluate extraction quality, citation correctness, unsupported claims, and reviewer override rates before any real-world use.
