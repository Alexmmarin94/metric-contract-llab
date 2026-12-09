# Metric Contract Lab

When an AI assistant answers a question from Snowflake, how do we check that it used the right metric, period and customers? This project studies where business context changes the answer and how to keep that context in follow-up questions. The earlier experiments on changes in metric definitions remain in the research record.

This repository records the research in English. It starts with the published evidence, the experimental design and reproducible terminal runs. An interactive demo is a later milestone, conditional on what the research finds.

| Document | What it records |
| --- | --- |
| [Review numbers in AI-written reports](research/reviewing-ai-written-reports.md) | Proposed use case, reproduced payroll revision, and comparison with existing review tools. |
| [Can we use this AI answer to make a decision?](research/using-an-ai-answer-to-decide.md) | Two worked public cases, a check against prior work and a proposal to test what conclusions a warehouse answer supports. |
| [Asking AI about Snowflake](research/asking-ai-about-snowflake.md) | Current research direction, worked examples on public retail transactions, and a comparison with existing tools. |
| [State of the art and research direction](research/state-of-the-art.md) | Established solutions, practical opportunities, and the evidence required for a research contribution. |
| [Evidence map](research/evidence-map.md) | Academic work, engineering reports, product behaviour, code and search limits. |
| [Prior work and overlap](research/prior-work.md) | Comparisons with query revalidation, governed analytics and safe release techniques. |
| [Development protocol](research/protocol.md) | Questions, controls, test cases, endpoints and the criteria for deciding whether the line of work is worth pursuing. |
| [Development run 01](research/development-results.md) | Three metric families, paired results by deployment state, and commands to reproduce the experiment. |
| [Local MetricFlow check](research/metricflow-check.md) | Reproduced dbt and MetricFlow validation, compilation and execution with a mismatched consumer expectation. |

The project draws on Alejandro Marín Serrano's work validating analytics assistants against reference SQL and agreeing what experiments measure before interpreting an effect. The lab uses synthetic events and policies. In [Experiment Decision Intelligence](https://github.com/Alexmmarin94/experiment-decision-lab), the starting point is an estimated effect and a decision. Here the starting point is the definition and data that produced the estimate. [GitHub profile](https://github.com/Alexmmarin94)
