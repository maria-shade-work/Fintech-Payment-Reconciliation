import unittest, tempfile, sqlite3
from pathlib import Path
from pipeline import run
class PipelineTest(unittest.TestCase):
    def test_batch_and_rerun(self):
        with tempfile.TemporaryDirectory() as tmp:
            db=Path(tmp)/'test.db'; export=Path(tmp)/'exports'
            self.assertEqual(run('data/sample.ndjson',db,export),(4,1))
            self.assertEqual(run('data/sample.ndjson',db,export),(4,1))
            with sqlite3.connect(db) as con:
                self.assertEqual(con.execute('SELECT COUNT(*) FROM runs').fetchone()[0],1)
                self.assertEqual(con.execute('SELECT COUNT(*) FROM quarantine').fetchone()[0],1)
                for sql, expected in [('SELECT difference_cents FROM reconciliation WHERE payment="p1"', 1000), ('SELECT high_value_count FROM daily_risk', 1)]:
                    self.assertEqual(con.execute(sql).fetchone()[0],expected)
            self.assertTrue(list(export.glob('*.csv')))
