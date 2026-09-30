# AI personality

A small research and engineering workbench for studying how an AI collaborator's expressed behavior changes across requests, conversations, instructions, and model labels.

The practical aim is to engineer a collaborator with a recognizable character: initiative, warmth, humor, interpretive range, restraint, and the ability to disagree usefully. The current work starts with a narrower question: **what variation can we actually observe, and what evidence would explain it?**

This repository contains a portable analysis kernel, synthetic examples, tests, and methods. It does **not** contain the private conversation dataset, source-linked observations, transcripts, personal profiles, or raw exports. It is not a trained personality model or a validated personality test.

## Try it

Python 3.10 or newer; standard library only. No installation, API key, model calls, or network access required.

```sh
python3 behavior_lab.py --input examples/synthetic.json
python3 -m unittest discover -s tests -v
python3 release_check.py
```

The example is invented. Its numbers demonstrate the code; they are not historical findings.

## What it does

- Selects terminal visible assistant text within user-delimited blocks on an already-selected conversation path.
- Separates episodes at long idle gaps or observed model-label changes.
- Reports descriptive lengths and observation coverage.
- Summarizes explicit human/analyst behavior codes while keeping absence, no opportunity, and missing evidence separate.
- Checks an explicit file allowlist and selected leak patterns before a repository update.

It does not ingest proprietary export formats, choose branches, infer hidden model settings, automatically score personality, or prove that a model caused a behavioral difference. The local source adapters remain outside this repository because they contain private paths and provenance.

## Current experiments

1. **Historical variation feasibility:** a bounded private sample established usable reply extraction and model-label coverage. A conversation could contain more than one model label, so conversation identity was not a reliable model identity.
2. **Task-matched behavioral calibration:** six replies in three approximate request pairs showed that praise and substantive criticism can coexist. Context differences and a single non-blind coder prevent model-effect or reliability claims.

Read [the experiment record](docs/EXPERIMENTS.md), [methods and coding rules](docs/METHODS.md), and [the data boundary](docs/DATA_BOUNDARY.md). Results are exploratory; no model leaderboard is offered.

## Repository boundary

Only generic code, invented fixtures, and manually reviewed source-free summaries belong here. Even a private repository is an external destination. A hash, pseudonym, or stripped transcript is not automatically safe to share. Run the release check and inspect the exact diff; the checker is not a complete privacy detector.

## Development status and attribution

Started September 2026. Project direction and research questions: the repository owner. Code, documentation, and initial exploratory coding: AI-assisted. No independent rating reliability study has been completed. Changes to the code are tested with synthetic fixtures; the private study itself is not independently reproducible from this repository.

No open-source license has been selected. Do not interpret repository access as a grant to redistribute the owner's private materials. Public visibility, licensing, and any data release require separate decisions.
