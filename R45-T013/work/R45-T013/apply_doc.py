#!/usr/bin/env python3
"""Insert the documentation example above `void addWeight` (idempotent). Run from repo root."""
import pathlib, sys
p = pathlib.Path("src/main/java/com/thealgorithms/scheduling/FairShareScheduling.java")
s = p.read_text().splitlines(keepends=True)
if any("Representative result" in l for l in s):
    print("already documented"); sys.exit(0)
for i, l in enumerate(s):
    if "void addWeight" in l:
        ind = l[:len(l) - len(l.lstrip())]
        doc = [f"{ind}/**\n",
               f"{ind} * Adds {{@code weight}} to this user's accumulated weight; nothing else is modified.\n",
               f"{ind} *\n",
               f"{ind} * <p>Representative result: a new user has totalWeight 0; after {{@code addWeight(3)}} and\n",
               f"{ind} * {{@code addWeight(4)}} the totalWeight is 7 (allocatedResources stays 0 until\n",
               f"{ind} * resources are allocated).\n",
               f"{ind} *\n",
               f"{ind} * @param weight the weight to add\n",
               f"{ind} */\n"]
        s[i:i] = doc
        p.write_text("".join(s)); print("documented at line", i + 1); sys.exit(0)
sys.exit("void addWeight not found - check the source file")
