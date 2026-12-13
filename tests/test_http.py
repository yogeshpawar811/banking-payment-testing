import os
from uuid import uuid4
import pytest
from fastapi.testclient import TestClient
from app import app

@pytest.fixture
def client(monkeypatch):
    monkeypatch.setenv("JWT_SECRET","synthetic-test-secret-at-least-32-bytes")
    monkeypatch.setenv("MAKER_PASSWORD","maker-test")
    monkeypatch.setenv("CHECKER_PASSWORD","checker-test")
    monkeypatch.setenv("BANK_INSTANCE",uuid4().hex)
    return TestClient(app)

def auth(client,actor):
    r=client.post("/token",json={"actor":actor,"password":actor+"-test"})
    assert r.status_code==200
    return {"Authorization":"Bearer "+r.json()["token"]}

@pytest.mark.parametrize("actor,password",[("maker","wrong"),("checker","wrong"),("unknown","wrong")])
def test_bad_login(client,actor,password):
    assert client.post("/token",json={"actor":actor,"password":password}).status_code==401

@pytest.mark.parametrize("header",["","Bearer invalid","Basic invalid"])
def test_protected(client,header):
    assert client.get("/operations",headers={"Authorization":header}).status_code==401

def test_roles(client):
    maker=auth(client,"maker");checker=auth(client,"checker")
    assert client.get("/operations",headers=maker).status_code==403
    assert client.post("/transfers",headers=checker,json={"ref":"P","amount":1}).status_code==403
    assert client.post("/transfers/P/approve",headers=maker).status_code==403

@pytest.mark.parametrize("amount",[True,1.5,"100"])
def test_strict_amount(client,amount):
    assert client.post("/transfers",headers=auth(client,"maker"),json={"ref":"P","amount":amount}).status_code==422

def test_http_lifecycle(client):
    if not os.getenv("DATABASE_URL"):pytest.skip("database required")
    maker=auth(client,"maker");checker=auth(client,"checker")
    assert client.post("/transfers",headers=maker,json={"ref":"P","amount":500}).status_code==200
    assert client.post("/transfers/P/settle",headers=checker).status_code==409
    assert client.post("/transfers/P/approve",headers=checker).status_code==200
    for _ in range(2):assert client.post("/transfers/P/settle",headers=checker).status_code==200
    state=client.get("/operations",headers=checker).json()
    assert state["accounts"]=={"A":99500,"B":500}
    assert len(state["journal"])==2

def test_dashboard(client):
    r=client.get("/dashboard")
    assert r.status_code==200 and "text/html" in r.headers["content-type"]
    for marker in ("Sign in","Initiate","Approve","Settle","Refresh ledger","/token","/operations"):
        assert marker in r.text
    assert "maker-test" not in r.text and "checker-test" not in r.text

def test_public_demo(client):
    assert client.get("/demo").json()["statement"]["closing"]==95000
