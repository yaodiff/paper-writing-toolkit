#!/usr/bin/env python3
"""Measure timestamped ICLR 2025 rebuttal patterns in the pinned local files."""

import argparse
import csv
import hashlib
import itertools
import json
import re
from collections import Counter, defaultdict
from dataclasses import dataclass
from datetime import datetime
from fractions import Fraction
from math import sqrt
from pathlib import Path

from rebuttal import CLAUSE, REVISION, WORD, body, cell, eligible_cases, records, verify_reviews, write_json

VENUE = "iclr-2025"
HOUR = 3600
WINDOW = 48 * HOUR
COMPLETED = "completed"
ANNOUNCED = "announced"
UP_TYPES = {COMPLETED, ANNOUNCED}
AUDIT_SEED = "iclr25-score-audit-v2"
ANNOUNCED_AUDIT_SEED = "iclr25-score-announcements-v2-final"
AUDIT_SIZES = {COMPLETED: 50, ANNOUNCED: 50, "unmatched": 150}
PERIODS = (
    ("11-12..11-17", "2024-11-12", "2024-11-17"),
    ("11-18..11-20", "2024-11-18", "2024-11-20"),
    ("11-21..11-23", "2024-11-21", "2024-11-23"),
    ("11-24..11-26", "2024-11-24", "2024-11-26"),
    ("11-27..11-30", "2024-11-27", "2024-11-30"),
    ("12-01..12-04", "2024-12-01", "2024-12-04"),
)

SCORE = r"(?:(?:(?:overall|review|main|final|original|initial|current)\s+){0,2}(?:score|rating|recommendation)|overall\s+assessment)\b"
SUBSCORE = r"confidence|soundness|presentation|contribution|technical quality|novelty"
NUMBER = rf"(10|[13568])(?!\d|\.\d|\s*(?:/|%|\)|[-–]\s*\d)|\s+(?:for|on|of)\s+(?:the\s+)?(?:{SUBSCORE})\b)"
INCREASE = r"rais(?:e|ed|ing)|increas(?:e|ed|ing)|bump(?:ed|ing)?|upgrad(?:e|ed|ing)|improv(?:e|ed|ing)"
DECREASE = r"lower(?:ed|ing)?|decreas(?:e|ed|ing)|reduc(?:e|ed|ing)|downgrad(?:e|ed|ing)"
CHANGE = r"chang(?:e|ed|ing)|updat(?:e|ed|ing)|adjust(?:ed|ing)?|revis(?:e|ed|ing)"
HOLD = r"keep(?:ing)?|kept|maintain(?:ed|ing)?|retain(?:ed|ing)?"
ADVERB = r"already|accordingly|therefore|thus|so|hence|consequently|subsequently|finally|also|now|just|further|slightly|definitely|indeed|actually|hereby|personally|ultimately|recently"
MODIFIER = rf"(?:{ADVERB}|have|had|am|was|be|will|shall|would|did|do|(?:going|decid(?:e|ed)|intend(?:ed)?|plan(?:ned)?|happy|glad|pleased|like)\s+to)"
ACTION = re.compile(
    rf"(?:\bi(?P<clitic>['’](?:ve|m|ll|d))?\s+|(?P<omitted>^|\b(?:and|so)\s+|,\s*))"
    rf"(?P<lead>(?:{MODIFIER}\s+){{0,7}})"
    rf"(?:(?P<up>{INCREASE})|(?P<down>{DECREASE})|(?P<change>{CHANGE})|(?P<same>{HOLD}))"
    rf"\s+(?:{ADVERB}\s+)?(?P<owner>my|the)?\s*{SCORE}",
    re.I,
)
UNCHANGED = re.compile(rf"\bmy\s+{SCORE}[^.!?\n]{{0,32}}?\b(?:is|was|remains?|stays?)\s+(?:unchanged|the same)\b", re.I)
SUBSCORE_AFTER = re.compile(
    rf"^\s+(?:(?:to|at)\s+(?:a\s+)?\d+\s+)?(?:for|on|of)\s+(?:the\s+)?(?:{SUBSCORE})\b", re.I
)
SCORE_MENTION = re.compile(r"\b(?:scores?|ratings?|recommendations?|assessment)\b", re.I)
SCORE_OR_RATING = re.compile(r"\b(?:scores?|ratings?)\b", re.I)
CONDITIONAL = re.compile(r"\b(?:would|might|may|could|plan to|intend to|if|unless|pending)\b", re.I)
DEPENDENCY = re.compile(
    r"\b(?:if|whether|unless|assuming|pending|provided that|on (?:the )?condition|conditioned on|conditional(?:ly)?|contingent|subject to|as long as|in case)\b",
    re.I,
)
FUTURE_DEPENDENCY = re.compile(
    r"\b(?:once|as soon as|with (?:the )?understanding that|upon (?:the release|publication|receiving)\b|"
    r"after (?:you|the authors|the manuscript)\b|when (?:you|the authors)\b)",
    re.I,
)
NEGATION = re.compile(r"\b(?:not|never|no longer|cannot|\w+n['’]t)\b", re.I)
ANNOUNCEMENT = re.compile(r"\b(?:will|shall|going to|decid(?:e|ed)|intend(?:ed)?|plan(?:ned)?|happy|glad|pleased|like)\b", re.I)
NEW_CLAUSE = re.compile(r"[,–—]\s*(?:and\s+)?(?=i\b|we\b|please\b|let me\b|thanks?\b)|\b(?:but|and)\s+(?=i\b|we\b|please\b)", re.I)
RETURN = re.compile(r"\b(?:back (?:up )?to|restor(?:e|ed|ing)|revert(?:ed|ing)?)\b", re.I)
TARGET = re.compile(r"^\s+to\s+(?:a\s+)?(\d{1,2})(?!\d|\.\d)", re.I)
FUTURE_REVIEW = re.compile(r"\bafter (?:reviewing|reading)\s+(?:the\s+)?(?:rebuttal|revised|updated|new)\b", re.I)
RATING_VALUES = {1, 3, 5, 6, 8, 10}
BEFORE_NUMBER = r"(?:(?:my|the|an)\s+)?(?:(?:original|initial)\s+(?:(?:score|rating)\s+(?:of\s+)?)?)?"
PAIR = re.compile(rf"^\s+from\s+{BEFORE_NUMBER}{NUMBER}\s*(?:\([^)]{{1,40}}\)\s*)?(?:to|[-=]>|→)\s*{NUMBER}", re.I)
REVERSE_PAIR = re.compile(rf"^\s+to\s+{NUMBER}\s*\(?from\s+{BEFORE_NUMBER}{NUMBER}", re.I)
ORIGINAL_SCORE = re.compile(
    rf"\b(?:(?:my|the)[ \t]+(?:initial|original|pre[- ]rebuttal)[ \t]+(?:overall[ \t]+)?"
    rf"(?:score|rating|recommendation)[ \t]*(?:was|is|of|:|=)?[ \t]*|"
    rf"i[ \t]+(?:initially|originally)[ \t]+(?:(?:gave|assigned)[ \t]+(?:(?:it|this (?:paper|submission))[ \t]+)?"
    rf"(?:a[ \t]+)?(?:(?:score|rating)[ \t]+(?:of[ \t]+)?)?|rated[ \t]+(?:it|this (?:paper|submission))[ \t]+)){NUMBER}",
    re.I,
)
CURRENT_SCORE = re.compile(
    rf"\b(?:my\s+(?:current\s+|overall\s+|main\s+)?(?:score|rating)\s*(?:is|was|of|:|=)\s*|"
    rf"i\s+(?:give|assign|gave|assigned)\s+(?:(?:it|this (?:paper|submission))\s+)?(?:a\s+)?(?:score|rating)\s+(?:of\s+)?){NUMBER}",
    re.I,
)
PAST_PASSIVE_UP = re.compile(rf"\b(?:it|my\s+{SCORE})\s+(?:was|has been)\s+(?:raised|increased)\s+to\s+{NUMBER}", re.I)
OWN_PASSIVE_UP = re.compile(
    rf"\bmy\s+{SCORE}\s+(?P<aux>has (?:now )?been|was|is being|will be)\s+(?:raised|increased|upgraded)\b",
    re.I,
)
POST_DISCUSSION = re.compile(
    r"(?im)^[\s#*_-]*(?:update(?:s|d)?\b|edit(?:ed)?\b|post[- ](?:rebuttal|discussion)\b|after\s+(?:the\s+)?(?:rebuttal|discussion|reading the (?:author|rebuttal)))"
)
POST_UPDATE = re.compile(
    r"\b(?:rebuttal|author(?:s['’]?|['’]s)?\s+(?:reply|response)|(?:post|after)[ -]+(?:the\s+)?discussion)\b",
    re.I,
)
REMINDER_CUE = re.compile(
    r"\b(?:follow(?:ing)?[ -]up|remind(?:er|ing| you)?|reaching out again|"
    r"(?:discussion|rebuttal)\s+(?:period|phase|deadline|window).{0,55}(?:end|clos|approach|near)|"
    r"(?:our|the)\s+(?:previous|earlier|prior)\s+(?:replies|reply|response|rebuttal|answers)|"
    r"had\s+(?:a|the)\s+chance\s+to\s+(?:read|see|review))\b",
    re.I | re.S,
)
REMINDER_ASK = re.compile(
    r"\b(?:review|read|check|consider|revisit|reassess|reconsider|acknowledge)\b.{0,36}\b(?:response|rebuttal|reply|rating|score|evaluation)|"
    r"\b(?:whether|if)\b.{0,60}\b(?:addressed|answered|resolved|had a chance|remaining concerns|further questions)|"
    r"\b(?:let us know|please confirm|your feedback|your thoughts|appreciate your response)\b",
    re.I | re.S,
)
REMINDER_REQUEST = re.compile(
    r"\b(?:could|would|please|kindly)\b.{0,35}\b(?:confirm|let us know|tell us)\b.{0,75}\b(?:addressed|resolved|satisfactory|remaining concerns|rebuttal)",
    re.I | re.S,
)
NEW_RESULT = re.compile(
    r"\b(?:we|our).{0,20}\b(?:ran|measured|conducted|repeated|evaluated|tested|reproduced)\b|"
    r"\b(?:results? (?:show|indicate|are as follows)|as shown (?:below|in the (?:table|figure))|"
    r"we (?:obtain|observe|find|report)\b)\b|\d+(?:\.\d+)?\s*%|\|[^\n]+\|",
    re.I,
)
ACCEPTED = {"poster", "spotlight", "oral"}


def timestamp(note):
    value = note.get("cdate_iso")
    return int(datetime.fromisoformat(value).timestamp()) if value else None


def plain(text):
    lines = (line for line in text.splitlines() if not line.lstrip().startswith(">"))
    return "\n".join(lines).replace("**", "").replace("__", "").replace("`", "")


def score_statements(text):
    if not SCORE_MENTION.search(text):
        return []
    found = []
    for clause in CLAUSE.split(plain(text)):
        initial = ORIGINAL_SCORE.search(clause)
        passive = PAST_PASSIVE_UP.search(clause)
        if initial and passive and not DEPENDENCY.search(clause) and not NEGATION.search(clause):
            old, new = int(initial[1]), int(passive[1])
            if old < new:
                found.append((COMPLETED, old, new))
        owned = OWN_PASSIVE_UP.search(clause)
        if owned and not DEPENDENCY.search(clause) and not RETURN.search(clause[owned.end():]):
            is_future = owned["aux"].lower() == "will be"
            if not is_future or not FUTURE_DEPENDENCY.search(clause):
                found.append((ANNOUNCED if is_future else COMPLETED, None, None))
        for match in ACTION.finditer(clause):
            label = next(name for name in ("up", "down", "change", "same") if match[name])
            lead = match["lead"]
            clitic = (match["clitic"] or "")[1:].lower()
            prior = clause[:match.start()]
            tail = NEW_CLAUSE.split(clause[match.end():], maxsplit=1)[0]
            if SUBSCORE_AFTER.match(tail) or DEPENDENCY.search(prior) or DEPENDENCY.search(tail):
                continue
            if NEGATION.search(lead) or re.search(r"\b(?:not|never)\s*$", prior, re.I):
                continue
            if match["omitted"] is not None and not lead and not re.search(r"(?:ed|pt|ing)$", match[label], re.I):
                continue
            if match["omitted"] and not re.search(r"\bi\b", prior, re.I) and (match["owner"] or "").lower() != "my":
                continue
            announced = clitic == "ll" or ANNOUNCEMENT.search(lead)
            if (clitic == "d" or re.search(r"\bwould\b", lead, re.I)) and not announced:
                continue
            target = TARGET.match(tail)
            if announced and (FUTURE_DEPENDENCY.search(prior) or FUTURE_DEPENDENCY.search(tail) or FUTURE_REVIEW.search(tail)
                              or (target and int(target[1]) not in RATING_VALUES)):
                continue
            if label in ("up", "change") and RETURN.search(tail):
                continue
            pair = PAIR.match(tail)
            reverse = REVERSE_PAIR.match(tail)
            old = new = None
            if pair or reverse:
                old, new = map(int, (pair or reverse).groups())
                if reverse:
                    old, new = new, old
                pair_label = "up" if new > old else "down" if new < old else "same"
                if label not in ("change", pair_label):
                    continue
                label = pair_label
            if label != "change":
                if label == "up":
                    label = ANNOUNCED if announced else COMPLETED
                found.append((label, old, new))
        if UNCHANGED.search(clause) and not CONDITIONAL.search(clause):
            found.append(("same", None, None))
    return found


def message_text(note):
    title = (note.get("text") or {}).get("title", "")
    return f"{title}\n{body(note)}"


def is_reminder(note):
    text = plain(body(note))
    if not text or len(WORD.findall(text)) > 180 or NEW_RESULT.search(text):
        return False
    title = (note.get("text") or {}).get("title", "")
    return bool((REMINDER_CUE.search(f"{title}\n{text}") and REMINDER_ASK.search(text))
                or REMINDER_REQUEST.search(text))


def original_score(review, reviewer_notes):
    numerical = set()
    sources = set()
    display = plain(body(review))
    before_update = POST_DISCUSSION.split(display, maxsplit=1)[0]
    # Numbers from the review prose are separate from the structured rating snapshot.
    for clause in CLAUSE.split(before_update):
        if SCORE_MENTION.search(clause) and not POST_UPDATE.search(clause) and not CONDITIONAL.search(clause):
            values = CURRENT_SCORE.findall(clause)
            if values:
                numerical.update(map(int, values))
                sources.add("initial_review_prose")
    values = ORIGINAL_SCORE.findall(display)
    if values:
        numerical.update(map(int, values))
        sources.add("explicit_original_in_review")
    for note in reviewer_notes:
        text = plain(body(note))
        if not SCORE_MENTION.search(text):
            continue
        values = ORIGINAL_SCORE.findall(text)
        if values:
            numerical.update(map(int, values))
            sources.add("explicit_original_in_comment")
    return next(iter(numerical)) if len(numerical) == 1 else None, sorted(sources), len(numerical) > 1


@dataclass
class Thread:
    key: str
    author_at: int
    date: str
    reply_at: int | None
    raise_times: dict[str, int]
    directions: set[str]
    reminder_at: int | None
    next_author_at: int | None
    original: int | None
    score_sources: list[str]
    score_conflict: bool
    first_documented_before: int | None


def collect_audit_message(frames, case_key, note, text, labels):
    if COMPLETED in labels:
        stratum = COMPLETED
    elif ANNOUNCED in labels:
        stratum = ANNOUNCED
    elif SCORE_OR_RATING.search(text):
        stratum = "unmatched"
    else:
        return
    message_id = hashlib.sha256(f"{case_key}/{note['reply_id']}".encode()).hexdigest()[:16]
    frames[stratum].append({"message_id": message_id, "case_id": case_key, "text": text})


def classify(case, audit_frames):
    review = case["review"]
    authors = [n for n in case["branch"] if n["reply_id"] in case["authors"] and n.get("cdate_iso")]
    if not authors:
        return None
    first = authors[0]
    author_at = timestamp(first)
    reviewer_notes = [
        note for note in case["branch"]
        if note["signature"] == review["signature"] and note.get("cdate_iso") and body(note).strip()
    ]
    follow = [note for note in reviewer_notes if timestamp(note) >= author_at]
    reply_at = timestamp(follow[0]) if follow else None
    raise_times = {}
    first_documented_before = None
    directions = set()
    for note in follow:
        text = message_text(note)
        statements = score_statements(text)
        collect_audit_message(audit_frames, case["case"], note, text, {s[0] for s in statements})
        for label, old, _ in statements:
            directions.add(label)
            if label in UP_TYPES and label not in raise_times:
                raise_times[label] = timestamp(note)
            if (label in UP_TYPES or label == "down") and old is not None and first_documented_before is None:
                first_documented_before = old
    # Explicitly marked additions can establish direction, but carry no separate timestamp.
    for value in (review.get("text") or {}).values():
        if not isinstance(value, str) or not SCORE_MENTION.search(value):
            continue
        marker = POST_DISCUSSION.search(plain(value))
        if marker:
            directions.update(label for label, _, _ in score_statements(plain(value)[marker.start():]))
    reminder_at = next_author_at = None
    for i, note in enumerate(authors[1:], 1):
        time = timestamp(note)
        if reply_at is not None and time >= reply_at:
            break
        if time >= author_at + 12 * HOUR and is_reminder(note):
            reminder_at = time
            if i + 1 < len(authors):
                next_author_at = timestamp(authors[i + 1])
            break
    original, sources, conflict = original_score(review, reviewer_notes)
    return Thread(
        case["case"], author_at, first["cdate_iso"][:10], reply_at, raise_times, directions,
        reminder_at, next_author_at, original, sources, conflict, first_documented_before,
    )


def raise_counts(threads, include_updates=False, within_48h=False):
    counts = Counter()
    for thread in threads:
        labels = thread.directions if include_updates else thread.raise_times
        done = COMPLETED in labels
        announced = ANNOUNCED in labels
        if within_48h:
            done = done and thread.raise_times[COMPLETED] - thread.author_at <= WINDOW
            announced = announced and thread.raise_times[ANNOUNCED] - thread.author_at <= WINDOW
        counts["completed"] += done
        counts["announced_only"] += announced and not done
        counts["announced_including_completed"] += announced
        counts["both"] += done and announced
        counts["any"] += done or announced
    return {k: cell(n, len(threads)) for k, n in counts.items()} if counts else {
        k: cell(0, len(threads)) for k in ("completed", "announced_only", "announced_including_completed", "both", "any")
    }


def thread_results(threads):
    replies = [t for t in threads if t.reply_at is not None]
    n = len(threads)
    return {
        "threads": n,
        "reply": cell(len(replies), n),
        "no_reply": cell(n - len(replies), n),
        "raises_in_comments": raise_counts(threads),
        "raises_among_replies": raise_counts(replies),
        "raises_in_comments_or_update": raise_counts(threads, include_updates=True),
        "raises_among_replies_with_updates": raise_counts(replies, include_updates=True),
        "raises_in_update_without_reply": raise_counts(
            [t for t in threads if t.reply_at is None], include_updates=True
        ),
        "explicit_same_without_up_or_down": cell(sum(t.directions == {"same"} for t in threads), n),
        "reply_within_48h": cell(sum(t.reply_at is not None and t.reply_at - t.author_at <= WINDOW for t in threads), n),
        "raises_in_comments_within_48h": raise_counts(threads, within_48h=True),
    }


def reminder_results(threads):
    reminded = [t for t in threads if t.reminder_at is not None]
    replied = [t for t in reminded if t.reply_at is not None]
    within = {t.key for t in replied if t.reply_at - t.reminder_at <= WINDOW}
    before_next = [t for t in replied if t.next_author_at is None or t.reply_at < t.next_author_at]
    return {
        "first_reminder_threads": len(reminded),
        "later_reply": cell(len(replied), len(reminded)),
        "reply_within_48h": cell(len(within), len(reminded)),
        "reply_before_any_further_author_post": cell(len(before_next), len(reminded)),
        "reply_within_48h_and_before_further_author_post": cell(sum(t.key in within for t in before_next), len(reminded)),
        "raises_in_comments_after_reminder": raise_counts(reminded),
    }


def score_results(threads):
    counts = Counter()
    by_score = defaultdict(list)
    for thread in threads:
        if thread.original is None:
            continue
        counts.update(thread.score_sources)
        by_score[str(thread.original)].append(thread)
    documented = [t for t in threads if t.original is not None]
    return {
        "documented_original_score": cell(len(documented), len(threads)),
        "original_score_sources": dict(counts),
        "conflicting_original_scores": sum(t.score_conflict for t in threads),
        "first_visible_numeric_change_has_before_score": sum(t.first_documented_before is not None for t in threads),
        "by_original_score": {score: thread_results(by_score[score]) for score in sorted(by_score, key=int)},
    }


def accepted_cell(papers):
    return cell(sum(p["accepted"] for p in papers), len(papers))


def adjust(papers, stratum):
    groups = defaultdict(lambda: defaultdict(list))
    for paper in papers:
        groups[stratum(paper)][paper["group"]].append(paper)
    comparable = [group for group in groups.values() if group["up"] and group["comparison"]]
    weights = [min(len(group["up"]), len(group["comparison"])) for group in comparable]
    total = sum(weights)
    adjusted = {
        label: round(100 * sum(weight * accepted_cell(group[label])["n"] / len(group[label])
                               for weight, group in zip(weights, comparable)) / total, 2) if total else None
        for label in ("up", "comparison")
    }
    return {
        "overlapping_strata": len(comparable),
        "matched_weight_per_group": total,
        "common_support_observed": {
            label: accepted_cell([p for group in comparable for p in group[label]])
            for label in ("up", "comparison")
        },
        "standardized_pct": adjusted,
    }


def acceptance_results(papers, wide, tier="any"):
    compare = [
        {**p, "group": "up" if p["up"] else "comparison"} for p in papers
        if (p["up"] and (tier == "any" or p["raise_tier"] == tier))
        or (not p["up"] and (p["discussed"] if wide else p["only_same"]))
    ]
    groups = {label: [p for p in compare if p["group"] == label] for label in ("up", "comparison")}
    bands = [(0, 4), (4, 5), (5, 6), (6, 7), (7, 8), (8, 11)]
    return {
        "overall": {label: accepted_cell(items) for label, items in groups.items()},
        "by_snapshot_mean_band": {
            f"{left}..<{right}": {label: accepted_cell([p for p in items if left <= p["mean"] < right])
                                  for label, items in groups.items()}
            for left, right in bands
        },
        "adjusted_half_point_and_area": adjust(compare, lambda p: (p["mean"] * 2 // 1, p["area"])),
        "adjusted_exact_mean_and_area": adjust(compare, lambda p: (p["mean"], p["area"])),
    }


def sample_audit(frames):
    sample = {}
    for label, n in AUDIT_SIZES.items():
        seed = ANNOUNCED_AUDIT_SEED if label == ANNOUNCED else AUDIT_SEED
        sample[label] = sorted(
            frames[label], key=lambda row: hashlib.sha256(f"{seed}/{row['message_id']}".encode()).digest()
        )[:n]
    return sample


def wilson(events, n):
    z = 1.959963984540054
    p = events / n
    scale = 1 + z * z / n
    center = (p + z * z / (2 * n)) / scale
    half = z * sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / scale
    return [round(100 * max(0, center - half), 2), round(100 * min(1, center + half), 2)]


def audit_results(frames, sample, path):
    result = {
        "seeds": {key: ANNOUNCED_AUDIT_SEED if key == ANNOUNCED else AUDIT_SEED for key in AUDIT_SIZES},
        "frame_messages": {key: len(frames[key]) for key in AUDIT_SIZES},
    }
    if not path:
        return result
    with path.open(encoding="utf8", newline="") as stream:
        rows = list(csv.DictReader(stream))
    keyed = {row["message_id"]: row for row in rows}
    expected = {row["message_id"] for group in sample.values() for row in group}
    if set(keyed) != expected or len(rows) != len(expected):
        raise ValueError("Audit CSV does not match the seeded draw")
    checks = {}
    for label, group in sample.items():
        counts = Counter()
        for row in group:
            coded = keyed[row["message_id"]]
            if coded["stratum"] != label or coded["case_id"] != row["case_id"]:
                raise ValueError("Audit CSV contains a mismatched stratum or case")
            gold = coded["judgment"]
            if gold not in (COMPLETED, ANNOUNCED, "both", "none"):
                raise ValueError("Audit CSV contains an invalid judgment")
            counts[gold] += 1
        n = len(group)
        if label == "unmatched":
            missed = n - counts["none"]
            ci = wilson(missed, n)
            checks[label] = {
                "judgments": dict(counts),
                "missed_among_unmatched_score_or_rating_messages": cell(missed, n),
                "wilson_95_pct": ci,
                "estimated_missed_messages": round(len(frames[label]) * missed / n),
            }
        else:
            same_tier = counts[label] + counts["both"]
            checks[label] = {
                "judgments": dict(counts),
                "same_tier_precision": cell(same_tier, n),
                "either_tier_precision": cell(n - counts["none"], n),
            }
    result["sample_checks"] = checks
    return result


def run(args):
    source = args.source / f"{VENUE}.reviews.jsonl"
    byte_size, digest = verify_reviews(source, VENUE)
    metadata = {p["id"]: p for p in records(args.source / f"{VENUE}.papers.jsonl")}
    counts = Counter()
    decisions = Counter()
    frames = defaultdict(list)
    all_threads = []
    papers = []
    seen = set()
    for forum, group in itertools.groupby(records(source), key=lambda n: n["paper_id"]):
        if forum in seen:
            raise ValueError("Reviews are not grouped by forum")
        seen.add(forum)
        notes = list(group)
        counts["reply_rows"] += len(notes)
        threads = [classify(c, frames) for c in eligible_cases(VENUE, notes, counts, include_silent=True)]
        threads = [thread for thread in threads if thread is not None]
        all_threads.extend(threads)
        if not threads:
            continue
        paper = metadata.get(forum, {})
        decision = paper.get("decision")
        decisions[str(decision)] += 1
        ratings = [n["rating"] for n in notes if n["kind"] == "review" and isinstance(n["rating"], int)]
        if (decision not in ACCEPTED and decision != "reject") or len(ratings) < 3 or not paper.get("primary_area_canonical"):
            continue
        directions = set().union(*(t.directions for t in threads))
        up = bool(UP_TYPES & directions)
        papers.append({
            "up": up,
            "raise_tier": COMPLETED if COMPLETED in directions else ANNOUNCED if up else None,
            "only_same": directions == {"same"},
            "discussed": any(t.reply_at is not None for t in threads),
            "accepted": decision in ACCEPTED,
            "mean": Fraction(sum(ratings), len(ratings)),
            "area": paper["primary_area_canonical"],
        })
    timing = {}
    categorized = set()
    for name, start, end in PERIODS:
        bucket = [t for t in all_threads if start <= t.date <= end]
        categorized.update(t.key for t in bucket)
        timing[name] = thread_results(bucket)
    timing["outside"] = thread_results([t for t in all_threads if t.key not in categorized])
    sample = sample_audit(frames)
    output = {
        "revision": REVISION,
        "venue": VENUE,
        "input_review_bytes": byte_size,
        "input_review_verified_sha256": digest,
        "input_papers": len(metadata),
        "all_official_reviews": counts["review"],
        "all_reply_records": counts["reply_rows"],
        "author_replied_threads": counts["author_replied"],
        "missing_author_time": counts["author_replied"] - len(all_threads),
        "follow_up": thread_results(all_threads),
        "by_first_author_post_utc": timing,
        "first_reminder": reminder_results(all_threads),
        "initial_score": score_results(all_threads),
        "message_audit": audit_results(frames, sample, args.audit_csv),
        "acceptance": {
            "decision_counts_for_papers_with_author_replies": dict(decisions),
            "eligible_papers": len(papers),
            "up_vs_explicit_same": acceptance_results(papers, wide=False),
            "up_vs_discussed_without_up": acceptance_results(papers, wide=True),
            "completed_vs_explicit_same": acceptance_results(papers, wide=False, tier=COMPLETED),
            "announced_only_vs_explicit_same": acceptance_results(papers, wide=False, tier=ANNOUNCED),
        },
    }
    if args.private_sample:
        write_json(args.private_sample, sample)
    write_json(args.output, output)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--audit-csv", type=Path, help="use the published de-identified audit judgments")
    parser.add_argument("--private-sample", type=Path, help="write sampled message text outside public artifacts")
    run(parser.parse_args())
