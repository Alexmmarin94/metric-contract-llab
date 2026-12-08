# Development run 01

The two strongest routes recovered the same number of correct answers in this run. They disagreed about which answers they could recover. The difference comes from which inputs were allowed to fail independently in these authored states.

## What ran

Three synthetic metric families, three fixture regimes and twelve fixed seeds produced 108 paired ledgers. Each ledger has an original snapshot and a later snapshot with a late-arriving correction. Two revisions on each snapshot produced 432 SQL results. All 432 matched a separate event calculation in Python. Hand-computed fixtures also check the activation boundaries at 48 hours and seven days, refund days 30 and 31, and the support response at exactly four hours.

- **Paid activation.** The rate uses pre-treatment eligible assignments. The later definition removes a qualifying full refund from the numerator. The example review rule is a variant minus control difference of at least one percentage point.
- **Net revenue.** The order cohort stays fixed. The later definition counts refunds posted by day 30. Money stays in integer minor units. The example review rule is net revenue below 95,000 minor units.
- **Support SLA.** The later definition excludes auto-generated health checks from the eligible ticket population. Its illustrative review rule is fewer than 90% answered by four hours.

For each family, a fixture that makes the revisions agree is paired with an admissible witness that separates them. Seven request types cross sixteen deployment states. This yields 12,096 cells before repeating across controls, or 72,576 evaluations including the exploratory sixth control. The independent evidence comes from three authored mechanisms. Public claims about real deployments would need more than these enumerated conditions.

## Main comparison

The table covers 11,340 tasks per control. Of these, 6,480 are answerable under the contract and source-data rules. The labels allow serving resources to fail even when a question remains answerable. The shared policy error is reported below.

| Mode | Useful / answerable | Silent errors / all | Silent errors / definitive | Decision flips |
| --- | ---: | ---: | ---: | ---: |
| Unchecked live | 4,860 / 6,480 | 1,512 / 11,340 | 1,512 / 6,372 | 102 |
| Direct catalog | 4,644 / 6,480 | 0 / 11,340 | 0 / 4,644 | 0 |
| Revision and snapshot key | 5,724 / 6,480 | 216 / 11,340 | 216 / 5,940 | 14 |
| Immutable release | 5,724 / 6,480 | 0 / 11,340 | 0 / 5,724 | 0 |
| Active dependency | 5,940 / 6,480 | 0 / 11,340 | 0 / 5,940 | 0 |
| Immutable release, then catalog fallback (exploratory) | 5,940 / 6,480 | 0 / 11,340 | 0 / 5,940 | 0 |

All six controls served every answerable healthy cell. They also agreed in the negative control where the stale artefact belongs to another KPI. The basic key corrects revision and snapshot reuse, but accepts wrong SQL bearing the right label. In 72 of its 216 errors the numerical counts still agreed with the independent reference.

The exploratory control was added after the initial five-way run. A complete immutable release retained 216 answers when the catalog was offline and the live query was stale. The active dependency control retained 216 other answers when both the catalog and the bundle were unavailable but an approved live query survived. In the latter state the dependency check still had a trusted digest to compare against. Coverage alone hides the two different assumptions. A real-stack comparison needs to establish which resource failures can occur independently and which fallbacks are already available.

## Common error in the approved implementation

In a separate state the trusted metadata and the live query both approve the old computation under v2. Each control serves 216 wrong v2 answers among 432 definitive answers and flips 14 decisions. A hash authenticates content up to the trust placed in its expected value. It cannot catch this error. The independent event calculation and witness catch it in these fixtures. An approved rewrite with different SQL bytes could be equivalent, so content identity is also narrower than semantic equivalence.

The first offline experiment supports testing these cases in a real stack. It gives no aggregate coverage advantage for active-dependency verification over the immutable route with a normal fallback. The economical next question is whether signed provenance remains reachable when both primary paths fail and how often the surviving paths are independently usable.

## Reproduce

From the repository root with Python 3.12:

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m unittest discover -s tests -v
python -m metric_lab --summary /tmp/metric-lab-summary.json --jsonl /tmp/metric-lab-cells.jsonl
```

The JSON Lines output records the case, family, source, requested and served revisions and snapshots, counts and review outcome. The summary groups counts by mode, deployment state, family and fixture regime. The run exercises simulated serving paths around real SQL executions. It uses no LLM, networks, production warehouse or inference about the prevalence of partial deployment.
