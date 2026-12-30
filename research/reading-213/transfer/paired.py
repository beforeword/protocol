"""Kirill Shebetov · beforeword.xyz · paired A/B comparisons.

Every supplied reading item contributes once per model, even when a completion
is missing. A group is one model's four choices for a single cluster. Bootstrap
draws keep the full vector for all models, modes and four choices together.
"""

from collections import Counter, defaultdict
from random import Random

_REPLICATES = 10_000
_SEED = 213
_FIELDS = ("correct", "missing", "gains", "losses", "delta",
           "all_correct", "group_gains", "group_losses")


def _name(value):
    return isinstance(value, str) and bool(value.strip())


def _labels(values, field):
    if (not isinstance(values, list) or not values
            or not all(_name(v) for v in values)
            or len(set(values)) != len(values)):
        raise ValueError(f"{field} must be a nonempty list of distinct names")


def _cohort(rows, models, modes, expected_ids):
    _labels(models, "models")
    _labels(modes, "modes")
    if len(modes) < 2:
        raise ValueError("Expected a baseline and at least one comparison mode")
    if not isinstance(rows, list) or not rows:
        raise ValueError("Expected a nonempty reading cohort")
    clusters = defaultdict(list)
    seen = set()
    for row in rows:
        if not isinstance(row, dict) or not all(
                _name(row.get(k)) for k in ("id", "lang", "family")):
            raise ValueError("Missing or invalid ID, language or family")
        key = row["id"]
        if key in seen:
            raise ValueError(f"Duplicate item {key}")
        seen.add(key)
        cluster = row.get("cluster")
        if not (_name(cluster) or type(cluster) is int):
            raise ValueError(f"Invalid cluster for {key}")
        if row.get("expected") not in ("A", "B"):
            raise ValueError(f"Invalid reference for {key}")
        answers = row.get("answers")
        if not isinstance(answers, list) or len(answers) != len(models):
            raise ValueError(f"Bad model count for {key}")
        for vector in answers:
            if not isinstance(vector, list) or len(vector) != len(modes):
                raise ValueError(f"Bad mode count for {key}")
            if any(v not in ("A", "B", None) for v in vector):
                raise ValueError(f"Invalid choice for {key}")
        clusters[cluster].append(row)
    if expected_ids is not None:
        if isinstance(expected_ids, (str, bytes)):
            raise ValueError("Expected an iterable of manifest IDs")
        ids = list(expected_ids)
        if len(ids) != len(seen) or not all(map(_name, ids)) or set(ids) != seen:
            raise ValueError("Cohort does not match the complete ID manifest")
    for key, group in clusters.items():
        if (len(group) != 4 or Counter(r["expected"] for r in group) != {"A": 2, "B": 2}
                or len({(r["lang"], r["family"]) for r in group}) != 1):
            raise ValueError(f"Invalid four-item cluster {key}")
    return clusters


def _empty(width):
    return dict(n=0, groups=0, **{k: [0] * width for k in _FIELDS})


def _record(target, matched, missing):
    """Add the four-order outcomes of a single model in this cluster."""
    target["n"] += 4
    target["groups"] += 1
    base = matched[0]
    for j, value in enumerate(matched):
        target["correct"][j] += value.bit_count()
        target["missing"][j] += missing[j]
        target["gains"][j] += (value & ~base).bit_count()
        target["losses"][j] += (base & ~value).bit_count()
        target["delta"][j] += value.bit_count() - base.bit_count()
        target["all_correct"][j] += value == 15
        target["group_gains"][j] += value == 15 and base != 15
        target["group_losses"][j] += value != 15 and base == 15


def _bootstrap(vectors, n):
    # One contribution per cluster is the paired difference summed over
    # all four variants and all models. Cluster sizes and denominators are fixed.
    rng = Random(_SEED)
    samples = [[] for _ in vectors[0]]
    size = len(vectors)
    for _ in range(_REPLICATES):
        draw = rng.choices(vectors, k=size)
        for values, column in zip(samples, zip(*draw), strict=True):
            values.append(sum(column))
    endpoints = []
    for values in samples:
        values.sort()
        endpoints.append([values[_REPLICATES // 40 - 1],
                          values[39 * _REPLICATES // 40 - 1]])
    return {
        "replicates": _REPLICATES, "seed": _SEED, "clusters": size,
        "unit": "Whole cluster across models and modes",
        "method": ("Paired percentile bootstrap with replacement. Equal cluster "
                   "weights, nearest ranks at 2.5% and 97.5%, no stratification."),
        "ci95_delta": endpoints,
        "ci95_pp": [[round(100 * v / n, 6) for v in pair] for pair in endpoints],
        "limits": ("These descriptive intervals condition on the supplied models, "
                   "forms and runs. Related templates or translations may correlate "
                   "across clusters. The intervals omit model sampling, prompt "
                   "selection and unseen forms. No multiple-comparison adjustment.")
    }


def compare(rows, models, modes, *, expected_ids=None):
    """Score model × mode matrices. The first mode supplies the baseline.

    Each row has id, lang, cluster, family, expected and answers. Require unique
    IDs, globally unique cluster labels per quartet and exact A/B/null cells.
    A null is a missing and incorrect response. Supply the complete expected_ids
    separately to detect omitted whole clusters. The caller verifies the two
    conditions and both answer orders in the original prompts.

    All arrays follow modes. Counts n and groups include the model dimension.
    Gains are wrong-to-right changes and losses are right-to-wrong changes.
    Bootstrap bounds apply to the aggregate difference from the first mode,
    both in correct responses and in percentage points.
    """
    clusters = _cohort(rows, models, modes, expected_ids)
    width = len(modes)
    languages = sorted({r["lang"] for r in rows})
    families = sorted({r["family"] for r in rows})
    total = _empty(width)
    per_model = {m: _empty(width) for m in models}
    per_lang = {l: _empty(width) for l in languages}
    per_pair = {m: {l: _empty(width) for l in languages} for m in models}
    per_family = {f: _empty(width) for f in families}
    vectors = []
    # Canonical ordering makes every bootstrap draw invariant to row shuffling.
    for key in sorted(clusters, key=lambda k: (isinstance(k, str), k)):
        group = clusters[key]
        lang, family = group[0]["lang"], group[0]["family"]
        contribution = [0] * width
        for i, model in enumerate(models):
            matched, missing = [0] * width, [0] * width
            for pos, row in enumerate(group):
                for j, answer in enumerate(row["answers"][i]):
                    if answer is None:
                        missing[j] += 1
                    elif answer == row["expected"]:
                        matched[j] |= 1 << pos
            for target in (total, per_model[model], per_lang[lang],
                           per_pair[model][lang], per_family[family]):
                _record(target, matched, missing)
            for j, value in enumerate(matched):
                contribution[j] += value.bit_count() - matched[0].bit_count()
        vectors.append(contribution)
    return {
        "models": models.copy(), "modes": modes.copy(), "baseline": modes[0],
        "tasks": len(rows), "clusters": len(clusters), "all": total,
        "by_model": per_model, "by_language": per_lang,
        "by_model_language": per_pair, "by_family": per_family,
        "bootstrap": _bootstrap(vectors, total["n"])
    }
