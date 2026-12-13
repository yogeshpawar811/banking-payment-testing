import psycopg
from psycopg.types.json import Jsonb
from banking.engine import RuleError
class Store:
    def __init__(self,dsn):
        self.dsn=dsn
        with psycopg.connect(dsn) as c:
            c.execute("SELECT pg_advisory_xact_lock(728194)")
            c.execute("CREATE TABLE IF NOT EXISTS bank_state (id text primary key, state jsonb not null)")
    def create(self,key):
        with psycopg.connect(self.dsn) as c:
            c.execute("INSERT INTO bank_state VALUES (%s,%s) ON CONFLICT DO NOTHING",(key,Jsonb({"accounts":{"A":100000,"B":0},"payments":{},"mandates":{},"journal":[]})))
    def read(self,key):
        with psycopg.connect(self.dsn) as c:
            return c.execute("SELECT state FROM bank_state WHERE id=%s",(key,)).fetchone()[0]
    def change(self,key,fn):
        with psycopg.connect(self.dsn) as c:
            state=c.execute("SELECT state FROM bank_state WHERE id=%s FOR UPDATE",(key,)).fetchone()[0]
            result=fn(state)
            c.execute("UPDATE bank_state SET state=%s WHERE id=%s",(Jsonb(state),key))
            return result
    def mandate(self,key,ref,limit):
        def op(s):
            if not ref or type(limit)!=int or limit<=0: raise RuleError("invalid mandate")
            old=s["mandates"].get(ref)
            s["mandates"][ref]={"limit":limit,"version":1 if old is None else old["version"]+1}
        self.change(key,op)
    def initiate(self,key,ref,amount,maker):
        def op(s):
            if type(amount)!=int or amount<=0 or not ref or not maker: raise RuleError("invalid transfer")
            p=s["payments"].get(ref)
            if p:
                if (p["amount"],p["maker"])!=(amount,maker): raise RuleError("conflict")
                return p
            p={"amount":amount,"maker":maker,"status":"PENDING","checker":None}
            s["payments"][ref]=p
            return p
        return self.change(key,op)
    def approve(self,key,ref,actor,role):
        def op(s):
            p=s["payments"][ref]
            if role!="checker" or actor==p["maker"] or not actor or p["status"]!="PENDING": raise RuleError("forbidden")
            p.update(status="APPROVED",checker=actor)
        self.change(key,op)
    def settle(self,key,ref,timeout=False):
        def op(s):
            p=s["payments"][ref]
            if p["status"]=="SETTLED": return
            if p["status"]!="APPROVED" or s["accounts"]["A"]<p["amount"]: raise RuleError("not eligible")
            a=p["amount"]
            s["accounts"]["A"]-=a
            s["accounts"]["B"]+=a
            s["journal"].extend([[ref,"SETTLE","A",a,0],[ref,"SETTLE","B",0,a]])
            p["status"]="SETTLED"
        self.change(key,op)
        if timeout: raise TimeoutError("simulated lost response after commit")
    def returned(self,key,ref):
        def op(s):
            p=s["payments"][ref]
            if p["status"]=="RETURNED": return
            a=p["amount"]
            if p["status"]!="SETTLED" or s["accounts"]["B"]<a: raise RuleError("not eligible")
            s["accounts"]["B"]-=a
            s["accounts"]["A"]+=a
            s["journal"].extend([[ref,"RETURN","B",a,0],[ref,"RETURN","A",0,a]])
            p["status"]="RETURNED"
        self.change(key,op)
    def reconcile(self,key,records):
        expected={(r[0],r[1]):r[3] for r in self.read(key)["journal"] if r[3]}
        seen={};duplicates=[]
        for ref,phase,amount in records:
            k=(ref,phase)
            if k in seen: duplicates.append(k)
            seen[k]=amount
        return {"missing":sorted(expected.keys()-seen.keys()),"unexpected":sorted(seen.keys()-expected.keys()),"mismatch":sorted(k for k in expected.keys()&seen.keys() if expected[k]!=seen[k]),"duplicates":duplicates}
