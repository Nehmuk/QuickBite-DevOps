import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from fastapi import HTTPException
from pydantic import BaseModel
from common.helpers import make_app
app=make_app("Menu Service","Food items, prices and availability.")
ITEMS=[
 {"id":"m-101","restaurant_id":"r-101","name":"Paneer Biryani","description":"Fragrant rice with paneer","price":220.0,"available":True},
 {"id":"m-102","restaurant_id":"r-101","name":"Masala Dosa","description":"Crispy dosa with potato masala","price":90.0,"available":True},
 {"id":"m-103","restaurant_id":"r-102","name":"Quinoa Bowl","description":"Healthy quinoa and vegetables","price":180.0,"available":True}]
class ItemIn(BaseModel):
 restaurant_id:str; name:str; description:str=""; price:float; available:bool=True
@app.get("/menu")
def list_menu(restaurant_id:str|None=None):
 return [i for i in ITEMS if restaurant_id is None or i["restaurant_id"]==restaurant_id]
@app.post("/menu",status_code=201)
def add_item(x:ItemIn):
 item={"id":"m-"+str(len(ITEMS)+101),"restaurant_id":x.restaurant_id,**x.model_dump()};ITEMS.append(item);return item
@app.get("/menu/{item_id}")
def get_item(item_id:str):
 for i in ITEMS:
  if i["id"]==item_id:return i
 raise HTTPException(404,"Menu item not found")
@app.patch("/menu/{item_id}/availability")
def availability(item_id:str,available:bool):
 for i in ITEMS:
  if i["id"]==item_id:i["available"]=available;return i
 raise HTTPException(404,"Menu item not found")
