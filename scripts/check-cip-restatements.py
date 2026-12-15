#!/usr/bin/env python3
"""Fails if a CIP rule restating an api/ doc-comment rule differs from it.

Usage: scripts/check-cip-restatements.py <cip.md>
"""
import glob
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RFC = re.compile(r"\b(MUST|SHOULD|MAY)\b")
CONTRACTIONS = {"isn't": "is not", "it's": "it is", "hasn't": "has not", "doesn't": "does not",
                "can't": "cannot", "don't": "do not", "won't": "will not", "aren't": "are not",
                "they're": "they are", "that's": "that is"}
STOP = set("the a an of to and or in on for is it its as by be at that this with from are not no any "
           "their which can may must should".split())

# Reviewed against the source on 15 Dec: list-form paraphrases, rules for both directions, and CIP-only rules.
APPROVED = [
    "MUST have each request's escrow pay its `custodian` account or an account of its `vaultRegistrar`;",
    "MUST ensure an allocation made for one request settles no other.",
    "A part that would give less than its share of the requester's minimum MUST fail.",
    "After the request's deadline, the requester MUST be able to take the rest back on their own, through "
    "the direction's reclaim choice, `Vault_ReclaimDeposit` or `Vault_ReclaimRedeem`.",
    "A vault MUST NOT strike a request's rate when the request is made.",
    "On a vault implementing `VaultAsyncDeposit`, its `Vault_Deposit`, `Vault_Mint`, `previewDeposit` and "
    "`previewMint` MUST then fail, and its `maxDeposit` and `maxMint` MUST return zero.",
    "A vault that refuses requests below a size MUST set `canton-vault/min-request` to that size, and MUST "
    "refuse a smaller request.",
    "MUST request committed allocations whose `settlementDeadline` is the request's deadline.",
    "SHOULD settle only allocations created by the registry of the instrument each moves, so one a user wrote "
    "can't stand in for a real one;",
    # CIP-only rules, with no source counterpart.
    "A vault MUST set its window so that a request made for its current period fits.",
    "A vault SHOULD queue a direction only on a registry that allows it.",
]


def norm(s):
    s = s.lower().replace("’", "'")
    for a, b in CONTRACTIONS.items():
        s = s.replace(a, b)
    return " ".join(re.findall(r"[a-z0-9_`]+", s))


def words(s):
    return {w for w in norm(s).replace("`", "").split() if w not in STOP and len(w) > 2}


def source_rules():
    files = [f for f in glob.glob(os.path.join(ROOT, "api/canton-*/daml/**/*.daml"), recursive=True)
             if "test-" not in f]
    text = " ".join(re.sub(r"^--\s*[|^]?\s*", "", l.strip())
                    for f in files for l in open(f).read().split("\n") if l.strip().startswith("--"))
    text = re.sub(r"\s+", " ", text)
    return [s for s in re.split(r"(?<=[.;])\s+", text) if RFC.search(s)]


def cip_rules(path):
    doc = open(path).read()
    spec = doc[doc.index("## Specification"):doc.index("## Rationale")]
    spec = re.sub(r"```.*?```", "", spec, flags=re.S)
    out = []
    for line in spec.split("\n"):
        line = line.strip()
        if not line or line.startswith("|") or line.startswith("#"):
            continue
        out += [s.strip() for s in re.split(r"(?<=[.;])\s+", line) if RFC.search(s)]
    return out


def main():
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    src = source_rules()
    joined = " || ".join(norm(s) for s in src)
    approved = {norm(a) for a in APPROVED}
    bad = 0
    for s in cip_rules(sys.argv[1]):
        t = words(s)
        overlap = max(len(t & words(r)) / max(1, len(t)) for r in src)
        if overlap < 0.5:
            continue
        body = norm(re.sub(r"^[-*]\s*(\*\*[^*]+\*\*\s*)?", "", s))
        if body in joined or norm(s) in approved:
            continue
        bad += 1
        print("Differs from the source:", s)
    print(f"{bad} restatement(s) differ from the source." if bad else "Every restatement matches the source.")
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
