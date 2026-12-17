import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from fastapi import HTTPException
from pydantic import BaseModel
from common.helpers import make_app
app=make_app("Restaurant Service","Restaurant listings, details and operating status.")
DATA=[
 {"id":"r-101","name":"Spice Garden","cuisine":"Indian","rating":4.5,"is_open":True,"address":"Whitefield, Bengaluru"},
 {"id":"r-102","name":"Green Bowl","cuisine":"Healthy","rating":4.3,"is_open":True,"address":"Brookefield, Bengaluru"}]
class RestaurantIn(BaseModel):
 name:str; cuisine:str; address:str
@app.get("/restaurants")
def list_restaurants(): return DATA
@app.post("/restaurants",status_code=201)
def add_restaurant(x:RestaurantIn):
 item={"id":"r-"+str(len(DATA)+101),"name":x.name,"cuisine":x.cuisine,"address":x.address,"rating":0.0,"is_open":True}; DATA.append(item); return item
@app.get("/restaurants/{rid}")
def get_restaurant(rid:str):
 for x in DATA:
  if x["id"]==rid:return x
 raise HTTPException(404,"Restaurant not found")
@app.patch("/restaurants/{rid}/status")
def set_status(rid:str,is_open:bool):
 for x in DATA:
  if x["id"]==rid:x["is_open"]=is_open;return x
 raise HTTPException(404,"Restaurant not found")
