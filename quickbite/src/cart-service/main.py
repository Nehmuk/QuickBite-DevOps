import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from fastapi import HTTPException
from pydantic import BaseModel, Field
from common.helpers import make_app, call_service
app=make_app("Cart Service","Shopping cart operations and totals.")
CARTS={}
class AddItem(BaseModel):
 user_id:str="u-1001"; item_id:str; quantity:int=Field(gt=0,le=20)
@app.get("/cart/{user_id}")
def get_cart(user_id:str):
 cart=CARTS.get(user_id,[])
 enriched=[];total=0.0
 for line in cart:
  item=call_service("MENU_SERVICE_URL",f"/menu/{line['item_id']}")
  enriched.append({**line,"name":item["name"],"unit_price":item["price"],"subtotal":round(item["price"]*line["quantity"],2)})
  total+=item["price"]*line["quantity"]
 return {"user_id":user_id,"items":enriched,"total":round(total,2)}
@app.post("/cart/items",status_code=201)
def add_item(x:AddItem):
 item=call_service("MENU_SERVICE_URL",f"/menu/{x.item_id}")
 if not item["available"]:raise HTTPException(409,"Item unavailable")
 cart=CARTS.setdefault(x.user_id,[])
 for line in cart:
  if line["item_id"]==x.item_id:line["quantity"]+=x.quantity;break
 else:cart.append({"item_id":x.item_id,"quantity":x.quantity})
 return get_cart(x.user_id)
@app.delete("/cart/{user_id}/items/{item_id}")
def remove_item(user_id:str,item_id:str):
 cart=CARTS.get(user_id,[])
 CARTS[user_id]=[x for x in cart if x["item_id"]!=item_id]
 return get_cart(user_id)
@app.delete("/cart/{user_id}")
def clear_cart(user_id:str):
 CARTS[user_id]=[];return {"user_id":user_id,"items":[],"total":0}
