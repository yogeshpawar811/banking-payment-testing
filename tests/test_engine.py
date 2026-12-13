import os
from datetime import date,timedelta
from concurrent.futures import ThreadPoolExecutor
from uuid import uuid4
import pytest
from banking.engine import Bank,RuleError,LIMITS
from banking.messages import TYPES,generate,validate
from banking.storage import persist
TODAY=date(2026,12,14)
def setup(s,d,a):
    b=Bank(100000)
    b.mandate("M")
    p=b.initiate("P",s,d,a,mandate="M" if s=="BACS_DEBIT" else None)
    if s=="CHAPS": b.approve("P","checker","checker")
    b.submit("P")
    return b,p
CASES=[(s,d,a) for s in LIMITS for d in ("IN","OUT") if not(s=="BACS_DEBIT" and d=="IN") for a in (1,100,500,10000,100000)]
@pytest.mark.parametrize("s,d,a",CASES)
def test_settlement(s,d,a):
    b,p=setup(s,d,a)
    b.settle("P",p.due)
    assert b.balance==100000+(a if d=="IN" else -a)
    assert sum(x[3] for x in b.journal)==sum(x[4] for x in b.journal)==a
    assert b.reconcile({"P":a})=={"missing":[],"unexpected":[],"mismatch":[]}
@pytest.mark.parametrize("s,d,a",CASES)
def test_return(s,d,a):
    b,p=setup(s,d,a)
    b.settle("P",p.due)
    b.returned("P");b.returned("P")
    assert b.balance==100000 and len(b.journal)==4
@pytest.mark.parametrize("s",list(LIMITS))
@pytest.mark.parametrize("a",[0,-1,True,1.5,"100",None])
def test_invalid_amount(s,a):
    b=Bank()
    with pytest.raises(RuleError): b.initiate("P",s,"OUT",a)
    assert not b.journal and not b.payments
@pytest.mark.parametrize("s",list(LIMITS))
def test_limit(s):
    with pytest.raises(RuleError): Bank().initiate("P",s,"OUT",LIMITS[s]+1)
@pytest.mark.parametrize("kind",sorted(TYPES))
@pytest.mark.parametrize("amount",[1,500,100000])
def test_message(kind,amount):
    assert validate(generate(kind,"REF",amount))==(kind,"REF",amount)
@pytest.mark.parametrize("xml",["<x/>","<!DOCTYPE x><x/>","<","<SyntheticMessage/>",generate("pacs.008","R",1).replace("GBP","USD"),generate("pacs.008","R",1).replace(">1<",">0<")])
def test_bad_xml(xml):
    with pytest.raises(RuleError): validate(xml)
@pytest.mark.parametrize("checker,role",[("maker","checker"),("other","maker"),("","checker")])
def test_approval(checker,role):
    b=Bank();b.initiate("P","CHAPS","OUT",1)
    with pytest.raises(RuleError): b.approve("P",checker,role)
    with pytest.raises(RuleError): b.submit("P")
@pytest.mark.parametrize("s",["BACS_CREDIT","BACS_DEBIT"])
@pytest.mark.parametrize("day",[date(2026,12,14),date(2026,12,17),date(2026,12,18)])
def test_batch(s,day):
    b=Bank();b.mandate("M")
    p=b.initiate("P",s,"OUT",1,mandate="M",today=day);b.submit("P")
    assert p.due.weekday()<5
    with pytest.raises(RuleError): b.settle("P",p.due-timedelta(days=1))
    b.settle("P",p.due)
@pytest.mark.parametrize("amount",[1,500,100000])
def test_cancelled_mandate(amount):
    b,p=setup("BACS_DEBIT","OUT",amount);b.cancel("M")
    with pytest.raises(RuleError): b.settle("P",p.due)
    assert b.balance==100000
@pytest.mark.parametrize("amount",[1,500,100000])
def test_replay(amount):
    b,p=setup("FPS","OUT",amount)
    with pytest.raises(RuleError): b.initiate("P","FPS","OUT",amount+1)
    with ThreadPoolExecutor(2) as pool: list(pool.map(lambda _:b.settle("P",TODAY),range(2)))
    assert len(b.journal)==2 and b.balance==100000-amount
@pytest.mark.parametrize("amount",[60000,90000,100000])
def test_concurrency(amount):
    b=Bank()
    for ref in ("A","B"): b.initiate(ref,"FPS","OUT",amount);b.submit(ref)
    def settle(ref):
        try: b.settle(ref,TODAY);return True
        except RuleError:return False
    with ThreadPoolExecutor(2) as pool: assert sorted(pool.map(settle,("A","B")))==[False,True]
    assert b.balance==100000-amount
@pytest.mark.parametrize("external,field",[({},"missing"),({"P":2},"mismatch"),({"P":1,"X":1},"unexpected")])
def test_reconciliation(external,field):
    b,p=setup("FPS","OUT",1);b.settle("P",TODAY)
    assert b.reconcile(external)[field]
@pytest.mark.parametrize("amount",[1,500,100000])
def test_postgres(amount):
    dsn=os.getenv("DATABASE_URL")
    if not dsn: pytest.skip("PostgreSQL not configured")
    b,p=setup("FPS","OUT",amount);b.settle("P",TODAY);b.returned("P")
    key=uuid4().hex
    rows=persist(dsn,key,b)
    assert len(rows)==2 and all(r[2]==r[3]==amount for r in rows)
    assert persist(dsn,key,b)==rows

@pytest.mark.parametrize("scheme",["FPS","CHAPS","BACS_CREDIT","BACS_DEBIT","INTERNAL"])
def test_reject(scheme):
    b=Bank();b.mandate("M")
    p=b.initiate("P",scheme,"OUT",100,mandate="M")
    b.reject("P")
    assert p.status=="REJECTED"
    with pytest.raises(RuleError): b.submit("P")
    assert b.balance==100000 and not b.journal
@pytest.mark.parametrize("scheme",["FPS","CHAPS","BACS_CREDIT","BACS_DEBIT","INTERNAL"])
def test_statement(scheme):
    b,p=setup(scheme,"OUT",500)
    b.settle("P",p.due)
    st=b.statement()
    assert st["opening"]==100000 and st["closing"]==99500
    assert len(st["entries"])==1 and st["entries"][0][3:]==(500,0)
def test_duplicate_mandate():
    b=Bank();b.mandate("M")
    with pytest.raises(RuleError): b.mandate("M")
def test_unknown_mandate():
    with pytest.raises(RuleError): Bank().initiate("P","BACS_DEBIT","OUT",100,mandate="missing")
