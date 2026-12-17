import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from fastapi import Query
from common.helpers import make_app, call_service
app=make_app("Search Service","Search restaurants and menu items.")
@app.get("/search")
def search(q:str=Query(min_length=1)):
 restaurants=call_service("RESTAURANT_SERVICE_URL","/restaurants")
 menu=call_service("MENU_SERVICE_URL","/menu")
 q=q.lower()
 return {"query":q,"restaurants":[r for r in restaurants if q in r["name"].lower() or q in r["cuisine"].lower()],
 "items":[i for i in menu if q in i["name"].lower() or q in i.get("description","").lower()]}
