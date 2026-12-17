import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from pydantic import BaseModel, Field
from common.helpers import make_app
from uuid import uuid4
from datetime import datetime,timezone
app=make_app("Payment Service","Mock payment authorization. No real money is charged.")
PAYMENTS={}
class Pay(BaseModel):
 order_id:str; amount:float=Field(gt=0); method:str="MOCK"
@app.post("/payments",status_code=201)
def pay(x:Pay):
 p={"transaction_id":"txn-"+uuid4().hex[:10],"order_id":x.order_id,"amount":x.amount,"method":x.method,"status":"SUCCESS","created_at":datetime.now(timezone.utc).isoformat()}
 PAYMENTS[p["transaction_id"]]=p;return p
@app.get("/payments/{transaction_id}")
def get_payment(transaction_id:str):
 return PAYMENTS.get(transaction_id,{"error":"Payment not found"})
@app.get("/payments")
def list_payments():return list(PAYMENTS.values())
