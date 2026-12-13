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
from pydantic import BaseModel, StrictInt
from banking.auth import issue,identity
from banking.durable import Store
from banking.engine import RuleError
class Login(BaseModel):
    actor:str
    password:str
class Transfer(BaseModel):
    ref:str
    amount:StrictInt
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
    s=Store(os.environ["DATABASE_URL"]);s.create(os.getenv("BANK_INSTANCE","dashboard"));return s
@app.post("/transfers")
def transfer(body:Transfer,authorization:str=Header(default="")):
    actor=authorized(authorization,"maker")
    try:return store().initiate(os.getenv("BANK_INSTANCE","dashboard"),body.ref,body.amount,actor)
    except RuleError as e:raise HTTPException(409,str(e))
@app.post("/transfers/{ref}/approve")
def approval(ref:str,authorization:str=Header(default="")):
    actor=authorized(authorization,"checker")
    try:store().approve(os.getenv("BANK_INSTANCE","dashboard"),ref,actor,"checker");return {"status":"APPROVED"}
    except KeyError:raise HTTPException(404,"Unknown payment")
    except RuleError as e:raise HTTPException(409,str(e))
@app.post("/transfers/{ref}/settle")
def settlement(ref:str,authorization:str=Header(default="")):
    authorized(authorization,"checker")
    try:store().settle(os.getenv("BANK_INSTANCE","dashboard"),ref);return {"status":"SETTLED"}
    except KeyError:raise HTTPException(404,"Unknown payment")
    except RuleError as e:raise HTTPException(409,str(e))
@app.get("/operations")
def operations(authorization:str=Header(default="")):
    authorized(authorization,"checker")
    return store().read(os.getenv("BANK_INSTANCE","dashboard"))

@app.get("/dashboard",response_class=HTMLResponse)
def advanced_dashboard():
    return """<!doctype html><meta charset=utf-8><title>Operations</title><style>body{font:16px system-ui;max-width:900px;margin:40px auto;background:#edf2f7}section,pre{background:white;padding:20px;margin:12px}input,button,select{padding:8px;margin:4px}pre{white-space:pre-wrap}</style><h1>Durable banking operations</h1><section><select id="actor"><option>maker</option><option>checker</option></select><input id="pw" type="password" placeholder="Demo password"><button onclick="login()">Sign in</button><span id="who"></span></section><section><input id="ref" placeholder="Payment reference"><input id="amt" type="number" min="1" placeholder="Pence"><button onclick="run('init')">Initiate</button><button onclick="run('approve')">Approve</button><button onclick="run('settle')">Settle</button><button onclick="run('read')">Refresh ledger</button></section><pre id="out"></pre><script>let token='';const el=id=>document.getElementById(id);async function call(path,method='GET',body){const r=await fetch(path,{method,headers:{'Content-Type':'application/json',Authorization:'Bearer '+token},...(body?{body:JSON.stringify(body)}:{})});const d=await r.json();el('out').textContent=JSON.stringify(d,null,2);return r.ok?d:null}async function login(){token='';const d=await call('/token','POST',{actor:el('actor').value,password:el('pw').value});el('pw').value='';if(d){token=d.token;el('out').textContent='Signed in';el('who').textContent=el('actor').value}else el('who').textContent='Not signed in'}async function run(op){const ref=encodeURIComponent(el('ref').value);if(op==='init')await call('/transfers','POST',{ref:el('ref').value,amount:Number(el('amt').value)});else if(op==='read')await call('/operations');else await call('/transfers/'+ref+'/'+op,'POST')}</script>"""
