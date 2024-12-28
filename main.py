import socket
from fastapi import FastAPI, HTTPException, Depends
import json
from fastapi.middleware.cors import CORSMiddleware
from  models import KeyLock

app = FastAPI()

def get_local_ip():
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM) 
    s.connect(("8.8.8.8", 80))
    local_ip = s.getsockname()[0]
    s.close()
    return local_ip

local_ip = get_local_ip()
print(local_ip)
origins = ["*", local_ip]



app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

def read_db():
    with open("db.json") as f:
        return json.load(f)

# function to write to db.json
def write_db(db): 
    with open("db.json", "w") as f:
        json.dump(db, f)


def verify_access_token(token: str):
    db = read_db()
    keylocks = db["keylocks"]
    for keylock in  keylocks:
        if keylock["token"] == token:
             return True
        
        else:
            return False
        
def getLock(locked:bool):
    if locked == True:
        return False
    else:
        return True
    
    
@app.get("/token")
async def get_all_Tokens():
    db = read_db()
    return db

@app.post("/api/generate_access_token")
async def generate_access_token(doorno: int):
    db = read_db()
    keylocks = db["keylocks"]
    
    for keylock in keylocks:
        if keylock["doorno"] == doorno:
            return {"Door Number ValueError": "Door number already exsists"}
    
    import secrets
    access_token = secrets.token_hex(16)
    
    id = len(db) + 1
    
    data = {"id": id, "token": access_token,  "locked": False,  "doorno":doorno}
    db["keylocks"].append(data)
    write_db(db)
    return {"token": access_token}

@app.get("/api/get_access_status/{token}")
async def get_acesss_status(token:str):
    db = read_db()
    
    keylocks = db["keylocks"] 
    
    for key in keylocks:
        if key["token"] == token:
            return {"locked": key["locked"]}
        else:
            raise HTTPException(status_code=401, detail="Access token is not valid")
    
    return {}

@app.put("/api/verify_access_token/{id}")
async def verify_and_toggle_lock(id:int, keylock:KeyLock):
    db = read_db()
    if id > len(db["keylocks"]):
        raise HTTPException(404)
    
    
    print(keylock)
    keylocks = db["keylocks"]
    value = verify_access_token(keylock.token)
    for keylocka in keylocks:
        try:
            if keylocka["doorno"] == keylock.doorno and value == True:
                print(keylocka["doorno"])
                data = {"token": keylock.token, "locked":getLock(keylocka["locked"]), "doorno": keylock.doorno}
                db["keylocks"][id-1].update(data)
                
                write_db(db)
            elif value == False:
                 raise HTTPException(status_code=401, detail="Access token is not valid")
                
        except:
            raise HTTPException(status_code=401, detail="Access token is not valid")
            
        
    return {"keys": [key for key in keylocks if key["id"] == id]}
    
    

if __name__ == "__main__":  
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=8000)
