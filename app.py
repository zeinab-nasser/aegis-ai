import json
import logging
import os
from datetime import datetime, timezone

import psycopg
from fastapi import FastAPI, HTTPException

DATABASE_URL = os.environ["DATABASE_URL"]


class JsonFormatter(logging.Formatter):
    # One JSON object per log line, so the agent can parse it easily
    def format(self, record):
        return json.dumps({
            "time": datetime.now(timezone.utc).isoformat(),
            "level": record.levelname,
            "service": "orders-api",
            "message": record.getMessage(),
        }, ensure_ascii=False)


handler = logging.StreamHandler()
handler.setFormatter(JsonFormatter())
log = logging.getLogger("orders-api")
log.addHandler(handler)
log.setLevel(logging.INFO)

app = FastAPI(title="Orders API")


def query(sql):
    try:
        with psycopg.connect(DATABASE_URL, connect_timeout=3) as conn:
            return conn.execute(sql).fetchall()
    except psycopg.Error as error:
        log.error(f"database_error: {type(error).__name__}: {error}")
        raise HTTPException(status_code=503, detail="database unavailable")


@app.get("/health")
def health():
    query("SELECT 1 FROM orders LIMIT 1")
    return {"status": "ok"}


@app.get("/orders")
def orders():
    rows = query("SELECT id, item FROM orders ORDER BY id")
    log.info(f"orders_listed: count={len(rows)}")
    return [{"id": r[0], "item": r[1]} for r in rows]


@app.get("/count")
def count():
    rows = query("SELECT id FROM orders")
    return {"count": len(rows)}
