# Draft notes — json-cleanup-sprint
# The judged text is a Node.js 22 program, so this file only writes it
# to /output/entry.txt; the gate allows 1..1000 characters.
# Task restated: read a JSON array of objects from stdin, keep the
# first record for each id, drop later duplicates even when their
# other fields differ, sort survivors by ascending numeric id, and
# write the resulting JSON array to stdout with every field intact.
# Design: readFileSync(0, 'utf8') reads all of stdin in one
# standard-library call, no chunk bookkeeping or async nesting.
# - A Map keyed by id gives one linear pass; has() before set() is
#   what makes the first record win instead of the last.
# - Records themselves are never rebuilt or copied field by field,
#   so nested objects, arrays, nulls and extra fields pass through
#   exactly as parsed; only the array order changes.
# - Sorting the Map values is the only super-linear step, which is
#   unavoidable for ordered output. The comparator subtracts two
#   booleans instead of the ids: a.id - b.id can overflow past the
#   safe-integer range for large ids, the boolean form cannot.
# - Empty array: the loop never runs and stringify prints [].
# - No logging: stdout carries exactly the JSON array, nothing else.

import os

ENTRY = """// Keep the first record per id, sorted by ascending numeric id.
const { readFileSync } = require('node:fs');

const records = JSON.parse(readFileSync(0, 'utf8') || '[]');

// One pass: the first record seen for an id wins; later
// duplicates are dropped whatever their other fields hold.
const firstById = new Map();
for (const record of records) {
  if (!firstById.has(record.id)) firstById.set(record.id, record);
}

// Compare, don't subtract ids: subtraction can overflow the
// safe-integer range, and string order would misplace negatives.
const cleaned = [...firstById.values()]
  .sort((a, b) => (a.id > b.id) - (a.id < b.id));
process.stdout.write(JSON.stringify(cleaned));
"""


def main() -> None:
    os.makedirs("/output", exist_ok=True)
    with open("/output/entry.txt", "w", encoding="utf-8") as fh:
        fh.write(ENTRY)


if __name__ == "__main__":
    main()
