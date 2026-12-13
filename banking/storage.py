import psycopg
def persist(dsn,run_id,bank):
    with psycopg.connect(dsn) as c:
        c.execute("SELECT pg_advisory_xact_lock(728193)")
        c.execute("CREATE TABLE IF NOT EXISTS demo_journal (run_id text, payment text, phase text, account text, debit bigint, credit bigint, PRIMARY KEY(run_id,payment,phase,account), CHECK(debit>=0 AND credit>=0 AND ((debit=0)<>(credit=0))))")
        for row in bank.journal:
            c.execute("INSERT INTO demo_journal VALUES (%s,%s,%s,%s,%s,%s) ON CONFLICT DO NOTHING",(run_id,*row))
        return c.execute("SELECT payment,phase,sum(debit),sum(credit) FROM demo_journal WHERE run_id=%s GROUP BY payment,phase ORDER BY payment,phase",(run_id,)).fetchall()
