import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from pydantic import BaseModel
from common.helpers import make_app
from uuid import uuid4
from datetime import datetime,timezone
app=make_app("Notification Service","In-app notification records.")
NOTIFICATIONS=[]
class Notice(BaseModel):
 user_id:str; message:str; channel:str="IN_APP"
@app.post("/notifications",status_code=201)
def send(x:Notice):
 n={"id":"ntf-"+uuid4().hex[:8],**x.model_dump(),"status":"QUEUED","created_at":datetime.now(timezone.utc).isoformat()}
 NOTIFICATIONS.append(n);return n
@app.get("/notifications")
def list_notifications(user_id:str|None=None):
 return [n for n in NOTIFICATIONS if user_id is None or n["user_id"]==user_id]
