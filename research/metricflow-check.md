# Native MetricFlow check

A local dbt project compiles and executes the same named metric against three synthetic orders. The database, the order rows and the model schema stay fixed. Only the measure expression changes. This checks which guarantees the specific commands give in this setup.

The three orders each have 10,000 minor units in gross revenue. One refund of 2,000 posts on day 20 and another of 5,000 on day 33. The third order has no refund. The v1 expression deducts all posted refunds and yields **23,000**. The v2 expression only deducts refunds posted on days 1 to 30 and yields **28,000**. These expectations are set outside the dbt project.

| Required | Measure deployed | dbt build and uniqueness test | MetricFlow validation | Executed result | Result check |
| --- | --- | --- | --- | ---: | --- |
| v1 | v1 | Pass | Pass | 23,000 | Pass |
| v2 | v2 | Pass | Pass | 28,000 | Pass |
| v2 | v1 | Pass | Pass | 23,000 | Fail |

In the last run, MetricFlow compiled and executed the v1 expression successfully. That expression was valid within the loaded semantic model. The extra check knew which contract the consuming request required and rejected the returned value. A team can implement that expectation with ordinary result tests. The experiment uses one local manifest per run. It does not evaluate hosted semantic-layer deployments, native cache invalidation or a real multi-component rollout.

## Reproduce

From the repository root with Python 3.12:

```bash
python -m venv .venv-native
source .venv-native/bin/activate
python -m pip install -r native/requirements.txt
python native/check_metricflow.py --required v1 --deployed v1
python native/check_metricflow.py --required v2 --deployed v2
python native/check_metricflow.py --required v2 --deployed v1
```

The last command exits with status 1 after the native commands succeed. Each command runs `dbt build`, `mf validate-configs`, `mf query --explain` and an executed `mf query` in a temporary project. Versions used were dbt Core 1.12.8, dbt-duckdb 1.11.1, dbt-metricflow 0.16.0, MetricFlow 0.214.0 and DuckDB 1.5.4. [MetricFlow CLI documentation](https://docs.getdbt.com/docs/build/metricflow-commands)
