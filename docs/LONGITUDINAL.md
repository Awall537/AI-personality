# AI response variation across 2023 to 2026

Updated October 3, 2026. **430 replies from 180 conversations**, selected in two disjoint random draws across GPT and Claude history. The primary analysis uses **394 replies from 166 conversations**; the rest are explicitly limited supplements.

## The short answer

There is measurable variation, and replies from the same conversation share some local style. GPT and Claude also overlap substantially. This study does **not** establish distinct personality types, an identical universal baseline, or personality changes caused by a particular model.

The clearest provider difference here is formatting: the GPT sample uses more lists. Some language changes over time, but a wording audit also caught an important measurement failure: a narrow phrase counter missed newer ways of offering help. Counting words is not the same as measuring personality.

**Coverage stops in August 2026, not the present day.** This is one user's surviving conversation archive, not a population sample. Model, task, context, instructions and date remain entangled.

## Does behavior change over time

![Offer-related language by conversation-start quarter, with pointwise bootstrap intervals.](longitudinal-timeline.svg)

This broader phrase counter was added after the text audit. It includes phrases such as “if you want” and “I can also,” which may express offers or clarification. It is not a measure of helpfulness, warmth or actual extra work. Each conversation receives equal weight. Error bars are pointwise 95% bootstrap intervals; an all-zero small cell does not establish population absence. The hollow late-GPT point is a provisional supplement, excluded from primary tests. The missing 2024 Q1 cell is not interpolated.

![GPT broad and narrow offer-related phrase counters diverge, especially in 2026 Q1.](longitudinal-wording-check.svg)

**The measurement matters:** in 2026 Q1, the original narrow counter detects 0%, while the broader post-audit counter detects 53%, conversation-weighted. “Offers disappeared” would therefore be an unsupported interpretation. Both dictionaries can count clarification or generated text rather than genuine conversational offers.

No corrected linear time trend was detected. Exploratory quarter-to-quarter tests detected variation in narrow offer wording and Claude list formatting. Linear and post-hoc quarter-factor tests shared a 16-test correction family per provider. These findings are leads, not confirmed causal trajectories.

## Do the distributions overlap

![Histogram of conversation-average reply lengths in the shared provider window.](longitudinal-length.svg)

The common observation window contains **46 GPT and 43 Claude conversations**. Each value averages up to three sampled replies. There is substantial overlap alongside variation. Overlap does not demonstrate statistical equivalence, and length is not a personality trait by itself.

## Does each conversation have a local style

![Within-conversation residual similarity for eight surface features compared with shuffled-reply references.](longitudinal-similarity.svg)

This comparison uses 129 conversations with at least two sampled replies, totaling 357 replies. The similarity statistic ranges roughly from **0.13 to 0.34** after provider-quarter centering. All eight features exceed their shuffled-reply reference after correction within the eight-feature family.

These are ICC-like similarity statistics, **not percentages of personality variance explained** and not a fitted conditional ICC. Shared task, user instructions, topic and conversation context can produce the same result. Conversation identity is only a rough proxy for a “spawn”; it is not proof of a persistent independent character.

## Are there distinct clusters

![Two-dimensional projection of 166 primary conversations, colored by provider.](longitudinal-map.svg)

Each mark represents one conversation, without a title, identifier or source link. GPT and Claude occupy overlapping regions. These two principal components display only **36.7%** of the eight-feature variance; closeness on this chart is an approximation, not a complete comparison.

![The same projection colored by three exploratory algorithmic groups.](longitudinal-clusters.svg)

K-means narrowly preferred three groups over two through five, with silhouette **0.219**. The shuffled-marginal reference gives p = .05; a correlated single-Gaussian reference gives p = .01. Resampling stability has median adjusted Rand index **.69**, lower decile **.43**. Different initialization seeds selected two or three groups.

**These are candidate divisions, not established personality types.** Skewed and discrete features can create algorithmic partitions. Neither this analysis nor the overlapping provider plots establishes one universal baseline, multiple natural types, or equivalence. No personality labels are assigned to the groups.

## Do exported model labels have different profiles

![Standardized surface-feature profiles for four exported GPT model-label groups.](longitudinal-model-profiles.svg)

Lines compare categories, not time. Values are standardized surface-feature means, not Big Five scores or an overall quality score. Only single-label conversations with at least five cases are shown.

| Literal export label | Conversations | Mean words | Narrow offer phrase rate |
| --- | ---: | ---: | ---: |
| gpt-4o | 39 | 475 | 45% |
| gpt-5-2-thinking | 7 | 316 | 0% |
| gpt-5-5-thinking | 7 | 290 | 0% |
| text-davinci-002-render-sha | 24 | 239 | 0% |

Fourteen primary GPT conversations have mixed labels; other labels are too sparse. Calendar era and model label strongly overlap. The old text-davinci label is retained literally, not interpreted as a verified backend identity. Claude model, mode and effort are unknown. The narrow offer rates retain the wording-detection limitation above. **This is not a model ranking or evidence that a model caused the differences.**

## Are replies getting steadily longer

![Average reply length over conversation-start quarters, with pointwise bootstrap intervals.](longitudinal-length-time.svg)

Not as a simple steady progression in these samples. The chart shows means of conversation means and pointwise 95% bootstrap intervals. These are successive new-conversation cohorts, not a panel following the same conversations over years. Late GPT is supplemental; branch-ambiguous Claude replies appear in descriptive time plots but not primary tests.

## Which provider contrasts survived checks

Tests permuted provider labels within quarter in the common window of 89 conversations. A low-artifact sensitivity subset retained 79 conversations after excluding replies with substantial fenced code or quotes, or prompts with artifact/style keywords. This is only a partial task/context check.

| Feature | GPT mean | Claude mean | Primary Holm p | Sensitivity Holm p |
| --- | ---: | ---: | ---: | ---: |
| Log reply length | 5.73 | 5.65 | 1.0000 | 1.0000 |
| List lines per 100 prose words | 4.00 | 2.18 | .0080 | .0040 |
| Question marks per 100 prose words | .40 | .41 | 1.0000 | 1.0000 |
| First-person words per 100 prose words | .92 | 1.32 | .1650 | 1.0000 |
| Second-person words per 100 prose words | 2.33 | 2.57 | 1.0000 | 1.0000 |
| Hedging words per 100 prose words | .24 | .24 | 1.0000 | 1.0000 |
| Affirmative opening reply fraction | .22 | .03 | .0105 | .0560 |
| Narrow offer phrase reply fraction | .29 | .25 | 1.0000 | 1.0000 |

Length is log(1 + words). Means are descriptive; tests use quarter-centered contrasts. The list-formatting contrast survives this sensitivity check; the affirmative-opening contrast weakens. All tests are exploratory, corrected within stated families, and noncausal. Failure to detect a difference is not proof of sameness.

## Sampling and measurement

Two disjoint deterministic hash-random draws selected six and then four conversations per available provider-quarter cell, using a seed fixed before reading replies. Selection did not use title, topic, personality keywords or model. Across 19 cells, 182 conversations were drawn and 180 yielded eligible replies; small cells supplied fewer cases, and extraction failures were not replaced.

Each conversation contributed up to three random terminal assistant-text replies of at least 20 words, restricted to its first-assistant-message quarter. Long-running chats therefore do not contribute their later-quarter replies. The retained sample contains 296 GPT and 134 Claude replies. Of the 430 total, 21 late-GPT normalized-text proxies and 15 branch-ambiguous Claude replies are sensitivity-only, leaving 394 primary replies.

The eight measured features are reply length, list formatting, question marks, first-person pronouns, second-person pronouns, a narrow hedging dictionary, affirmative openers, and narrow offer phrases. The broader offer counter is explicitly post hoc. Fenced code and Markdown quotes are excluded from language-rate features, but not total length. Artifacts and progress-like text can remain. An 18-case random, metadata-hidden reading audit was performed by the same analyst, not an independent rater.

GPT extraction followed the exported selected branch and per-message model labels; archive integrity and selected normalized text were checked privately. Claude extraction used typed text blocks rather than thinking/tool blocks. Incomplete late-GPT source recovery and five ambiguous Claude conversation paths remain explicit limitations. Exact selections, source handles, exclusions, code, tests and audit records are maintained privately; no transcript bodies or source-linked data are included here.

## How this connects to personality research

The [curated reading guide](RESEARCH.md) and [design lineage](DESIGN.md) supply the conceptual framework: interactional activation, relational stance, structure and follow-through, response reactivity, and openness/generativity. These surface features cover only fragments of those domains. Humor, metaphor preservation, implicit understanding, useful disagreement and repair remain largely unmeasured. Do not relabel word counts as personality scales.

The [LLM psychometric framework](https://www.nature.com/articles/s42256-025-01115-6) informs the need for reliability and construct validity under specified testing conditions; its validation does not transfer to this archive screen. [Silhouette analysis](https://scikit-learn.org/stable/auto_examples/cluster/plot_kmeans_silhouette_analysis) informs a separation diagnostic, not proof of natural personality types.

The next useful study is opportunity-aware semantic coding on new random historical samples, with independent calibration, better task matching and improved recent coverage. A controlled personality-engineering intervention remains a separate future experiment.

## Reproducibility and privacy

These are reviewed scientific figure exports and a source-free report of a private study. The public-facing analysis kernel and synthetic tests elsewhere in this repository do not reproduce this longitudinal analysis. Its sampling, statistics and report scripts, private source adapters, selection manifests and audit remain local. The disjoint draws provide a sensitivity check, not independent replication. An additional Codex review examined the implementation; no successful independent Claude review or independent semantic rating study is claimed.

The scatterplots include anonymous projected marks, but no timestamps per mark, source IDs, topics, transcript text, exact record dates or reversible crosswalk. They are not formal anonymization or differential privacy. This report and its charts are released under the repository's MIT License; the underlying conversations are not released. See the [data boundary](DATA_BOUNDARY.md).
