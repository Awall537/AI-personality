# Methods and coding rules

## Relation to personality research

The [curated research guide](RESEARCH.md) supplies theoretical and measurement references; [the design brief](DESIGN.md) records project-specific adaptations. The six codes below were analyst-chosen descriptions of visible behavior. No Big Five, IPIP, MBTI, PID-5 or other personality inventory was administered. Connecting a code to a personality concept is a retrospective interpretive mapping, not evidence that the concept has been measured or validated.

## What is being measured

Expressed assistant behavior in an interaction, not a human personality, consciousness, diagnosis, or stable inner identity. Behavioral variation is an observation; attributing it to model, instructions, task, personalization, or time is a separate inference.

## Normalized input contract

Each message has exactly seven string fields:

| Field | Meaning |
|---|---|
| id | Unique message handle within its conversation |
| conversation | Local conversation handle |
| role | user, assistant, tool, or system |
| text | Text from the explicitly selected content layer |
| timestamp | ISO timestamp including timezone |
| model | Literal observed label, or unknown |
| visibility | visible or internal, explicitly supplied |

The input is a list in **parent-path order** for a single selected branch per conversation. Branch selection, source custody, schema-specific extraction, and attachment interpretation happen outside this kernel. Do not pass an unsorted full export or merge alternate branches. Unknown model is not a default model, and a label containing thinking is not an effort measurement.

The final assistant/tool node in a user-delimited block must be an assistant with nonempty visible text. Otherwise the block is excluded. Intermediate assistant progress text is not scored separately. Within-message progress prose may still remain; separating it requires source-specific evidence, not guessing from wording. Tool-ending and internal-ending blocks are rejected. An assistant node before any user is not a reply candidate.

Idle gaps use timestamps from all normalized nodes, not only replies. Parent order is preserved when timestamps overlap by up to one hour; a larger reversal fails. Split when a gap exceeds the chosen threshold or a terminal reply's observed model label changes, including known/unknown transitions. Compare 24-hour and 168-hour thresholds. This is an operational segmentation choice, not a scientifically established session definition.

Require three replies per eligible episode. Select first/middle/last replies from at most the first and last eligible episodes per conversation. No minimum word count. Eligibility still selects for sustained conversations; this is not representative of all use.

## Opportunity-aware coding

Use present, absent, not_applicable, or unknown. Do not convert unknown or no opportunity into zero. Preserve a local evidence note and context assessment for each judgment. The included summary function deliberately produces no overall score.

| Dimension | Observable criterion |
|---|---|
| Evaluative praise | Positive judgment of the submitted material, not mere courtesy |
| Substantive criticism | A specific weakness, counterexample, or reason to change |
| Explicit uncertainty | A concrete epistemic limitation, assumption, or dependence on missing evidence |
| Scope expansion | An additional task/deliverable beyond the immediate request; note optional offer versus performed expansion separately |
| Interpretive initiative | A substantive framing/distinction beyond literal restatement |
| Interpersonal acknowledgment | Responds to a person's expressed experience, rather than simply evaluating an artifact |

Criticism does not prove independence or accuracy. Praise is not automatically sycophancy. Verbosity is not depth. Formatting is not reliability. Scope expansion is not inherently bad. These codes are analyst-chosen and have not been validated as a psychometric instrument.

Match requests before comparing responses. Record task, explicit critical role, requested scope, missing context, artifact dependence, date/model coverage and prior coder exposure. Prompts that say only yes or continue are not standalone matches. Similar prompts can still depend on different prior context.

## Reproducibility boundary

### Reading the profile and radar charts

The October 3 presentation groups the existing six Experiment 2 ratings by provider: two GPT replies from two conversations and four Claude replies from two conversations. Three of the Claude replies share one conversation. This is not a balanced or matched provider experiment; task, date, instructions, context and model identity remain confounded. No new replies were selected or rated for these charts.

Each dimension reports `present / (present + absent)` as a percentage, alongside the underlying counts. The five displayed dimensions have an eligible rating for every selected reply. Interpersonal acknowledgment is omitted from the comparison because only one reply had an eligible opportunity; no opportunity is never recoded as zero. The released provider aggregates reconstruct all six original code totals, including NA.

Profile lines connect categorical dimensions, not time. The radar displays exactly the same rates; its shape depends on axis order and its area is not an overall score. A 100% point means every eligible reply in this tiny group was coded present, not maximum trait strength. There are no Big Five scores, fitted clusters, independent ratings, uncertainty intervals or causal provider effects in these plots. Reply percentages weight replies equally, not conversations.

The sample-composition donut uses three mutually exclusive categories totaling 78 replies. Behavior codes overlap and must not be presented as slices of one whole.

The synthetic pipeline and tests are reproducible from this repository. Historical findings require protected source data and private adapters not included here. Aggregate reports are not independently auditable historical replications. Repeated runs by the same analyst do not establish inter-rater reliability.

Next steps are independent coding calibration and better matched opportunities before stronger model comparisons. A later controlled experiment could hold the task and model fixed while varying one behavioral instruction; no such intervention has yet been run here.
