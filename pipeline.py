import argparse, csv, hashlib, json, sqlite3
from pathlib import Path
from domain import SCHEMA, VIEWS, load

def run(source, db, exports):
    raw=Path(source).read_bytes()
    digest=hashlib.sha256(raw).hexdigest()
    with sqlite3.connect(db) as con:
        con.execute('PRAGMA foreign_keys=ON')
        con.executescript(SCHEMA + """
        CREATE TABLE IF NOT EXISTS runs(digest TEXT PRIMARY KEY, accepted INTEGER, rejected INTEGER);
        CREATE TABLE IF NOT EXISTS quarantine(digest TEXT, line INTEGER, payload TEXT, reason TEXT, PRIMARY KEY(digest,line));
        """)
        con.execute('BEGIN IMMEDIATE')
        prior=con.execute('SELECT accepted,rejected FROM runs WHERE digest=?',(digest,)).fetchone()
        if prior is None:
            good=bad=0
            for i,line in enumerate(raw.decode('utf-8').splitlines(),1):
                con.execute('SAVEPOINT item')
                try:
                    load(con,json.loads(line))
                except (ValueError,KeyError,TypeError,AttributeError,sqlite3.IntegrityError) as exc:
                    con.execute('ROLLBACK TO item')
                    con.execute('INSERT INTO quarantine VALUES(?,?,?,?)',(digest,i,line,str(exc)))
                    bad+=1
                else:
                    good+=1
                finally:
                    con.execute('RELEASE item')
            con.execute('INSERT INTO runs VALUES(?,?,?)',(digest,good,bad))
        else:
            good,bad=prior
        con.commit()
        target=Path(exports); target.mkdir(parents=True,exist_ok=True)
        for view in VIEWS:
            cur=con.execute('SELECT * FROM '+view)
            with (target/(view+'.csv')).open('w',newline='') as f:
                writer=csv.writer(f); writer.writerow([x[0] for x in cur.description]); writer.writerows(cur)
    return good,bad

if __name__=='__main__':
    p=argparse.ArgumentParser(); p.add_argument('--source',default='data/sample.ndjson'); p.add_argument('--db',default='warehouse.db'); p.add_argument('--exports',default='exports'); a=p.parse_args()
    print('accepted, rejected:',run(a.source,a.db,a.exports))
