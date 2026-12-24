#!/usr/bin/env python3
"""Read the pinned Hugging Face JSONL files locally. No network requests."""

import argparse
import collections
import csv
import hashlib
import itertools
import json
import re
from pathlib import Path
from statistics import median

REVISION = "a0edfce088df956a224135959bddd23100c78157"
VENUES = {
    "iclr-2025": 545225429,
    "iclr-2026": 880866705,
    "neurips-2025": 365915614,
}
REVIEW_DIGESTS = {
    "iclr-2025": "85fa02293cfb718b492120deb9554b5507caec09e6524867245716b6749120c7",
    "iclr-2026": "473796b638f475c5b21ad9952596ef807276a9e9a19ff2d0bfd5ab08d82640c9",
    "neurips-2025": "b168e339c7e6ba4529dd543c5e2f64a62526fd11fe1c526017bb90327cfc54a3",
}
TAGS = {
    "E": "new_empirical_result",
    "C": "specific_clarification",
    "M": "corrected_factual_premise",
    "L": "specific_limitation",
    "W": "specific_main_text_change",
    "F": "kept_disputed_design_or_scope",
    "P": "key_evidence_deferred",
    "H": "direct_answer_at_start",
    "X": "shared_reply_reference",
    "K": "same_then_up",
}
WORD = re.compile(r"\b[\w]+(?:[-'][\w]+)*\b")
REVIEWER = re.compile(r"^Reviewer_[A-Za-z0-9]+$")
SCORE = r"(?:overall\s+)?(?:score|rating|recommendation|assessment|evaluation|decision)"
NUM = r"(?<![\d.])(10|[0-9])(?![\d.])"
PAIR = re.compile(r"\bfrom\s*\D{0,6}" + NUM + r"\s*\D{0,12}\bto\s*\D{0,6}" + NUM, re.I)
UP = r"(?:rais(?:e|ed|ing)|increas(?:e|ed|ing)|bump(?:ed|ing)?|upgrad(?:e|ed|ing))"
DOWN = r"(?:lower(?:ed|ing)?|decreas(?:e|ed|ing)|reduc(?:e|ed|ing)|downgrad(?:e|ed|ing))"
EDIT = r"(?:chang(?:e|ed|ing)|updat(?:e|ed|ing)|revis(?:e|ed|ing)|adjust(?:ed|ing)?|mov(?:e|ed|ing))"
SAME = r"(?:keep(?:ing)?|kept|maintain(?:ed|ing)?|retain(?:ed|ing)?|stick(?:ing)?\s+with|stand(?:ing)?\s+by)"
SUBJECT = r"(?:\bi\s+(?:(?:have|am|will|still|also|now|currently|decided to)\s+){0,3}|\bi['’](?:ve|m|ll)\s+|\bmy\s+)"
CLAUSE = re.compile(r"(?<=[.!?])\s+(?=[A-Z*])|\n+|;\s*")
MENTION = re.compile(SCORE, re.I)
TRANSITION = re.compile(
    rf"{SUBJECT}(?P<verb>{UP}|{DOWN}|{EDIT})\b[^\n.!?]{{0,55}}?\b(?:my\s+)?{SCORE}\b", re.I
)
KEEP = re.compile(
    rf"{SUBJECT}{SAME}\b[^\n.!?]{{0,80}}?\b(?:my\s+)?{SCORE}\b"
    rf"|\b(?:my|the)\s+(?:(?:initial|original|overall|final|current)\s+){{0,2}}{SCORE}\b"
    r"[^\n.!?]{0,55}\b(?:unchanged|remains?\s+(?:the same|unchanged)|stays?\s+(?:the same|unchanged))\b",
    re.I,
)
FUTURE = re.compile(r"\b(?:would|might|may|could|plan to|intend to|if)\b", re.I)
FUTURE_UPDATE = re.compile(
    r"\b(?:will|shall)\s+(?:also\s+|now\s+)?(?:raise|increase|bump|upgrade|change|update|adjust|revise|lower|reduce|decrease)\b|\bi['’]ll\s+(?:raise|increase|bump|upgrade|change|update|adjust|revise|lower|reduce|decrease)\b",
    re.I,
)
PRE_REBUTTAL = re.compile(r"\b(?:after (?:reading|the)|rebuttal|author response|author['’]?s?\s+(?:response|rebuttal)|post.discussion|post.rebuttal|updated?\s+(?:review|rating|score))\b", re.I)
EDIT_MARK = re.compile(r"\b(?:update|edit|post.rebuttal|after (?:reading|the)|rebuttal (?:update|response))\b", re.I)


def records(path):
    with Path(path).open("rb") as stream:
        for line in stream:
            yield json.loads(line)


def case_id(venue, review):
    value = f"{REVISION}/{venue}/{review['paper_id']}/{review['reply_id']}"
    return hashlib.sha256(value.encode()).hexdigest()[:16]


def role(note):
    signature = (note.get("signature") or "").rsplit("/", 1)[-1]
    if signature == "Authors":
        return "author"
    if REVIEWER.fullmatch(signature):
        return "reviewer"
    return "other"


def body(note):
    fields = note.get("text") or {}
    return "\n".join(value for k, value in fields.items() if isinstance(value, str) and k != "title")


def related_review(note, forum, review_ids, by_id):
    parent = note.get("replyto")
    seen = set()
    while parent in by_id and parent not in seen and parent != forum:
        if parent in review_ids:
            return parent
        seen.add(parent)
        parent = by_id[parent].get("replyto")
    return None


def signals(text):
    if not MENTION.search(text):
        return []
    found = []
    for line in CLAUSE.split(text):
        if not MENTION.search(line):
            continue
        change = TRANSITION.search(line)
        pair = PAIR.search(line)
        holding = KEEP.search(line)
        old, new = None, None
        if change and not FUTURE.search(line[:change.end()]) and not FUTURE_UPDATE.search(line):
            if pair and pair.start() > change.start():
                old, new = map(int, pair.groups())
                label = "up" if old < new else "down" if old > new else "same"
            elif re.fullmatch(UP, change["verb"], re.I):
                label = "up"
            elif re.fullmatch(DOWN, change["verb"], re.I):
                label = "down"
            else:
                continue
        elif holding and not FUTURE.search(line[:holding.end()]):
            label = "same"
        else:
            continue
        found.append([label, old, new, line.strip()[:450]])
    return found


def eligible_cases(venue, notes, counts, include_silent=False):
    forum = notes[0]["paper_id"]
    reviews = [n for n in notes if n["kind"] == "review" and role(n) == "reviewer"]
    review_ids = {n["reply_id"] for n in reviews}
    counts["forum"] += 1
    counts["review"] += len(reviews)
    if not reviews:
        return
    by_id = {n["reply_id"]: n for n in notes}
    counts["duplicate_reply_ids"] += len(notes) - len(by_id)
    branches = collections.defaultdict(list)
    for note in notes:
        if note["reply_id"] in review_ids:
            continue
        root = related_review(note, forum, review_ids, by_id)
        if root:
            branches[root].append(note)
    by_time = lambda note: (note["cdate_iso"] or "", note["reply_id"])
    for review in reviews:
        counts["review_with_rating_snapshot"] += review.get("rating") is not None
        branch = sorted(branches[review["reply_id"]], key=by_time)
        authors = [
            n for n in branch
            if role(n) == "author" and n["kind"] in ("rebuttal", "comment") and body(n).strip()
        ]
        if not authors:
            continue
        counts["author_replied"] += 1
        signature = review["signature"]
        first_author = by_time(authors[0])[0]
        follow = [
            n for n in branch
            if n["signature"] == signature and by_time(n)[0] >= first_author and body(n).strip()
        ]
        counts["explicit_reviewer_follow" if follow else "no_explicit_reviewer_follow"] += 1
        fields = review.get("text") or {}
        justification = fields.get("final_justification") or ""
        if justification.strip():
            counts["final_justification"] += 1
        statements = []
        for note in follow:
            statements.extend([note["reply_id"], *s] for s in signals(body(note)))
        if justification:
            statements.extend(["final", *s] for s in signals(justification))
        if venue != "neurips-2025":
            # ICLR puts some discussion updates inside the edited official review.
            for field, value in fields.items():
                if isinstance(value, str) and PRE_REBUTTAL.search(value):
                    for label, old, new, quote in signals(value):
                        if EDIT_MARK.search(quote) or PRE_REBUTTAL.search(value[max(0, value.find(quote) - 350):value.find(quote)]):
                            statements.append([f"review:{field}", label, old, new, quote])
        labels = {s[1] for s in statements}
        label = "unknown"
        if len(labels) == 1:
            label = next(iter(labels))
        elif labels:
            label = "conflict"
        counts["rule_" + label] += 1
        if not follow and statements:
            counts["rule_score_signal_without_reply"] += 1
            counts["rule_" + label + "_without_reply"] += 1
        if statements:
            counts["rule_numeric_pair"] += any(s[2] is not None for s in statements)
            counts["rule_numeric_snapshot_mismatch"] += any(
                s[3] is not None and review["rating"] is not None and s[3] != review["rating"]
                for s in statements
            )
        if include_silent or follow or justification or statements:
            yield {
                "case": case_id(venue, review),
                "venue": venue,
                "paper": forum,
                "review": review,
                "branch": branch,
                "authors": [n["reply_id"] for n in authors],
                "follow": [n["reply_id"] for n in follow],
                "rule": label,
                "signals": statements,
                "author_words": sum(len(WORD.findall(body(n))) for n in authors),
            }


def verify_reviews(path, venue, partial=False):
    byte_size = path.stat().st_size
    if partial:
        return byte_size, None
    if byte_size != VENUES[venue]:
        raise ValueError(f"{venue} byte size differs from pinned revision")
    with path.open("rb") as stream:
        digest = hashlib.file_digest(stream, "sha256").hexdigest()
    if digest != REVIEW_DIGESTS[venue]:
        raise ValueError(f"{venue} digest differs from pinned revision")
    return byte_size, digest


def scan(args):
    stats = {}
    with args.cases.open("w", encoding="utf8") as cases:
        for venue in args.venues:
            counts = collections.Counter()
            path = args.source / f"{venue}.reviews.jsonl"
            byte_size, digest = verify_reviews(path, venue, args.partial)
            seen = set()
            for forum, group in itertools.groupby(records(path), key=lambda row: row["paper_id"]):
                if forum in seen:
                    raise ValueError(f"{venue} reviews are not grouped by forum")
                seen.add(forum)
                notes = list(group)
                counts["reply_rows"] += len(notes)
                for case in eligible_cases(venue, notes, counts):
                    cases.write(json.dumps(case, ensure_ascii=False) + "\n")
            paper_path = args.source / f"{venue}.papers.jsonl"
            if paper_path.is_file():
                paper_ids = {paper["id"] for paper in records(paper_path)}
                counts["paper_rows_unique"] = len(paper_ids)
                counts["forum_with_paper_metadata"] = len(paper_ids & seen)
            stats[venue] = {
                "input_review_bytes": byte_size,
                "input_review_verified_sha256": digest,
                **counts,
            }
    write_json(args.stats, {"revision": REVISION, "coverage": stats})


def write_json(path, data):
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf8")


def trace(args):
    wanted = set(args.case)
    found = {}
    for case in records(args.cases):
        if case["case"] in wanted:
            found[case["case"]] = case
            if len(found) == len(wanted):
                break
    if set(found) != wanted:
        raise ValueError("Requested case is absent from the private case file")
    if args.source:
        by_venue = collections.defaultdict(lambda: collections.defaultdict(list))
        for case in found.values():
            by_venue[case["venue"]][case["paper"]].append(case)
        for venue, forums in by_venue.items():
            path = args.source / f"{venue}.reviews.jsonl"
            for forum, group in itertools.groupby(records(path), key=lambda row: row["paper_id"]):
                if forum in forums:
                    context = list(group)
                    for case in forums.pop(forum):
                        case["full_public_forum"] = context
                    if not forums:
                        break
            if forums:
                raise ValueError("Requested forum is absent from the local source file")
    for key in args.case:
        print(json.dumps(found[key], ensure_ascii=False))


def cell(num, denom):
    return {"n": num, "denom": denom, "pct": round(100 * num / denom, 2) if denom else None}


def count_matching(rows, condition):
    return cell(sum(condition(row) for row in rows), len(rows))


def comparison(rows):
    groups = {label: [row for row in rows if row["reviewed_label"] == label] for label in ("up", "same")}
    topics = {
        name: {label: count_matching(items, lambda row: code in row["author_codes"])
               for label, items in groups.items()}
        for code, name in TAGS.items()
    }
    lengths = {}
    for label, items in groups.items():
        words = [int(row["first_author_words"]) for row in items]
        lengths[label] = {
            "n": len(words),
            "median": median(words),
            "under_200": cell(sum(n < 200 for n in words), len(words)),
            "200_to_399": cell(sum(200 <= n < 400 for n in words), len(words)),
            "400_or_more": cell(sum(n >= 400 for n in words), len(words)),
            "direct_by_length": {
                name: count_matching(
                    [row for row in items if low <= int(row["first_author_words"]) < high],
                    lambda row: "H" in row["author_codes"],
                )
                for name, low, high in (("under_200", 0, 200), ("200_to_399", 200, 400), ("400_or_more", 400, 10**9))
            },
        }
    return {
        "sample_sizes": {k: len(v) for k, v in groups.items()},
        "author_codes": topics,
        "first_author_words": lengths,
        "reviewer_reasons": {
            label: dict(collections.Counter(reason for row in items for reason in row["reviewer_reason"].split("+")))
            for label, items in groups.items()
        },
        "no_attributed_reason": {
            label: count_matching(items, lambda row: row["reviewer_reason"] in ("-", "GEN"))
            for label, items in groups.items()
        },
        "new_result_when_keeping_design": {
            label: count_matching(
                [row for row in items if "F" in row["author_codes"]],
                lambda row: "E" in row["author_codes"],
            )
            for label, items in groups.items()
        },
        "filtered_comparisons": {
            "no_shared_reference": {
                name: {
                    label: count_matching(
                        [row for row in items if "X" not in row["author_codes"]],
                        lambda row: code in row["author_codes"],
                    )
                    for label, items in groups.items()
                }
                for code, name in TAGS.items()
            },
            "no_high_snapshot": {
                name: {
                    label: count_matching(
                        [row for row in items if row["snapshot_rating"] and int(row["snapshot_rating"]) < 8],
                        lambda row: code in row["author_codes"],
                    )
                    for label, items in groups.items()
                }
                for code, name in TAGS.items()
            },
        },
    }


def audit_summary(rows):
    strata = collections.defaultdict(list)
    for row in rows:
        strata[row["cohort"]].append(row)
    return {
        name: {
            "direction_agreement": count_matching(items, lambda row: row["rule_label"] == row["reviewed_label"]),
            "reviewed_outcomes": dict(collections.Counter(row["reviewed_label"] for row in items)),
            "confusion": {
                prediction: dict(collections.Counter(
                    row["reviewed_label"] for row in items if row["rule_label"] == prediction
                ))
                for prediction in sorted({row["rule_label"] for row in items})
            },
            "numeric_tuple_agreement": count_matching(
                [row for row in items if row["rule_score_pairs"]],
                lambda row: row["reviewed_label"] == "up"
                and f"{row['reported_before']}>{row['reported_after']}" in row["rule_score_pairs"].split("|"),
            ),
        }
        for name, items in strata.items()
    }


def summarize(args):
    with args.encoding.open(encoding="utf8", newline="") as stream:
        rows = list(csv.DictReader(stream))
    ids = [row["case_id"] for row in rows]
    if len(set(ids)) != len(ids):
        raise ValueError("Duplicate anonymous case IDs")
    deep = [row for row in rows if row["cohort"] == "deep"]
    if len([row for row in deep if row["reviewed_label"] in ("up", "same")]) < 150:
        raise ValueError("Fewer than 150 reviewed up or same cases in the comparison")
    low = [
        row for row in rows if row["cohort"] in ("deep", "low_pair") and row["reviewed_label"] == "up"
        and row["reported_before"] and int(row["reported_before"]) <= 3 and row["reported_after"]
    ]
    stable_low = [row for row in deep if row["reviewed_label"] == "same"
                  and row["snapshot_rating"] and int(row["snapshot_rating"]) <= 3]
    coverage = {}
    for path in args.coverage:
        source = json.loads(path.read_text(encoding="utf8"))
        if source["revision"] != REVISION:
            raise ValueError("Coverage revision differs from the pinned corpus")
        coverage.update(source["coverage"])
    data = {
        "revision": REVISION,
        "coverage": {
            venue: {
                **counts,
                "no_standalone_reviewer_follow_rate": cell(
                    counts.get("no_explicit_reviewer_follow", 0), counts.get("author_replied", 0)
                ),
            }
            for venue, counts in coverage.items()
        },
        "coded_rows": len(rows),
        "deep_threads_reviewed": len(deep),
        "deep_threads_with_context_checked": sum(row["direct_context_complete"] == "1" for row in deep),
        "deep_comparison": comparison(deep),
        "rule_audit": audit_summary(rows),
        "low_scores": {
            "up_with_explicit_endpoints": len(low),
            "up_by_pair": dict(sorted(collections.Counter(
                f"{row['reported_before']}>{row['reported_after']}" for row in low
            ).items())),
            "up_with_snapshot_agreement": count_matching(
                low, lambda row: row["reported_after"] == row["snapshot_rating"]
            ),
            "up_reported_end_at_least_6": count_matching(
                low, lambda row: int(row["reported_after"]) >= 6
            ),
            "up_reviewer_reasons": dict(collections.Counter(
                reason for row in low for reason in row["reviewer_reason"].split("+")
            )),
            "same_with_low_snapshot": len(stable_low),
            "same_low_reviewer_reasons": dict(collections.Counter(
                reason for row in stable_low for reason in row["reviewer_reason"].split("+")
            )),
            "same_low_author_codes": {
                name: count_matching(stable_low, lambda row: code in row["author_codes"])
                for code, name in TAGS.items()
            },
        },
    }
    if args.population:
        population = json.loads(args.population.read_text(encoding="utf8"))
        if population["revision"] != REVISION:
            raise ValueError("Population revision differs from the pinned corpus")
        data["iclr_2025_population"] = population
    write_json(args.output, data)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    command = commands.add_parser("scan", help="stream input files into a private local case file")
    command.add_argument("--source", type=Path, required=True)
    command.add_argument("--cases", type=Path, required=True)
    command.add_argument("--stats", type=Path, required=True)
    command.add_argument("--venues", nargs="+", choices=VENUES, default=["iclr-2025"])
    command.add_argument("--partial", action="store_true", help="allow a shorter file for diagnostics")
    command.set_defaults(run=scan)
    command = commands.add_parser("trace", help="read original text from private local data")
    command.add_argument("--cases", type=Path, required=True)
    command.add_argument("--case", nargs="+", required=True)
    command.add_argument("--source", type=Path, help="add the full forum from the local corpus")
    command.set_defaults(run=trace)
    command = commands.add_parser("summarize", help="recompute anonymized statistics from the CSV")
    command.add_argument("--encoding", type=Path, required=True)
    command.add_argument("--coverage", type=Path, nargs="+", required=True)
    command.add_argument("--population", type=Path, help="include the ICLR 2025 population analysis")
    command.add_argument("--output", type=Path, required=True)
    command.set_defaults(run=summarize)
    args = parser.parse_args()
    args.run(args)


if __name__ == "__main__":
    main()
