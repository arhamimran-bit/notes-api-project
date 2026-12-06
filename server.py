import firebase_admin
from pydantic import BaseModel
import sqlite3
from fastapi import Header
from fastapi import FastAPI
from dotenv import load_dotenv
import os 
from fastapi import HTTPException
import jwt
import secrets
from jwt import PyJWKClient
from firebase_admin import auth
from firebase_admin import credentials



load_dotenv()
ADMIN = os.getenv("admins", "")
ADMIN = [n.strip() for n in ADMIN.split(",")]
MAC_API = os.getenv("MACHINE_API")
PROJECT_KEY= os.getenv("project_key")
FIREBASE_FILE_PATH = os.getenv('FIREBASE_CRED_PATH')


public_key = PyJWKClient("https://www.googleapis.com/service_accounts/v1/jwk/securetoken@system.gserviceaccount.com")  #signing key using the token
issuer = f'https://securetoken.google.com/{PROJECT_KEY}'

conn = sqlite3.connect("notes.db")
conn.execute("CREATE TABLE IF NOT EXISTS notes (id INTEGER PRIMARY KEY, text TEXT, owner TEXT)")
conn.commit()
conn.close()


class Note(BaseModel):
    text: str



class Email(BaseModel):
    email: str    

app = FastAPI()

  
cred = credentials.Certificate(FIREBASE_FILE_PATH)
default_app = firebase_admin.initialize_app(cred)



def check_token(old_token, want_email=False):

    if old_token is not None:
        if old_token.startswith("Bearer "):
            try: 
                old_token = old_token.removeprefix("Bearer ")
                signing_key = public_key.get_signing_key_from_jwt(old_token)
                payload = jwt.decode(jwt=old_token,
                    algorithms=['RS256'],
                    audience=PROJECT_KEY,
                    key=signing_key.key,
                    issuer=issuer)
                if want_email:
                    return payload["email"]
                return payload["sub"]    
            except jwt.ExpiredSignatureError:
                raise HTTPException(status_code= 401, detail="Session expired, login again")
            except jwt.InvalidTokenError:
                raise HTTPException(status_code=401, detail="Invaild token")
        else :
            raise HTTPException(status_code=401, detail="The token is invalid") 
    else:      
        raise HTTPException(status_code=401, detail="Login requried")   



@app.get("/admin_check")
def admin_check(authorization:str=Header(None)):
    email = check_token(authorization, want_email=True)
    
    if email in ADMIN:
        return {'detail': "You are VIP Admin!"}
    else: 
        raise HTTPException(status_code=403, detail="You are not a admin")



@app.get("/stats")              # machine.py
def machine_stats(machine_secret: str=Header(None)):

    if MAC_API is None or MAC_API == "": 
        raise HTTPException(status_code=401, detail="The machine api is missing")    
    
    if machine_secret == None:
        raise HTTPException(status_code=401, detail="The secret key is missing")  
      
    else: 
        if secrets.compare_digest(machine_secret, MAC_API):
            conn = sqlite3.connect("notes.db")
            users = conn.execute("SELECT COUNT(DISTINCT owner) FROM notes").fetchone()
            notes = conn.execute("SELECT COUNT(text) FROM notes").fetchone()
            conn.close()
            return f"Total number of accounts made: {users[0]}\nTotal number of notes made: {notes[0]}"
        else:
            raise HTTPException(status_code=401, detail="The secret key is wrong")     
    


@app.get("/")
def check(): 
    return {"message": "hello"}


@app.get("/see")
def see_notes(authorization: str= Header(None)):

    user_id = check_token(authorization)
    conn = sqlite3.connect("notes.db")
    
    ans = conn.execute("Select id, text FROM notes WHERE owner = (?)", (user_id, )).fetchall()
    conn.close()       
    return ans


@app.post("/send")
def send_notes(note: Note, authorization: str= Header(None)):

    user_id = check_token(authorization)

    conn = sqlite3.connect("notes.db")
    conn.execute(
        "INSERT INTO notes (text, owner) VALUES (?, ?)", (note.text, user_id)
    )
     
    conn.commit()
    conn.close()

    return {"status": f"saved '{note.text}'"}



@app.get("/see_all_acc")
def see_all_acc(authorization: str = Header(None)):
    admin_check(authorization)

    data = []
    for user in auth.list_users().iterate_all():
        data.append((user.uid, user.email))
    return data

@app.get("/see_all_notes")
def see_all_notes(authorization: str= Header(None)):

    admin_check(authorization)
    
    conn = sqlite3.connect("notes.db")
    id_and_notes_row = conn.execute("SELECT owner, text FROM notes").fetchall()

    data = []

    for i in range(len(id_and_notes_row)):
        id = id_and_notes_row[i][0]
        email = auth.get_user(id).email    
        
        data.append((f"{email}",f"{id_and_notes_row[i][1]}"))
    conn.close()
    
    return data

@app.post("/remove_acc")
def remove_acc(email: Email, authorization: str = Header(None)):
    admin_check(authorization)

    try:
        user = auth.get_user_by_email(email.email)
    except auth.UserNotFoundError:
        raise HTTPException(status_code=404, detail="No such user")

    auth.delete_user(user.uid)

    conn = sqlite3.connect("notes.db")
    conn.execute("DELETE FROM notes WHERE owner = (?)", (user.uid,))
    conn.commit()
    conn.close()

    return {"detail": f"Deleted {email.email}"}