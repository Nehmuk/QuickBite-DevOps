import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from pydantic import BaseModel
from common.helpers import make_app
from datetime import datetime,timezone
app=make_app("Tracking Service","Order tracking timeline and current delivery status.")
TRACKS={}
class TrackEvent(BaseModel):
 order_id:str; status:str; note:str=""
@app.post("/tracking/events",status_code=201)
def event(x:TrackEvent):
 record=TRACKS.setdefault(x.order_id,{"order_id":x.order_id,"events":[]})
 e={"status":x.status.upper(),"note":x.note,"timestamp":datetime.now(timezone.utc).isoformat()}
 record["events"].append(e);record["current_status"]=e["status"];return record
@app.get("/tracking/{order_id}")
def get(order_id:str):return TRACKS.get(order_id,{"order_id":order_id,"events":[],"current_status":"NOT_FOUND"})
