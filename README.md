# AI personality

A small research and engineering workbench for studying how an AI collaborator's expressed behavior changes across requests, conversations, instructions, and model labels.

The practical aim is to engineer a collaborator with a recognizable character: initiative, warmth, humor, interpretive range, restraint, and the ability to disagree usefully. The current work starts with a narrower question: **what variation can we actually observe, and what evidence would explain it?**

This repository contains a curated research guide, personality design material, an offline results notebook, a portable analysis kernel, synthetic examples, tests, and methods. It does **not** contain the private conversation dataset, source-linked observations, transcripts, personal profiles, or raw exports. It is not a trained personality model or a validated personality test.

**[Open the live notebook](https://awall537.github.io/AI-personality/)** for the designed, readable version of the earlier pilots and research guide.

## Start with the research and results

**Latest: [430 reply longitudinal study with eight charts](docs/LONGITUDINAL.md).** Random samples from 180 GPT and Claude conversations across 2023–2026, with 394 replies in the primary analysis. Open the report directly on GitHub—no download needed. Archive coverage ends in August 2026, not today.

![Latest study: standardized surface-feature profiles by literal GPT export label, not personality scores or model rankings.](docs/longitudinal-model-profiles.svg)

The study finds conversation-local style, substantial overlap, and a provider formatting contrast. It does not establish stable personality types or causal model effects. A wording audit also caught a phrase counter missing newer offer language. [See the timeline, histogram, similarity comparison, cluster plots and methods](docs/LONGITUDINAL.md).

### Earlier pilot charts

The charts below retain the earlier six-reply coding exercise and 78-reply feasibility sample. They are separate studies, not a summary of the new 430-reply sample. Each chart answers a different question; none is a model ranking or a validated personality profile.

### Compare the behavior profiles

![Two selected reply profiles: GPT has two replies, Claude four; exact counts accompany observed percentages.](docs/behavior-profile.svg)

**Read it this way:** both samples show praise and new framing throughout. Specific criticism appears in 1/2 GPT replies and 4/4 Claude replies; explicit uncertainty in 0/2 and 1/4; extra-work offers in 1/2 and 0/4. These are observed rates, not trait intensity, model rankings or causal provider effects. Lines connect categories, not time.

The groups are **two GPT replies from two chats and four Claude replies from two chats**. Three Claude replies share one chat. The six replies had one non-blind coder; grouping them by provider does not create a matched provider experiment. Acknowledgment is excluded because only one reply had an eligible opportunity.

### The same data on a radar

![The same five provider-sample rates on a radar chart, with percentage rings and distinct solid-circle and dashed-diamond series.](docs/behavior-radar.svg)

**Read it this way:** outward means more frequent in the selected replies, not better or more intelligent. This is another view of the same data. Axis order changes the shape; polygon area is not an overall personality score. No Big Five scores or personality clusters were measured.

### What the sample contains

![Donut: 42 GPT primary replies, 15 Claude primary replies and 21 Claude branch-ambiguous replies total 78.](docs/sample-donut.svg)

**Read it this way:** the slices are mutually exclusive and sum to 78. Only six of the 57 primary replies received close behavior coding. Behavior codes overlap, so they are not appropriate pie slices.

[Original six-code count chart](docs/behavior-counts.svg) · [Primary and ambiguous sample bars](docs/sample-composition.svg) · [Model-label coverage](docs/model-labels.svg)

Six of eleven source-recovered GPT conversations contain multiple exported model labels. A conversation is not necessarily one model, exported labels do not verify backend identity, and mode/effort effects remain untested.

### Research and methods

- [Curated personality research](docs/RESEARCH.md): nine selected sources, what we borrow, how we propose to use it, and the limits. Big Five/IPIP, Whole Trait Theory, Cybernetic Big Five Theory, CAST, Jungian flexibility, and AI measurement/steering research.
- [Personality design and material lineage](docs/DESIGN.md): what comes from the owner's curated material, the five-domain pattern map, and the uncovered character-engineering questions.
- [Experiment results](docs/EXPERIMENTS.md): the two earlier pilots and the new longitudinal screen.
- [Methods](docs/METHODS.md): the observable behavior codes actually used—not retroactive Big Five scores.

The full notebook is live at [awall537.github.io/AI-personality](https://awall537.github.io/AI-personality/). It includes the same pilot charts plus research filters and explanations. GitHub shows HTML files as source code, so use the live link rather than opening **index.html** here. To read it offline, choose **Code → Download ZIP**, extract it, and open **index.html** in a browser; its links to the documentation need a connection.

The notebook connects research → methods → findings → candidate personality designs. It contains reviewed source-free aggregates, not transcripts, row-level observations or an invented model leaderboard.

## Try it

Python 3.10 or newer; standard library only. No installation, API key, model calls, or network access required.

```sh
python3 behavior_lab.py --input examples/synthetic.json
python3 build_notebook.py --check
python3 -m unittest discover -s tests -v
python3 release_check.py
```

The example is invented. Its numbers demonstrate the code; they are not historical findings.

Optional developer checks with Node.js: `node tests/test_notebook.js` exercises filter and internal-link logic; `node tests/test_page_charts.js` checks profile/radar toggling, marks, approximate bounds, and saved-state handling at three widths. These use isolated mock elements, not a browser. The profile, radar, and donut images were rendered and visually inspected at 720- and 360-pixel widths. This does not verify the full notebook or the hosted Page runtime; local-file browser preview was blocked in the authoring environment.

The earlier-pilot reading guide, viewer, charts and Page chart fragment are generated from `research/catalog.json`, `research/results.json`, `notebook.template.html`, and `charts.template.html`, using `build_notebook.py` and `build_charts.py`. After a reviewed edit, run `python3 build_notebook.py`, then the checks above. Do not edit those generated files directly. Their chart values share one aggregate source; the builder does not access the private dataset. The separate `docs/longitudinal-*.svg` files are reviewed exports from the private longitudinal pipeline and are not rebuilt by this repository's notebook builder; see [the longitudinal report](docs/LONGITUDINAL.md#reproducibility-and-privacy).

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
3. **Longitudinal random sampling:** 430 replies from 180 conversations support measurable surface variation and conversation-local similarity, with overlapping provider distributions and uncertain candidate clusters. Model, date and task remain confounded.

Read [the experiment record](docs/EXPERIMENTS.md), [methods and coding rules](docs/METHODS.md), and [the data boundary](docs/DATA_BOUNDARY.md). Results are exploratory; no model leaderboard is offered.

## Repository boundary

Only generic code, invented fixtures, and manually reviewed source-free summaries belong here. Even a private repository is an external destination. A hash, pseudonym, or stripped transcript is not automatically safe to share. Run the release check and inspect the exact diff; the checker is not a complete privacy detector.

## Development status and attribution

Started September 2026. Project direction and research questions: the repository owner. Code, documentation, and initial exploratory coding: AI-assisted. No independent rating reliability study has been completed. Changes to the code are tested with synthetic fixtures; the private study itself is not independently reproducible from this repository.

Released under the [MIT License](LICENSE), which covers the code, documentation, charts and aggregate results in this repository. It does not cover the private conversations behind the study, which are not here, or the linked third-party papers. Any data release would be a separate decision.
