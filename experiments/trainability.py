"""Extract only paired, unrestricted leg press visits. Local output only."""
from pathlib import Path
import sys

from experiments.people import fetch, sheet, write


def pairs(rows):
    visits = []
    for name, start in (("LOW LOAD", 6), ("HIGH LOAD", 22)):
        if rows[start - 3][0] != name or rows[start - 2][2:6] != [
            "Pre", "5 min", "45 min", "24 hour"
        ]:
            raise ValueError("Check MVC headers")
        people = {}
        for row in rows[start - 1:start + 11]:
            person, before, after = row[1], row[2], row[5]
            if person is None or person in people:
                raise ValueError("Check MVC participant IDs")
            if before and before > 0 and after is not None:
                people[person] = (before, after)
        visits.append(people)
    for i, person in enumerate(sorted(visits[0].keys() & visits[1].keys())):
        for label, visit in zip(("low", "high"), visits, strict=True):
            yield [i, label, *visit[person]]


if __name__ == "__main__":
    folder = Path(sys.argv[1])
    fetch(folder, "docs/trainability")
    write(folder / "visits.csv", ["person", "arm", "before", "now"],
          list(pairs(sheet(folder / "leg.xlsx", "MVC"))))
