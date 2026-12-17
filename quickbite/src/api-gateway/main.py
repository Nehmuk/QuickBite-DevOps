from fastapi import FastAPI, Request, Response
import httpx, os
app=FastAPI(title="QuickBite API Gateway",version="1.0.0")
ROUTES={
 "users":"USER_SERVICE_URL","restaurants":"RESTAURANT_SERVICE_URL","menu":"MENU_SERVICE_URL",
 "search":"SEARCH_SERVICE_URL","cart":"CART_SERVICE_URL","orders":"ORDER_SERVICE_URL",
 "payments":"PAYMENT_SERVICE_URL","inventory":"INVENTORY_SERVICE_URL","deliveries":"DELIVERY_SERVICE_URL",
 "tracking":"TRACKING_SERVICE_URL","notifications":"NOTIFICATION_SERVICE_URL","reviews":"REVIEW_SERVICE_URL"}
@app.get("/health")
def health():return {"status":"healthy","service":"api-gateway"}
@app.api_route("/{service}",methods=["GET","POST","PUT","PATCH","DELETE"])
@app.api_route("/{service}/{path:path}",methods=["GET","POST","PUT","PATCH","DELETE"])
async def proxy(service:str,request:Request,path:str=""):
 if service not in ROUTES:return Response("Unknown service",404)
 base=os.getenv(ROUTES[service])
 if not base:return Response("Service URL not configured",503)
 body=await request.body()
 async with httpx.AsyncClient(timeout=15) as client:
  r=await client.request(request.method,base.rstrip("/")+"/"+service+("/"+path if path else ""),params=request.query_params,content=body,headers={"content-type":request.headers.get("content-type","application/json")})
 return Response(r.content,status_code=r.status_code,headers={"content-type":r.headers.get("content-type","application/json")})
