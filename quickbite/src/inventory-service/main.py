import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from fastapi import HTTPException
from pydantic import BaseModel,Field
from common.helpers import make_app
app=make_app("Inventory Service","Food availability and stock reservation.")
STOCK={"m-101":50,"m-102":50,"m-103":50}
class Reserve(BaseModel):
 item_id:str; quantity:int=Field(gt=0)
@app.get("/inventory")
def inventory():return [{"item_id":k,"available_quantity":v} for k,v in STOCK.items()]
@app.post("/inventory/reserve")
def reserve(x:Reserve):
 available=STOCK.get(x.item_id,0)
 if available<x.quantity:raise HTTPException(409,"Insufficient stock")
 STOCK[x.item_id]=available-x.quantity
 return {"item_id":x.item_id,"reserved":x.quantity,"remaining":STOCK[x.item_id]}
@app.post("/inventory/restock/{item_id}")
def restock(item_id:str,quantity:int=1):
 STOCK[item_id]=STOCK.get(item_id,0)+quantity;return {"item_id":item_id,"available_quantity":STOCK[item_id]}
