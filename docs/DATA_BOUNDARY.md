# Data boundary

## Included

New generic code, invented synthetic fixtures, tests, methodological documentation, and manually reviewed aggregate summaries. Synthetic examples are authored for this repository, not paraphrases of identifiable private conversations.

The longitudinal report adds reviewed scientific SVG exports. Two scatterplots contain anonymous projected conversation marks with no source IDs, topics, timestamps per mark or reversible crosswalk. These are not source-linked records and do not constitute formal anonymization or differential privacy. The underlying feature table and selection manifests are excluded.

## Excluded

Raw exports and databases; messages and quotations; conversation titles; message, conversation, account and source identifiers; timestamped row-level observations; source/content hashes; source filenames and local paths; unpublished project material; profiles and sensitive personal information; credentials; private adapters; logs and rating evidence tied to source records.

These exclusions also apply to commits, branches, issues, pull requests, screenshots, build logs, workflow artifacts and releases. A private repository is not permission to store everything. Ignored files should remain outside the checkout, not merely hidden by a Git rule.

## Data description

The historical pilot uses one consenting owner's private longitudinal assistant conversations across two providers. Availability differs by source snapshot. Model labels exist only for part of the material; effort, mode, system instructions and historical personalization are incompletely observed. The bounded sample is a feasibility sample, not population-level research.

No raw dataset is released or offered for download. No dataset URL, private archive handle or reversible crosswalk is published. Aggregate summaries omit topics, source handles, exact conversation dates, and source-linked quotations. This reduces exposure; it is not a formal anonymity guarantee or differential-privacy mechanism. Future summaries need their own review.

## Before each repository update

1. Review the exact files and diff. This repository is public: treat every push as publication, including its commit history.
2. Run tests and the explicit allowlist/leak-pattern checker.
3. Inspect all new examples and narratives manually for private context, third-party material, unsupported claims and rights issues.
4. Confirm that no historical-data file, private receipt, local adapter, identifier map or credential is included.
5. Record the remote commit and verify the remote contents. Do not assume a local check proves an upload succeeded.

The checker detects selected patterns and unexpected files. It cannot identify every secret, personal fact, proprietary idea or re-identification risk. Passing is not privacy certification. Do not enable public hosting or change visibility as a side effect of uploading code.
