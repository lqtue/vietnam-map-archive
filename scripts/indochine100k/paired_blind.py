"""Paired counts between two readers on the same crops, from two false_accept.py DUMP files.

python3 paired_blind.py <a.json> <b.json>
"""
import json
import sys

a, b = (json.load(open(f)) for f in sys.argv[1:3])
assert a.keys() == b.keys()
both = lambda x, y: sum(a[c]["outcome"] == x and b[c]["outcome"] == y for c in a)
print(f"correct by A only {both('correct', 'missed') + both('correct', 'false accept')}, "
      f"by B only {both('missed', 'correct') + both('false accept', 'correct')}, by both {both('correct', 'correct')}")
print("false accept by A only", [a[c]["i"] for c in a if a[c]["outcome"] == "false accept" != b[c]["outcome"]],
      "by B only", [b[c]["i"] for c in a if b[c]["outcome"] == "false accept" != a[c]["outcome"]],
      "by both", [a[c]["i"] for c in a if a[c]["outcome"] == "false accept" == b[c]["outcome"]])
