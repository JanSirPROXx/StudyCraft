"""python3 -I topics/_drop.py <module.py> <substr>... : removes 2-line question/answer entries whose question line contains a substring."""
import sys
p, subs = sys.argv[1], sys.argv[2:]
L = open(p, encoding="utf-8").read().split("\n"); o = []; i = 0; n = 0
while i < len(L):
    if L[i].startswith('        ("') and any(s in L[i] for s in subs):
        n += 1; i += 2; continue
    o.append(L[i]); i += 1
open(p, "w", encoding="utf-8").write("\n".join(o)); print("removed", n)
