import os
from uuid import uuid4
import pytest
from banking.durable import Store
from banking.auth import issue,identity
from banking.engine import RuleError
@pytest.fixture
def store():
    if not os.getenv("DATABASE_URL"): pytest.skip("database required")
    s=Store(os.environ["DATABASE_URL"]);key=uuid4().hex;s.create(key)
    return s,key
@pytest.mark.parametrize("amount",[1,500,100000])
def test_restart_timeout_return(store,amount):
    s,k=store;s.initiate(k,"P",amount,"maker");s.approve(k,"P","checker","checker")
    with pytest.raises(TimeoutError): s.settle(k,"P",timeout=True)
    s=Store(s.dsn);s.settle(k,"P")
    assert s.read(k)["accounts"]=={"A":100000-amount,"B":amount}
    s.returned(k,"P");s.returned(k,"P")
    state=s.read(k)
    assert state["accounts"]=={"A":100000,"B":0} and len(state["journal"])==4
    assert s.reconcile(k,[("P","SETTLE",amount),("P","RETURN",amount)])==dict(missing=[],unexpected=[],mismatch=[],duplicates=[])
@pytest.mark.parametrize("limit",[1,500,100000])
def test_amend(store,limit):
    s,k=store;s.mandate(k,"M",1);s.mandate(k,"M",limit)
    assert s.read(k)["mandates"]["M"]=={"limit":limit,"version":2}
@pytest.mark.parametrize("actor",["maker","checker"])
def test_auth(monkeypatch,actor):
    monkeypatch.setenv("JWT_SECRET","synthetic-test-secret-at-least-32-bytes")
    monkeypatch.setenv(actor.upper()+"_PASSWORD","demo-password")
    assert identity(issue(actor,"demo-password"))==(actor,actor)
    with pytest.raises(RuleError): issue(actor,"wrong")
    with pytest.raises(RuleError): identity("invalid")

@pytest.mark.parametrize("actor,role",[("maker","checker"),("other","maker")])
def test_forbidden(store,actor,role):
    s,k=store;s.initiate(k,"P",500,"maker")
    with pytest.raises(RuleError):s.approve(k,"P",actor,role)
    assert s.read(k)["payments"]["P"]["status"]=="PENDING"
def test_return_discrepancies(store):
    s,k=store;s.initiate(k,"P",500,"maker");s.approve(k,"P","checker","checker");s.settle(k,"P");s.returned(k,"P")
    r=s.reconcile(k,[("P","SETTLE",500),("P","SETTLE",400),("X","RETURN",1)])
    assert r==dict(missing=[("P","RETURN")],unexpected=[("X","RETURN")],mismatch=[("P","SETTLE")],duplicates=[("P","SETTLE")])
