from fastapi import FastAPI
from fastapi.responses import HTMLResponse
from banking.engine import Bank
from datetime import date
app=FastAPI(title="Synthetic UK banking simulator")
@app.get("/demo")
def demo():
    b=Bank()
    p=b.initiate("DEMO-1","FPS","OUT",5000)
    b.submit(p.id)
    b.settle(p.id,date(2026,12,14))
    return {"payment":vars(p),"statement":b.statement(),"reconciliation":b.reconcile({p.id:p.amount})}
@app.get("/",response_class=HTMLResponse)
def dashboard():
    return """<!doctype html><html><head><title>Banking simulator</title><style>body{font:18px system-ui;max-width:850px;margin:60px auto;padding:20px;background:#eef2f7}pre{background:white;padding:24px;white-space:pre-wrap}button{padding:12px}</style></head><body><h1>UK banking operations demo</h1><p>Synthetic FPS payment, amounts in pence.</p><button onclick="fetch('/demo').then(r=>r.json()).then(d=>document.querySelector('pre').textContent=JSON.stringify(d,null,2))">Run payment simulation</button><pre>Run the demo to inspect settlement and reconciliation.</pre></body></html>"""

import os
from fastapi import HTTPException, Header
from pydantic import BaseModel
from banking.auth import issue,identity
from banking.durable import Store
from banking.engine import RuleError
class Login(BaseModel):
    actor:str
    password:str
class Transfer(BaseModel):
    ref:str
    amount:int
@app.post("/token")
def token(body:Login):
    try:return {"token":issue(body.actor,body.password)}
    except RuleError:raise HTTPException(401,"Invalid credentials")
def authorized(header,role):
    try:
        if not header.startswith("Bearer "):raise RuleError("missing token")
        actor,actual=identity(header[7:])
    except RuleError:raise HTTPException(401,"Invalid token")
    if actual!=role:raise HTTPException(403,"Forbidden")
    return actor
def store():
    s=Store(os.environ["DATABASE_URL"]);s.create("dashboard");return s
@app.post("/transfers")
def transfer(body:Transfer,authorization:str=Header(default="")):
    actor=authorized(authorization,"maker")
    try:return store().initiate("dashboard",body.ref,body.amount,actor)
    except RuleError as e:raise HTTPException(409,str(e))
@app.post("/transfers/{ref}/approve")
def approval(ref:str,authorization:str=Header(default="")):
    actor=authorized(authorization,"checker")
    try:store().approve("dashboard",ref,actor,"checker");return {"status":"APPROVED"}
    except KeyError:raise HTTPException(404,"Unknown payment")
    except RuleError as e:raise HTTPException(409,str(e))
@app.post("/transfers/{ref}/settle")
def settlement(ref:str,authorization:str=Header(default="")):
    authorized(authorization,"checker")
    try:store().settle("dashboard",ref);return {"status":"SETTLED"}
    except KeyError:raise HTTPException(404,"Unknown payment")
    except RuleError as e:raise HTTPException(409,str(e))
@app.get("/operations")
def operations(authorization:str=Header(default="")):
    authorized(authorization,"checker")
    return store().read("dashboard")
