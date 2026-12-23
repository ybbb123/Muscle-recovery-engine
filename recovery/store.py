"""Local transactional replay store. Caller supplies trusted receipt times for offline replay."""

import sqlite3
from contextlib import closing

from .engine import score
from .records import (
    Revision,
    Scope,
    canonical,
    corrected_history,
    instant,
    loads,
    project,
    require,
)


class Store:
    def __init__(self, path=":memory:"):
        self.db = sqlite3.connect(path)
        self.db.executescript("""
            PRAGMA secure_delete=ON;
            CREATE TABLE IF NOT EXISTS partitions (
                key TEXT PRIMARY KEY, epoch INTEGER NOT NULL, watermark TEXT, dirty TEXT
            );
            CREATE TABLE IF NOT EXISTS revisions (
                key TEXT, id TEXT, rev INTEGER, raw TEXT NOT NULL, PRIMARY KEY(key,id,rev)
            );
        """)

    def close(self):
        self.db.close()

    def _check(self, scope):
        key = canonical([scope.domain, scope.partition])
        row = self.db.execute(
            "SELECT epoch FROM partitions WHERE key=?", (key,)
        ).fetchone()
        require(scope.epoch == (row[0] if row else 0), "expired partition")
        return key

    def append(self, scope, batch, *, evaluate=None):
        parsed = [Revision.parse(obj) for obj in batch]
        require(all(r.scope == scope for r in parsed), "partition violation")
        with self.db as db:
            db.execute("BEGIN IMMEDIATE")
            key = self._check(scope)
            db.execute(
                "INSERT OR IGNORE INTO partitions(key,epoch) VALUES (?,?)",
                (key, scope.epoch),
            )
            added = 0
            for r in parsed:
                row = db.execute(
                    "SELECT raw FROM revisions WHERE key=? AND id=? AND rev=?",
                    (key, r.id, r.revision),
                ).fetchone()
                if row:
                    require(row[0] == r.raw, "conflicting revision")
                    continue
                prior = db.execute(
                    "SELECT raw FROM revisions WHERE key=? AND id=?", (key, r.id)
                )
                times = [
                    old.session.start
                    for (raw,) in prior
                    if (old := Revision.parse(loads(raw))).session
                ]
                if r.session:
                    times.append(r.session.start)
                first = min(times, default=r.available).isoformat()
                stamp = r.available.isoformat()
                db.execute(
                    "INSERT INTO revisions VALUES(?,?,?,?)",
                    (key, r.id, r.revision, r.raw),
                )
                db.execute(
                    """UPDATE partitions SET watermark=max(coalesce(watermark,?),?),
                              dirty=min(coalesce(dirty,?),?) WHERE key=?""",
                    (stamp, stamp, first, first, key),
                )
                added += 1
            mark, dirty = db.execute(
                "SELECT watermark,dirty FROM partitions WHERE key=?", (key,)
            ).fetchone()
            receipt = {"added": added, "watermark": mark, "replay_from": dirty}
            if evaluate is not None:
                return evaluate(receipt, self._records(key))
            return receipt

    def _records(self, key):
        with closing(
            self.db.execute("SELECT raw FROM revisions WHERE key=?", (key,))
        ) as cursor:
            return [Revision.parse(loads(raw)) for (raw,) in cursor]

    def snapshot(self, scope, as_of, available_by=None):
        with self.db as db:
            db.execute("BEGIN")
            key = self._check(scope)
            return project(scope, self._records(key), as_of, available_by)

    def review(self, issue, known_at):
        """Flag corrections or backfills without mutating or reissuing a forecast."""
        data = issue.data
        scope = Scope.parse(data["scope"])
        at = instant(data["issued_at"])
        require(known_at >= at, "review predates issue")
        with self.db as db:
            db.execute("BEGIN")
            records = self._records(self._check(scope))
            original = project(scope, records, at, instant(data["available_by"]))
            current = corrected_history(scope, records, at, known_at)
            return {
                "id": data["id"],
                "stale": original.fingerprint != data["snapshot"]
                or current != original.sessions,
            }

    def observe(self, issues, observation):
        """Lock loss records against the prior history before accepting a new session."""
        require(bool(issues), "empty issue batch")
        r = Revision.parse(observation)
        losses = [score(issue, observation) for issue in issues]

        def check(receipt, records):
            require(receipt["added"] == 1, "already received")
            require(
                sum(row.id == r.id for row in records) == 1, "observation ID reused"
            )
            for issue in issues:
                data = issue.data
                snap = project(
                    r.scope,
                    records,
                    instant(data["issued_at"]),
                    instant(data["available_by"]),
                )
                require(snap.fingerprint == data["snapshot"], "unreproducible issue")
            return {"receipt": receipt, "scores": losses}

        return self.append(r.scope, [observation], evaluate=check)

    def erase(self, scope):
        with self.db as db:
            db.execute("BEGIN IMMEDIATE")
            key = self._check(scope)
            count = db.execute("DELETE FROM revisions WHERE key=?", (key,)).rowcount
            db.execute(
                "INSERT OR REPLACE INTO partitions(key,epoch) VALUES (?,?)",
                (key, scope.epoch + 1),
            )
            return {"deleted": count, "next_epoch": scope.epoch + 1}
