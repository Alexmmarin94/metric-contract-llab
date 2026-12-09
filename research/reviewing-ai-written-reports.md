# Review the numbers in a report before it goes out

The use case is a weekly business update written with AI and sent as prose. The person reviewing it wants to see exactly which sentences need checking and what the source says. Think of a team preparing a Markdown brief from spreadsheets, warehouse exports and last week's notes.

## Two official numbers, one wrong headline

The US Bureau of Labor Statistics first reported **147,000** additional nonfarm payroll jobs for June 2025. On 1 August it reported **73,000** for July. It also revised June to **14,000** in that same release. A draft can cite both agencies' releases and still mix editions of a single series. [3 July release](https://www.bls.gov/news.release/archives/empsit_07032025.htm) · [1 August release](https://www.bls.gov/news.release/archives/empsit_08012025.htm)

| Draft sentence | What a reviewer can check |
| --- | --- |
| “July added 73,000 jobs, which was 74,000 fewer than in June.” | Both inputs came from official releases. Using the August edition for both months gives 73,000 minus 14,000, so July's estimate was **59,000 jobs higher**. |
| “73,000 people found work in July.” | The same number has been given a different meaning. This series estimates the net change in payroll jobs, and a person with two jobs can be counted twice. It cannot establish how many distinct people found work. |
| “The BLS initially estimated June's gain at 147,000 jobs.” | Keep it. The sentence explicitly refers to the first estimate. |
| “July's estimate was 59,000 jobs higher than the revised June estimate.” | Keep it. The two values and the comparison match the same release. |

The releases and revisions are real. I wrote these draft sentences to test the idea. The corrected sentence compares monthly estimates. It leaves statistical significance, drivers and the broader trend for separate analysis. [BLS guide to what the payroll series counts](https://www.bls.gov/bls/empsitquickguide.htm)

## What would make this useful at work

A reviewer opens a draft and sees each checked sentence beside the exact numbers, the table or query and the date they came from. A check can surface “June uses last month's estimate”, show the corrected calculation and leave the wording change to the editor. If a number can be verified but the wording changes its meaning, send that sentence to review.

The part I would build first is **reviewing a recurring brief after edits or new data**. The first review attaches a source, unit and calculation to a claim. On the next run, reuse the approved work when the evidence and wording still support that claim. If a revision changes the calculation or someone rewrites “jobs” as “people”, bring the affected sentence back to the reviewer. Keep the published date explicit so an accurate historical quote stays valid. Track which claims were checked and which need a human.

In the repo, this can start with one Markdown brief, its source exports and a command that prints the exceptions with the supporting arithmetic. A Streamlit app is a later rendering of the same review. Put the draft on one side and the evidence on the other. Let the reader switch between editions and see which sentences need attention. This also gives an article a concrete opening and a way for readers to check the example.

## What already exists

- **Live numbers in written reports.** Power BI Smart Narrative updates values and summaries inside a report. Quarto can render numbers and text directly from code. For a report whose prose is already generated from approved data, these are strong options. The candidate here is a team that keeps editing prose after copying results out of those systems. [Power BI](https://learn.microsoft.com/en-us/power-bi/visuals/power-bi-visualization-smart-narrative) · [Quarto](https://quarto.org/docs/computations/inline-code.html)
- **Finding and checking claims in text.** Full Fact uses AI to find claims and route them to human fact-checkers. Factiverse markets checking against trusted customer sources. Scrutinizer already translates statistical claims into proposed SQL and studies reviewer effort. Research on verifying claims over financial and scientific tables also gives useful baselines. Extracting a claim, finding its source and redoing the arithmetic have strong precedent. [Full Fact](https://fullfact.org/ai/) · [Factiverse](https://www.factiverse.ai/) · [Scrutinizer](https://doi.org/10.14778/3415478.3415520) · [Fin-Fact](https://arxiv.org/abs/2309.08793) · [Scientific table verification](https://arxiv.org/abs/2506.06972)
- **Historical editions and evidence tied to exact claims.** ALFRED already tracks data by release date. A point-in-time financial benchmark tests restatement leakage. Work on auditing tool agents already binds selected emitted claims to the evidence available when the agent produced them. Use these ideas to compare editions and preserve traceable evidence, with the work centred on the reviewer's draft. [ALFRED](https://alfred.stlouisfed.org/series?seid=PAYEMS) · [Point-in-time SEC benchmark](https://ssrn.com/abstract=7415198) · [Fixed-key typed audit programs](https://arxiv.org/abs/2610.00327)

The question worth testing is whether rerunning source-bound checks **reduces review work on a new edition of a brief**, while preserving valid historical quotes and catching errors that change the meaning. Compare with a reviewer using the same sources and with an assistant given the same source files. For text fully under the team's control, also compare against Quarto or a dynamic template. Track material errors missed, valid sentences unnecessarily sent back and reviewer time. A team that already has an equally good review process has little reason to switch.

## What the proof actually does

The local script takes four draft sentences with their checkable parts explicitly annotated in JSON. It uses payroll series levels for the 3 July and 1 August release dates. It flags the mixed-edition sentence and the unsupported unit. It checks the corrected comparison and keeps the explicitly historical quote. Automated extraction from arbitrary prose, review across document edits, and time savings remain to be tested.

```bash
python research/examples/payroll_brief.py research/examples/payroll_brief.json
```

The example intentionally returns exit code 1 because it contains two claims to review. The underlying levels are from ALFRED for the [3 July edition](https://alfred.stlouisfed.org/graph/alfredgraph.csv?id=PAYEMS&cosd=2025-05-01&coed=2025-07-01&vintage_date=2025-07-03) and the [1 August edition](https://alfred.stlouisfed.org/graph/alfredgraph.csv?id=PAYEMS&cosd=2025-05-01&coed=2025-07-01&vintage_date=2025-08-01). Monthly changes from those levels match the narrative BLS figures above. The review used Crossref, OpenAlex, primary product documentation and papers on claim verification, data-to-text accuracy and temporal evidence.
