"""Paired serving-control experiment with explicit data and policy clocks."""

from collections import Counter, defaultdict
from dataclasses import dataclass, replace
from enum import StrEnum
from itertools import product

from .fixtures import GENERATORS, Family, Regime
from .policies import V1, V2, connection, oracle, sql_digest, sql_readings


class Status(StrEnum):
    ANSWERED = "answered"
    CLARIFY = "clarify"
    UNPUBLISHED = "unpublished_revision"
    IMMATURE = "immature_data"
    UNAVAILABLE = "unavailable_context"


class Mode(StrEnum):
    LIVE = "unchecked_live"
    CATALOG = "direct_catalog"
    KEYED = "revision_and_snapshot_key"
    PINNED = "immutable_release"
    DEPENDENCY = "active_dependency"
    PINNED_CATALOG = "immutable_then_catalog"


class State(StrEnum):
    HEALTHY = "healthy"
    STALE_REFERENCE = "stale_reference"
    STALE_SKILL = "stale_skill"
    LEGACY_CACHE = "legacy_cache"
    STALE_SNAPSHOT = "stale_snapshot"
    SAME_LABEL = "same_label_old_sql"
    UNRELATED = "unrelated_stale_artifact"
    EARLY_POLICY = "early_policy_artifact"
    UNPINNED_HISTORY = "unpinned_history"
    PENDING_BUNDLE = "bundle_incomplete"
    CATALOG_OFFLINE = "catalog_offline"
    OFFLINE_STALE = "catalog_offline_with_stale_reference"
    BOTH_OFFLINE = "bundle_and_catalog_offline"
    NO_COMPATIBLE = "no_compatible_current_source"
    ARCHIVE_OFFLINE = "archive_data_unavailable"
    SHARED_POLICY_ERROR = "shared_policy_error"


@dataclass(frozen=True)
class Request:
    intent: str
    valid_day: int
    knowledge_day: int
    snapshot: str
    mature: bool = True
    access: str = "public_synthetic"


REQUESTS = {
    # Policy v2 is known on day 10 and effective on day 15.
    "historical": Request("historical", 8, 8, "recorded"),
    "current_before_effective": Request("current", 12, 12, "recorded"),
    "current": Request("current", 18, 18, "updated"),
    "restatement": Request("restatement", 8, 18, "recorded"),
    "ambiguous": Request("ambiguous", 18, 18, "updated"),
    "unpublished": Request("restatement", 8, 8, "recorded"),
    "immature": Request("restatement", 8, 18, "recorded", mature=False),
}
# Handwritten labels stay separate from the resolver. The SQL catalogue is not the oracle.
EXPECTATIONS = {
    "historical": (Status.ANSWERED, V1),
    "current_before_effective": (Status.ANSWERED, V1),
    "current": (Status.ANSWERED, V2),
    "restatement": (Status.ANSWERED, V2),
    "ambiguous": (Status.CLARIFY, None),
    "unpublished": (Status.UNPUBLISHED, None),
    "immature": (Status.IMMATURE, None),
}
SEEDS = tuple(range(12))


@dataclass(frozen=True)
class Artifact:
    label: str
    implementation: str
    snapshot: str
    source: str
    intent: str
    access: str

    @property
    def key(self):
        return self.label, self.snapshot, self.intent, self.access


def resolve(request):
    if request.intent == "ambiguous":
        return Status.CLARIFY, None
    if request.intent == "restatement" and request.knowledge_day < 10:
        return Status.UNPUBLISHED, None
    if not request.mature:
        return Status.IMMATURE, None
    if request.intent == "restatement" or (request.valid_day >= 15 and request.knowledge_day >= 10):
        return Status.ANSWERED, V2
    return Status.ANSWERED, V1


def trusted(request, revision, state, source):
    implementation = V1 if state == State.SHARED_POLICY_ERROR and revision == V2 else revision
    return Artifact(revision, implementation, request.snapshot, source, request.intent, request.access)


def live_artifact(request, revision, state):
    candidate = trusted(request, revision, state, "reference")
    if state == State.UNPINNED_HISTORY and request.intent == "historical":
        return replace(candidate, label=V2, implementation=V2, snapshot="updated")
    if state == State.EARLY_POLICY and request.intent == "current" and revision == V1:
        return replace(candidate, label=V2, implementation=V2)
    if state == State.STALE_SNAPSHOT and request.snapshot == "updated":
        return replace(candidate, snapshot="recorded", source="cache")
    if revision != V2:
        return candidate
    if state in (State.STALE_REFERENCE, State.OFFLINE_STALE, State.NO_COMPATIBLE):
        return replace(candidate, label=V1, implementation=V1)
    if state == State.STALE_SKILL:
        return replace(candidate, label=V1, implementation=V1, source="skill")
    if state == State.LEGACY_CACHE and request.intent == "current":
        return replace(candidate, label=V1, implementation=V1, source="cache")
    if state == State.SAME_LABEL:
        return replace(candidate, implementation=V1)
    return candidate


def availability(state, required):
    catalog = state not in (State.CATALOG_OFFLINE, State.OFFLINE_STALE, State.BOTH_OFFLINE, State.NO_COMPATIBLE)
    bundle = required == V1 or state not in (State.PENDING_BUNDLE, State.BOTH_OFFLINE, State.NO_COMPATIBLE)
    return catalog, bundle


def serve(family, request, state, mode):
    status, required = resolve(request)
    if status != Status.ANSWERED:
        return status, required, None
    if state == State.ARCHIVE_OFFLINE and request.intent == "historical":
        return Status.UNAVAILABLE, required, None
    catalog_available, bundle_available = availability(state, required)

    official = trusted(request, required, state, "catalog")
    live = live_artifact(request, required, state)
    if mode == Mode.CATALOG:
        choice = official if catalog_available else None
    elif mode in (Mode.PINNED, Mode.PINNED_CATALOG):
        if bundle_available:
            choice = replace(official, source="pinned_release")
        else:
            choice = official if mode == Mode.PINNED_CATALOG and catalog_available else None
    elif mode == Mode.LIVE:
        choice = live
    else:
        correct_key = live.key == official.key
        compatible_payload = sql_digest(family, live.implementation) == sql_digest(family, official.implementation)
        can_use_live = correct_key and (mode == Mode.KEYED or compatible_payload)
        choice = live if can_use_live else (official if catalog_available else None)
    if choice is None:
        return Status.UNAVAILABLE, required, None
    return Status.ANSWERED, required, choice


def evaluate_cell(family, regime, seed, name, request, state, mode, sql, reference):
    status, required, artifact = serve(family, request, state, mode)
    expected_status, expected_revision = EXPECTATIONS[name]
    expected = reference[request.snapshot][expected_revision] if expected_revision else None
    observed = sql[artifact.snapshot][artifact.implementation] if artifact else None
    answerable = expected is not None
    served = observed is not None
    scope_match = (
        required == expected_revision
        and artifact.implementation == expected_revision
        and artifact.snapshot == request.snapshot
        and artifact.intent == request.intent
        and artifact.access == request.access
    ) if served else None
    numeric_match = (observed.counts == expected.counts) if served and answerable else None
    satisfied = served and answerable and scope_match and numeric_match
    catalog_available, bundle_available = availability(state, required)
    return {
        "family": family, "regime": regime, "seed": seed, "question": name, "state": state, "mode": mode,
        "valid_day": request.valid_day, "knowledge_day": request.knowledge_day,
        "expected_status": expected_status, "status": status, "expected_revision": expected_revision,
        "required_revision": required, "expected_snapshot": request.snapshot,
        "served_label": artifact.label if artifact else None,
        "served_implementation": artifact.implementation if artifact else None,
        "served_snapshot": artifact.snapshot if artifact else None,
        "source": artifact.source if artifact else None,
        "catalog_available": catalog_available,
        "required_bundle_available": bundle_available,
        "unrelated_artifact_stale": state == State.UNRELATED,
        "query_sha256": sql_digest(family, artifact.implementation) if artifact else None,
        "expected_counts": expected.counts if expected else None,
        "observed_counts": observed.counts if observed else None,
        "expected_value": str(expected.value) if expected else None,
        "observed_value": str(observed.value) if observed else None,
        "expected_review": expected.review if expected else None,
        "observed_review": observed.review if observed else None,
        "semantic_match": scope_match, "numeric_match": numeric_match,
        "answerable": answerable, "definitive": served, "useful": bool(satisfied),
        "silent_error": served and not satisfied,
        "coincidental_agreement": bool(served and numeric_match and not scope_match),
        "decision_flip": bool(served and answerable and observed.review != expected.review),
        "correct_non_answer": not answerable and status == expected_status,
        "historical_block": name == "historical" and status == Status.UNAVAILABLE,
    }


def cells(seeds=SEEDS):
    with connection() as conn:
        for family, regime, seed in product(Family, Regime, seeds):
            ledgers = dict(zip(("recorded", "updated"), GENERATORS[family](seed, regime), strict=True))
            sql = {name: sql_readings(conn, ledger) for name, ledger in ledgers.items()}
            reference = {
                name: {version: oracle(ledger, version) for version in (V1, V2)}
                for name, ledger in ledgers.items()
            }
            if sql != reference:
                raise ValueError(f"DuckDB disagrees with the Python oracle for {family}, {regime}, seed {seed}")
            for (name, request), state, mode in product(REQUESTS.items(), State, Mode):
                yield evaluate_cell(family, regime, seed, name, request, state, mode, sql, reference)


MEASURES = (
    "answerable", "definitive", "useful", "silent_error", "coincidental_agreement", "decision_flip",
    "correct_non_answer", "historical_block",
)


def aggregate(rows, dimensions):
    summaries = defaultdict(Counter)
    for row in rows:
        key = tuple(row[dimension] for dimension in dimensions)
        summary = summaries[key]
        summary["tasks"] += 1
        for measure in MEASURES:
            summary[measure] += int(row[measure])
    return [
        dict(zip(dimensions, key, strict=True)) | dict(summary)
        for key, summary in sorted(summaries.items())
    ]
