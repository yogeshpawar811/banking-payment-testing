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
