import os
import secrets
import time
import jwt
from banking.engine import RuleError
def issue(actor,password):
    if actor not in ("maker","checker") or not secrets.compare_digest(password,os.environ[actor.upper()+"_PASSWORD"]): raise RuleError("invalid credentials")
    return jwt.encode({"sub":actor,"role":actor,"exp":int(time.time())+300,"iss":"bank-demo","aud":"bank-demo"},os.environ["JWT_SECRET"],algorithm="HS256")
def identity(token):
    try:
        p=jwt.decode(token,os.environ["JWT_SECRET"],algorithms=["HS256"],issuer="bank-demo",audience="bank-demo",options={"require":["exp","sub","role"]})
        if p["sub"]!=p["role"] or p["role"] not in ("maker","checker"): raise ValueError()
        return p["sub"],p["role"]
    except (jwt.PyJWTError,ValueError): raise RuleError("invalid token")
