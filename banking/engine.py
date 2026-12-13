from dataclasses import dataclass
from threading import RLock
from datetime import date, timedelta
from uuid import uuid4

LIMITS={"FPS":10000000,"CHAPS":1000000000,"BACS_CREDIT":10000000,"BACS_DEBIT":10000000,"INTERNAL":10000000}
class RuleError(ValueError): pass
@dataclass
class Payment:
    id:str
    scheme:str
    direction:str
    amount:int
    maker:str
    status:str
    due:date
    mandate:str|None=None

class Bank:
    def __init__(self,balance=100000):
        self.opening=balance
        self.balance=balance
        self.payments={}
        self.mandates={}
        self.journal=[]
        self.lock=RLock()
    def mandate(self,ref):
        if not ref or ref in self.mandates: raise RuleError("invalid mandate")
        self.mandates[ref]=True
    def cancel(self,ref):
        if not self.mandates.get(ref): raise RuleError("inactive mandate")
        self.mandates[ref]=False
    def initiate(self,ref,scheme,direction,amount,maker="maker",mandate=None,today=date(2026,12,14)):
        with self.lock:
            if scheme not in LIMITS or direction not in ("IN","OUT") or type(amount)!=int or not 0<amount<=LIMITS[scheme] or not ref or not maker: raise RuleError("invalid payment")
            if scheme=="BACS_DEBIT" and (direction!="OUT" or not self.mandates.get(mandate)): raise RuleError("invalid mandate")
            if ref in self.payments:
                p=self.payments[ref]
                if (p.scheme,p.direction,p.amount,p.maker,p.mandate)!=(scheme,direction,amount,maker,mandate): raise RuleError("idempotency conflict")
                return p
            due=today
            if scheme.startswith("BACS"):
                for _ in range(2):
                    due+=timedelta(days=1)
                    while due.weekday()>4: due+=timedelta(days=1)
            p=Payment(ref,scheme,direction,amount,maker,"PENDING_APPROVAL" if scheme=="CHAPS" else "APPROVED",due,mandate)
            self.payments[ref]=p
            return p
    def approve(self,ref,checker,role):
        with self.lock:
            p=self.payments[ref]
            if role!="checker" or not checker or checker==p.maker or p.status!="PENDING_APPROVAL": raise RuleError("approval forbidden")
            p.status="APPROVED"
    def reject(self,ref):
        with self.lock:
            p=self.payments[ref]
            if p.status not in ("APPROVED","PENDING_APPROVAL"): raise RuleError("invalid transition")
            p.status="REJECTED"
    def submit(self,ref):
        with self.lock:
            p=self.payments[ref]
            if p.status!="APPROVED": raise RuleError("invalid transition")
            p.status="SUBMITTED"
    def post(self,p,reverse=False):
        delta=p.amount if p.direction=="IN" else -p.amount
        if reverse: delta=-delta
        if self.balance+delta<0: raise RuleError("insufficient funds")
        self.balance+=delta
        debit,credit=("settlement","customer") if delta>0 else ("customer","settlement")
        self.journal.extend([(p.id,"RETURN" if reverse else "SETTLE",debit,p.amount,0),(p.id,"RETURN" if reverse else "SETTLE",credit,0,p.amount)])
    def settle(self,ref,today):
        with self.lock:
            p=self.payments[ref]
            if p.status=="SETTLED": return p
            if p.status!="SUBMITTED" or today<p.due: raise RuleError("not eligible")
            if p.scheme=="BACS_DEBIT" and not self.mandates.get(p.mandate): raise RuleError("inactive mandate")
            self.post(p)
            p.status="SETTLED"
            return p
    def returned(self,ref):
        with self.lock:
            p=self.payments[ref]
            if p.status=="RETURNED": return p
            if p.status!="SETTLED": raise RuleError("not settled")
            self.post(p,True)
            p.status="RETURNED"
            return p
    def reconcile(self,external):
        expected={p.id:p.amount for p in self.payments.values() if p.status in ("SETTLED","RETURNED")}
        return {"missing":sorted(expected.keys()-external.keys()),"unexpected":sorted(external.keys()-expected.keys()),"mismatch":sorted(k for k in expected.keys()&external.keys() if expected[k]!=external[k])}
    def statement(self):
        return {"opening":self.opening,"closing":self.balance,"entries":[x for x in self.journal if x[2]=="customer"]}
