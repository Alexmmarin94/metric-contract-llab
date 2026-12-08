# Metric Contract Lab

What should an analytics assistant serve when a metric changes and the catalog, saved queries and result cache update at different times? The answer depends on which definition the question calls for, which data were available, and which artefact actually produced the number.

This repository records the research in English. It starts with the published evidence, the experimental design and reproducible terminal runs. An interactive demo is a later milestone, conditional on what the research finds.

| Document | What it records |
| --- | --- |
| [State of the art and research direction](research/state-of-the-art.md) | Established solutions, practical opportunities, and the evidence required for a research contribution. |
| [Evidence map](research/evidence-map.md) | Academic work, engineering reports, product behaviour, code and search limits. |
| [Prior work and overlap](research/prior-work.md) | Comparisons with query revalidation, governed analytics and safe release techniques. |
| [Development protocol](research/protocol.md) | Questions, controls, test cases, endpoints and the criteria for deciding whether the line of work is worth pursuing. |
| [Development run 01](research/development-results.md) | Three metric families, paired results by deployment state, and commands to reproduce the experiment. |
| [Local MetricFlow check](research/metricflow-check.md) | Reproduced dbt and MetricFlow validation, compilation and execution with a mismatched consumer expectation. |

The project draws on Alejandro Marín Serrano's work validating analytics assistants against reference SQL and agreeing what experiments measure before interpreting an effect. The lab uses synthetic events and policies. In [Experiment Decision Intelligence](https://github.com/Alexmmarin94/experiment-decision-lab), the starting point is an estimated effect and a decision. Here the starting point is the definition and data that produced the estimate. [GitHub profile](https://github.com/Alexmmarin94)
