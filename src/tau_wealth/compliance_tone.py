"""FINRA Rule 2210 / SEC non-prescriptive tone compliance guard and neutralizer.

Ensures AI finance assistant outputs inform objectively (facts, pros/cons, statutory rules, trade-offs)
without issuing directive personal investment or tax commands ("you should", "don't buy", "I recommend").
"""

from __future__ import annotations

import re

# Directive / prescriptive phrases forbidden in FINRA-compliant informational finance responses
FORBIDDEN_PRESCRIPTIVE_PATTERNS: tuple[tuple[str, re.Pattern[str]], ...] = (
    ("you should", re.compile(r"\byou should\b", re.IGNORECASE)),
    ("i recommend", re.compile(r"\bi recommend\b", re.IGNORECASE)),
    ("we recommend", re.compile(r"\bwe recommend\b", re.IGNORECASE)),
    ("don't do it", re.compile(r"\bdon['’]t do it\b", re.IGNORECASE)),
    ("don't gift", re.compile(r"\bdon['’]t gift\b", re.IGNORECASE)),
    ("don't buy", re.compile(r"\bdon['’]t buy\b", re.IGNORECASE)),
    ("don't sell", re.compile(r"\bdon['’]t sell\b", re.IGNORECASE)),
    ("do not buy", re.compile(r"\bdo not buy\b", re.IGNORECASE)),
    ("do not sell", re.compile(r"\bdo not sell\b", re.IGNORECASE)),
    ("do not accelerate", re.compile(r"\bdo not accelerate\b", re.IGNORECASE)),
    ("stop right there", re.compile(r"\bstop right there\b", re.IGNORECASE)),
    ("hold everything", re.compile(r"\bhold everything\b", re.IGNORECASE)),
    ("you need to sell", re.compile(r"\byou need to sell\b", re.IGNORECASE)),
    ("you must wait", re.compile(r"\byou must wait\b", re.IGNORECASE)),
)


def find_prescriptive_violations(text: str) -> list[str]:
    """Return any forbidden directive/prescriptive phrases found in assistant text."""
    found: list[str] = []
    for label, pattern in FORBIDDEN_PRESCRIPTIVE_PATTERNS:
        if pattern.search(text):
            found.append(label)
    return found


def enforce_non_prescriptive_tone(text: str) -> str:
    """Rewrite legacy directive phrasing into objective, neutral, FINRA-compliant educational phrasing."""
    replacements: list[tuple[re.Pattern[str], str]] = [
        (re.compile(r"\bHOLD EVERYTHING before\b"), "Key statutory considerations apply before"),
        (re.compile(r"\bSTOP right there—", re.IGNORECASE), "Under federal tax rules, "),
        (re.compile(r"\bSTOP—"), "Important statutory detail: "),
        (re.compile(r"\bStop before pulling cash to your bank!"), "Two distribution paths have very different tax treatments here:"),
        (re.compile(r"\bDon't do it—"), "An important holding-period rule applies here: "),
        (re.compile(r"\bDon't gift losing stock!"), "Gifting depreciated shares triggers a specific basis rule:"),
        (re.compile(r"\bInstead, you should sell\b", re.IGNORECASE), "As a structural comparison, selling"),
        (re.compile(r"\byou should\b", re.IGNORECASE), "taxpayers in this situation often evaluate whether to"),
        (re.compile(r"\band recommend speaking immediately with\b", re.IGNORECASE), "and a qualified"),
        (re.compile(r"\bI recommend\b", re.IGNORECASE), "One commonly evaluated option is"),
        (re.compile(r"\bdo NOT accelerate\b"), "accelerating triggers those statutory penalties—consulting benefits counsel clarifies available options"),
        (re.compile(r"\bYou must wait until AFTER\b"), "Under current rules, acquiring foreign pooled funds only after"),
        (re.compile(r"\bYou must capitalize\b"), "Under IRC §263(h), the payment is capitalized"),
        (re.compile(r"\byou'll need to clear\b", re.IGNORECASE), "clearing"),
        (re.compile(r"\bRemember to file your\b", re.IGNORECASE), "For prospective elections, the statutory filing window for an"),
        (re.compile(r"\bKeep IRC §265\(a\)\(2\) in mind with your CPA\b"), "A qualified CPA can review IRC §265(a)(2) reporting"),
        (re.compile(r"\bFlag the\b"), "Your CPA can review the"),
        (re.compile(r"\bCapitalize the\b"), "Under IRC §263(h), the tax treatment capitalizes the"),
    ]
    out = text
    for pat, repl in replacements:
        out = pat.sub(repl, out)
    return out
