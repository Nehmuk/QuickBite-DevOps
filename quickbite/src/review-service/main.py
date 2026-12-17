import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from fastapi import HTTPException
from pydantic import BaseModel,Field
from common.helpers import make_app
from uuid import uuid4
from datetime import datetime,timezone
app=make_app("Review Service","Customer ratings and reviews.")
REVIEWS=[]
class ReviewIn(BaseModel):
 user_id:str; restaurant_id:str; rating:int=Field(ge=1,le=5); comment:str=""
@app.post("/reviews",status_code=201)
def add(x:ReviewIn):
 r={"id":"rev-"+uuid4().hex[:8],**x.model_dump(),"created_at":datetime.now(timezone.utc).isoformat()};REVIEWS.append(r);return r
@app.get("/reviews")
def list_reviews(restaurant_id:str|None=None):
 return [r for r in REVIEWS if restaurant_id is None or r["restaurant_id"]==restaurant_id]
@app.get("/reviews/restaurants/{restaurant_id}/summary")
def summary(restaurant_id:str):
 rs=[r for r in REVIEWS if r["restaurant_id"]==restaurant_id]
 return {"restaurant_id":restaurant_id,"count":len(rs),"average_rating":round(sum(r["rating"] for r in rs)/len(rs),2) if rs else None}
