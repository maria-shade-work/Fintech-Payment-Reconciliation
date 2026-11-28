from datetime import datetime, timezone

def stamp(value):
    d=datetime.fromisoformat(value.replace('Z','+00:00'))
    if d.tzinfo is None: raise ValueError('timezone required')
    return d.astimezone(timezone.utc).isoformat(timespec='seconds')

def integer(x):
    if type(x) is not int or x < 0: raise ValueError('expected nonnegative integer')
    return x

def key(x):
    if not isinstance(x,str) or not x.strip(): raise ValueError('nonempty key required')
    return x

SCHEMA="""
CREATE TABLE IF NOT EXISTS ledger(id TEXT PRIMARY KEY, payment TEXT NOT NULL, kind TEXT CHECK(kind IN ('payment','settlement')), cents INTEGER NOT NULL, ts TEXT NOT NULL);
CREATE VIEW IF NOT EXISTS reconciliation AS
SELECT payment, SUM(CASE WHEN kind='payment' THEN cents ELSE 0 END) AS charged_cents,
SUM(CASE WHEN kind='settlement' THEN cents ELSE 0 END) AS settled_cents,
SUM(CASE WHEN kind='payment' THEN cents ELSE -cents END) AS difference_cents
FROM ledger GROUP BY payment;
CREATE VIEW IF NOT EXISTS daily_risk AS SELECT substr(ts,1,10) AS day, COUNT(*) AS payments,
SUM(cents) AS gross_cents, SUM(cents>=100000) AS high_value_count FROM ledger WHERE kind='payment' GROUP BY 1;
"""
VIEWS=['reconciliation','daily_risk']
def load(con,r):
    vals=(key(r['id']),key(r['payment']),r['kind'],integer(r['cents']),stamp(r['ts']))
    old=con.execute('SELECT * FROM ledger WHERE id=?',(vals[0],)).fetchone()
    if old is not None:
        if old!=vals: raise ValueError('conflicting event ID')
        return
    con.execute('INSERT INTO ledger VALUES(?,?,?,?,?)',vals)
