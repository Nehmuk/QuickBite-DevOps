import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from fastapi import HTTPException
from pydantic import BaseModel,Field
from common.helpers import make_app,call_service
from uuid import uuid4
from datetime import datetime,timezone
app=make_app("Order Service","Creates orders and coordinates payment, stock, delivery and notifications.")
ORDERS={}
class OrderIn(BaseModel):
 user_id:str="u-1001"; address:str="Whitefield, Bengaluru"; payment_method:str="MOCK"
@app.post("/orders",status_code=201)
def create_order(x:OrderIn):
 cart=call_service("CART_SERVICE_URL",f"/cart/{x.user_id}")
 if not cart["items"]:raise HTTPException(400,"Cart is empty")
 oid="ord-"+uuid4().hex[:8]
 # Reserve stock first. In a production system this flow should use a saga with compensating actions.
 for line in cart["items"]:
  call_service("INVENTORY_SERVICE_URL","/inventory/reserve","POST",{"item_id":line["item_id"],"quantity":line["quantity"]})
 payment=call_service("PAYMENT_SERVICE_URL","/payments","POST",{"order_id":oid,"amount":cart["total"],"method":x.payment_method})
 delivery=call_service("DELIVERY_SERVICE_URL","/deliveries","POST",{"order_id":oid,"address":x.address})
 order={"order_id":oid,"user_id":x.user_id,"items":cart["items"],"total":cart["total"],"payment":payment,"delivery":delivery,"status":"CONFIRMED","created_at":datetime.now(timezone.utc).isoformat()}
 ORDERS[oid]=order
 call_service("TRACKING_SERVICE_URL","/tracking/events","POST",{"order_id":oid,"status":"CONFIRMED","note":"Order accepted"})
 call_service("NOTIFICATION_SERVICE_URL","/notifications","POST",{"user_id":x.user_id,"message":f"Your order {oid} is confirmed"})
 call_service("CART_SERVICE_URL",f"/cart/{x.user_id}","DELETE")
 return order
@app.get("/orders")
def list_orders(user_id:str|None=None):
 return [o for o in ORDERS.values() if user_id is None or o["user_id"]==user_id]
@app.get("/orders/{order_id}")
def get_order(order_id:str):
 if order_id not in ORDERS:raise HTTPException(404,"Order not found")
 return ORDERS[order_id]
