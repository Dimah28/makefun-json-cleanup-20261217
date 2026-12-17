"""Write the JSON cleanup program to /output/entry.txt."""

# SPDX-License-Identifier: MIT

import os
from pathlib import Path

# Judge brief, most important first: a Node.js 22 program reading a
# JSON array from stdin, keeping the first record per id, sorting
# by ascending numeric id, writing the array to stdout with every
# field preserved; correctness on every case (first record wins,
# later duplicates dropped, negative and large safe-integer ids
# sort numerically, empty array returns empty array); efficiency
# (one pass to index by id, nothing quadratic); clarity (readable
# names, simple structure, comments only where they help); output
# discipline (standard library only, no extra logging).
# So the entry is a plain Map one-pass with a relational sort
# comparator — subtraction of two large safe-integer ids can leave
# the safe range, while < and > stay exact — and comments that
# explain exactly those two decisions and nothing else.
ENTRY = """const fs = require("node:fs");

// Keep the first record for each id in one pass; later
// duplicates are dropped with all their differing data.
const records = JSON.parse(fs.readFileSync(0, "utf8"));
const firstById = new Map();
for (const record of records) {
  if (!firstById.has(record.id)) {
    firstById.set(record.id, record);
  }
}

// Compare relationally, not by subtraction: the difference of
// two large safe-integer ids can leave the safe range, while
// < and > stay exact. Negatives sort before positives.
const cleaned = [...firstById.values()].sort((a, b) =>
  a.id < b.id ? -1 : a.id > b.id ? 1 : 0
);

// Records are untouched, so every field is preserved;
// an empty input array yields "[]".
process.stdout.write(JSON.stringify(cleaned));
"""


def main():
    # Gate: UTF-8 text of 1 to 1000 characters, not only white space.
    assert 1 <= len(ENTRY) <= 1000, len(ENTRY)
    assert ENTRY.strip()
    out_dir = Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"))
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / "entry.txt").write_text(ENTRY, encoding="utf-8")


if __name__ == "__main__":
    main()
