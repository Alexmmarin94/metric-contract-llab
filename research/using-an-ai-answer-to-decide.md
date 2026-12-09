# Can we use this AI answer to make a decision?

A query can be exactly right and still lead to a bad decision. The proposed job for the assistant is to catch that step. Before it recommends an action, check who the measurement covers, what the source actually measured and which result would change the decision.

## Two public cases

### The email makes the target on paper

Kevin Hillstrom published an experiment in which customers were randomly assigned to receive a men's merchandise email, a women's merchandise email, or no email. The dataset records visits and purchases over the following two weeks. I compared the men's email group with the no-email group. [Original experiment and data description](https://blog.minethatdata.com/2008/03/minethatdata-e-mail-analytics-and-data.html)

| Purchases measured among | Men's email | No email | Difference |
| --- | ---: | ---: | ---: |
| Customers who visited the site after assignment | 267 / 3,894 = 6.86% | 122 / 2,262 = 5.39% | +1.46 percentage points |
| All customers randomly assigned | 267 / 21,307 = 1.25% | 122 / 21,306 = 0.57% | +0.68 percentage points |

Say the team requires **one extra buyer per 100 customers assigned** to justify sending. The visitor figure clears one point. The estimate for the people actually eligible for the decision is below it. The email changed who visited, so filtering on visitors after assignment undoes the original comparison for this question. The figures come from the public experiment. The one-point rule is an illustration, and these point estimates are separate from a statistical or profit-based rollout decision.

The useful AI answer would say, “Among visitors, the difference was 1.46 points. For the decision to send the email, use everyone assigned. That difference was 0.68 points, below the example target.” It can still answer the visitor question when the user explicitly wants the descriptive rate. [Reproduction script](examples/decision_evidence.py)

### A table can have no missing fields and still lack the measurement

I checked January 2024 green taxi trips in New York. In the filtered file, all **15,899** cash trips have a stored tip of zero. The **36,629** card trips average **$3.25** in recorded tips. The Taxi and Limousine Commission dictionary says the field is populated for card gratuities and excludes cash gratuities. A null-count check on the cash records would pass. Selecting the right column and averaging it still cannot tell us whether card passengers actually tip more. [TLC data](https://www.nyc.gov/site/tlc/about/tlc-trip-record-data.page) · [Green taxi dictionary](https://www.nyc.gov/assets/tlc/downloads/pdf/data_dictionary_trip_records_green.pdf)

The useful answer is “The recorded card average is $3.25. Cash tips are outside this dataset, so we cannot rank the two groups by actual tips.” About $3.25 is the level that cash trips would have to exceed to beat the **recorded** card average. To rank actual tips, also check whether card passengers left additional cash. At full precision, the observed card mean was approximately $3.2518. These are descriptive comparisons, separate from what would happen if passengers switched payment method.

## What already exists

| Previously solved piece | Consequence for this proposal |
| --- | --- |
| Query execution, metric definitions, examples and result comparison | Cortex Analyst already tests generated queries against reference SQL. Snowflake also supports scheduled tests on data values, including custom ones. A good model instruction with the TLC dictionary can explain the cash limitation. Give that instruction to the comparison system. [Cortex evaluations](https://docs.snowflake.com/en/user-guide/snowflake-cortex/cortex-analyst-evaluations) · [Snowflake data quality checks](https://docs.snowflake.com/en/user-guide/data-quality-intro) |
| Testing whether conclusions follow | QRData already tests statistical and causal reasoning over tables. CausalDS gives agents data and a causal setting, and grades whether they can estimate the effect or should decline to do so. In one task its error analysis records an agent supplying an assumption that the problem did not give it. DAComp compares agents across tasks such as explaining what happened and suggesting what to do. All three are direct precedents for evaluating conclusions beyond correct SQL. [QRData](https://aclanthology.org/2024.findings-acl.548/) · [CausalDS, v2 preprint](https://arxiv.org/abs/2607.08093v2) · [DAComp](https://arxiv.org/abs/2512.04324) |
| Saying when evidence is insufficient | This is already a scored outcome in EHRSQL, TrustSQL and CausalDS. AskWise goes further by using query results to decide whether an unresolved choice matters enough to ask the user. An assistant that just declines more often is a weak contribution. [EHRSQL](https://aclanthology.org/2024.clinicalnlp-1.62/) · [TrustSQL](https://arxiv.org/abs/2403.15879) · [AskWise, preprint](https://arxiv.org/abs/2611.27474) |
| Seeing what would change an estimate or a decision | Sensitivity analysis and bounds on what the data can tell us have established methods. Alejandro's Experiment Decision Intelligence already checks data, estimates effects and uses business thresholds and uncertainty when deciding what to do with a known experiment. Treat it as a reference and reuse it for explicit A/B-test tasks. [Cinelli and Hazlett](https://carloscinelli.com/files/Cinelli%20and%20Hazlett%20(2020)%20-%20Making%20Sense%20of%20Sensitivity.pdf) · [Manski](https://doi.org/10.1007/b97478) · [Experiment Decision Intelligence](https://github.com/Alexmmarin94/experiment-decision-lab) |

## What I would test

The candidate is a check on **what an open-ended warehouse answer is about to claim**. The user can ask “Should we send the email?” without selecting an A/B analysis workflow first. The assistant has to work out that the answer needs the random assignment, recompute the comparison on that group, and report how it relates to the user's target. If a necessary measurement is absent, give the supported part of the answer and, where possible, the missing value that would change the conclusion. A wording check can tie the final claim to the number and population that were actually verified.

Start with common expensive claims about campaigns and product changes, plus a few descriptive comparisons where coverage differs by group. For each dataset, pair a question it can answer with one that sounds similar and requires missing evidence. “What tip is recorded on the card trips?” and “Which payment group really tips more?” are a pair. This catches systems that appear reliable because they decline both. Add a case where data are later supplied and the assistant should change its answer, even though its instructions stay the same.

Give a well-configured warehouse assistant the same data, documentation and business target. Add the explicit check as the only change. Compare decisions mistakenly recommended, useful answers kept, and analyst time needed to review or correct them. If a short instruction or an approved query solves a case, count that for the existing tool. If the check can repeatedly catch a consequential mistake and still deliver the part of the answer the team can use, that is the value. The possible research contribution is a documented comparison on real workplace questions and source limitations. The statistical methods and the idea of declining an unsupported answer already have prior work.

## What was run

I reproduced the two numerical cases in DuckDB. The TLC query filters January pickup timestamps to cash and card trips with positive fares. The Hillstrom query uses the public scikit-uplift mirror of the original data. No model or live company system was evaluated in this run.

Use the project's existing DuckDB dependency and these source files:

- NYC TLC [January 2024 Green Taxi Parquet](https://d37ci6vzurychx.cloudfront.net/trip-data/green_tripdata_2024-01.parquet). SHA-256 `1512a953bed564ac68dcb622827424dfb4f68ad93c2a4572e50ef6ab0b09c1ad`.
- Hillstrom [CSV mirror](https://github.com/maks-sh/scikit-uplift-data/releases/download/hillstrom-v1/hillstorm_no_indices.csv.gz). MD5 `a68a81291f53a14f4e29002629803ba3`, matching the [scikit-uplift loader](https://github.com/maks-sh/scikit-uplift/blob/master/sklift/datasets/datasets.py).

```bash
python research/examples/decision_evidence.py --taxi /path/to/green.parquet --email /path/to/hillstrom.csv.gz
```

The review used Crossref and OpenAlex for statistical and causal reasoning, missing evidence, unsupported conclusions and analysis-agent evaluation. I read the relevant parts of the closest papers and checked product documentation against the examples. The earlier Snowflake work focused on selecting the right metric and group. [Earlier Snowflake review](asking-ai-about-snowflake.md)
