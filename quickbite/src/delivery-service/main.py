import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from pydantic import BaseModel
from common.helpers import make_app
from uuid import uuid4
app=make_app("Delivery Service","Delivery partner assignment and lifecycle.")
DELIVERIES={}
PARTNERS=["Asha","Rahul","Kiran"]
class CreateDelivery(BaseModel):
 order_id:str; address:str
@app.post("/deliveries",status_code=201)
def create(x:CreateDelivery):
 n=len(DELIVERIES);d={"delivery_id":"del-"+uuid4().hex[:8],"order_id":x.order_id,"address":x.address,"partner":PARTNERS[n%len(PARTNERS)],"status":"ASSIGNED"};DELIVERIES[d["delivery_id"]]=d;return d
@app.get("/deliveries/{delivery_id}")
def get(delivery_id:str):return DELIVERIES.get(delivery_id,{"error":"Delivery not found"})
@app.patch("/deliveries/{delivery_id}/status")
def status(delivery_id:str,status:str):
 if delivery_id not in DELIVERIES:return {"error":"Delivery not found"}
 DELIVERIES[delivery_id]["status"]=status.upper();return DELIVERIES[delivery_id]
