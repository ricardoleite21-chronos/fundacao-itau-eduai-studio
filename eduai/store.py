"""Persistência SQLite local, revisão humana auditável e exportação."""
from contextlib import contextmanager
from datetime import datetime, timezone
import json
from pathlib import Path
import sqlite3
from uuid import uuid4
from .domain import CHECKS, clean
from .planning import render_markdown

def utc():
    return datetime.now(timezone.utc).isoformat(timespec="seconds")

class Store:
    def __init__(self, path):
        self.path = Path(path)
        self.path.parent.mkdir(parents=True, exist_ok=True)
        with self.connection() as con:
            con.executescript("""
            CREATE TABLE IF NOT EXISTS plans(
              id TEXT PRIMARY KEY, created_at TEXT NOT NULL, status TEXT NOT NULL
              CHECK(status IN ('draft','reviewed')), payload TEXT NOT NULL,
              reviewed_at TEXT, checks TEXT, review_note TEXT);
            CREATE TABLE IF NOT EXISTS audit(
              id INTEGER PRIMARY KEY, plan_id TEXT NOT NULL REFERENCES plans(id),
              event TEXT NOT NULL, ts TEXT NOT NULL);
            """)

    @contextmanager
    def connection(self):
        con = sqlite3.connect(self.path, timeout=10)
        con.row_factory = sqlite3.Row
        con.execute("PRAGMA foreign_keys=ON")
        try:
            with con:
                yield con
        finally:
            con.close()

    def create(self, plan):
        pid = uuid4().hex[:12]
        with self.connection() as con:
            con.execute("INSERT INTO plans(id, created_at, status, payload) VALUES (?, ?, 'draft', ?)",
                        (pid, utc(), json.dumps(plan, ensure_ascii=False)))
            con.execute("INSERT INTO audit(plan_id,event,ts) VALUES (?,'created',?)",(pid,utc()))
        return pid

    def get(self, pid):
        with self.connection() as con:
            row = con.execute("SELECT * FROM plans WHERE id=?", (pid,)).fetchone()
        if row is None:
            raise KeyError("Plano não encontrado.")
        d = dict(row)
        d["plan"] = json.loads(d.pop("payload"))
        d["checks"] = json.loads(d["checks"]) if d["checks"] else {}
        return d

    def list(self):
        with self.connection() as con:
            rows = con.execute("SELECT id,created_at,status,payload FROM plans ORDER BY created_at DESC, id").fetchall()
        result = []
        for row in rows:
            plan = json.loads(row["payload"])
            result.append({"id":row["id"], "date":row["created_at"], "status":row["status"],
                           "topic":plan["brief"]["topic"], "level":plan["brief"]["level"],
                           "engine":plan["engine"], "minutes":plan["brief"]["minutes"],
                           "adaptations":len(plan["adaptation_actions"])})
        return result

    def revise(self, pid, tasks):
        if len(tasks) != 3:
            raise ValueError("Informe as três etapas.")
        tasks = [clean(task, "Etapa", 650, 10) for task in tasks]
        with self.connection() as con:
            row = con.execute("SELECT payload,status FROM plans WHERE id=?", (pid,)).fetchone()
            if row is None or row["status"] != "draft":
                raise ValueError("Somente rascunhos podem ser editados.")
            plan = json.loads(row["payload"])
            for stage, task in zip(plan["stages"], tasks):
                stage["task"] = task
            con.execute("UPDATE plans SET payload=? WHERE id=?",
                        (json.dumps(plan,ensure_ascii=False),pid))
            con.execute("INSERT INTO audit(plan_id,event,ts) VALUES (?,'edited',?)",(pid,utc()))

    def review(self,pid,checks,note):
        if set(checks) != set(CHECKS) or not all(value is True for value in checks.values()):
            raise ValueError("Todos os critérios precisam ser confirmados pelo docente.")
        note = clean(note,"Registro de revisão",500,10)
        with self.connection() as con:
            updated = con.execute("UPDATE plans SET status='reviewed',reviewed_at=?,checks=?,review_note=? WHERE id=? AND status='draft'",
                                  (utc(),json.dumps(checks),note,pid))
            if updated.rowcount != 1:
                raise ValueError("Plano inexistente ou já revisado.")
            con.execute("INSERT INTO audit(plan_id,event,ts) VALUES (?,'human_review',?)",(pid,utc()))

    def audit(self,pid):
        with self.connection() as con:
            return [dict(r) for r in con.execute("SELECT event,ts FROM audit WHERE plan_id=? ORDER BY id",(pid,))]

    def export(self,pid):
        row = self.get(pid)
        out = render_markdown(row["plan"], row["status"])
        if row["status"] == "reviewed":
            out += f"\n**Registro da revisão:** {row['review_note']}\n**Data UTC:** {row['reviewed_at']}\n"
        return out
