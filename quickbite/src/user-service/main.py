import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from fastapi import HTTPException
from pydantic import BaseModel
from common.helpers import make_app, now
from uuid import uuid4
app=make_app("User Service","Customer registration, login and profile management.")
USERS={"demo@quickbite.local":{"id":"u-1001","name":"Demo Customer","email":"demo@quickbite.local","password":"demo123","phone":"9999999999"}}
class Register(BaseModel):
    name:str
    email:str
    password:str
    phone:str=""
class Login(BaseModel):
    email:str
    password:str
@app.post("/users/register",status_code=201)
def register(body:Register):
    if body.email in USERS: raise HTTPException(409,"Email already registered")
    user={"id":"u-"+uuid4().hex[:8],"name":body.name,"email":body.email,"phone":body.phone,"password":body.password}
    USERS[body.email]=user
    return {k:v for k,v in user.items() if k!="password"}
@app.post("/users/login")
def login(body:Login):
    user=USERS.get(body.email)
    if not user or user["password"]!=body.password: raise HTTPException(401,"Invalid email or password")
    return {"access_token":"demo-"+user["id"],"token_type":"bearer","user":{k:v for k,v in user.items() if k!="password"}}
@app.get("/users")
def list_users():
    return [{k:v for k,v in u.items() if k!="password"} for u in USERS.values()]
@app.get("/users/{user_id}")
def get_user(user_id:str):
    for u in USERS.values():
        if u["id"]==user_id:return {k:v for k,v in u.items() if k!="password"}
    raise HTTPException(404,"User not found")
