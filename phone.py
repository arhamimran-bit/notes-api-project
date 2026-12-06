import requests
import time
import os
from dotenv import load_dotenv


load_dotenv()
FIREBASE_API=os.getenv("firebase_apiKey")


url = ("http://127.0.0.1:8000")
global token_
token_ = None

signup_url = f"https://identitytoolkit.googleapis.com/v1/accounts:signUp?key={FIREBASE_API}"
login_url =  f"https://identitytoolkit.googleapis.com/v1/accounts:signInWithPassword?key={FIREBASE_API}"




def see_notes():
    receiveing = requests.get(url+"/see", headers={"Authorization": f"Bearer {token_}"})

    if receiveing.status_code == 200:
        notes = receiveing.json() 
        for i in notes:
            time.sleep(0.05)


            if notes.index(i) != len(notes)-1:
                print(f"Id: {i[0]}, Name: {i[1]}")
            else: 
                print(f"Id: {i[0]}, Name: {i[1]}  ----> The last line that was stored")        
    else: 
        print(f"Error - {receiveing.json()["detail"]}")



def add_line():
    note_line = input("Enter the note: ")
    line = {"text": note_line}
    
    receiveing = requests.post(url+"/send", json=line, headers={"Authorization": f"Bearer {token_}"})

    if receiveing.status_code == 200:
        notes = requests.get(url+"/see", headers={"Authorization": f"Bearer {token_}"} ).json()
        print(f"Data {notes[-1]} stored successfully")
    else: 
        print(f"Error - {receiveing.json()["detail"]}") 

   


def firebase_signup(data):  
    
    response = requests.post(url=signup_url, json=data)
    if response.status_code == 200:
        print("Successfull Signed Up, please login before checking/sending notes...")
    else: 
        print(f"Error Code: {response.status_code},\nError Message: {response.json()['error']['message']}")


def firebase_login(data):
    global token_
    response = requests.post(url=login_url, json=data)
    if response.status_code == 200:
        print(f"You are logged in as {data['email']}, enjoy!")
        token_ = response.json()['idToken']
        time.sleep(0.5)
        response_ = requests.get(url=f"{url}/admin_check", headers={"Authorization": f"Bearer {token_}"})
        if response_.status_code == 200:
            print(response_.json()['detail'])
        else: 
            print(response_.json()['detail'])    
        
    else: 
        print(f"Error Code: {response.json()['error']['code']},\nError Message: {response.json()['error']['message']}")


def admin_see_acc():
    global token_
    receiveing = requests.get(url+"/see_all_acc", headers={"Authorization": f"Bearer {token_}"})

    if receiveing.status_code == 200:
        data = receiveing.json()
        if data: 
            
            for i in data:
                time.sleep(0.05)
                
                print(f"Id: {i[0]}, email: {i[1]}")   
                      
            return True  
        else: 
            print("You are not allowed to do that")    
            return False
    else: 
        print("You are not allowed to do that")
        return False


def admin_see_notes():
    global token_
    receiveing = requests.get(url+"/see_all_notes", headers={"Authorization": f"Bearer {token_}"})

    if receiveing.status_code == 200:
        data = receiveing.json()
        # if data: 
            
        for i in data:
            time.sleep(0.05)
            
            print(f"Email: {i[0]}, Notes: {i[1]}")
        
        # else: 
        #     print("You are not allowed to do that")    
    else: 
        print("You are not allowed to do that")


def admin_remove_acc():
    global token_
    if not admin_see_acc(): 
        return
    print("")
    email= input("Choose an email from above:")
    data = {"email": email}
    
    receiveing = requests.post(url+"/remove_acc", json=data, headers={"Authorization": f"Bearer {token_}"})

    print("Here's the updated accounts: \n")
    admin_see_acc()




while True:

    ans = input("Response [signup / login / see / add ]: ").strip()

    
    if ans == "see":
        see_notes()

    elif ans == "add":
        add_line()

    elif ans == "signup": 
        data = {'email': '', 'password': '', 'returnSecureToken': True}
        data['email'] = input("Enter your email: ")
        data['password'] = input("Enter your password: ")
        firebase_signup(data)

    elif ans == "login":
        data = {'email': '', 'password': '', 'returnSecureToken': True}
        data['email'] = input("Enter your email: ")
        data['password'] = input("Enter your password: ")
        firebase_login(data)
        

    elif ans == "00":
        print("Quiting")
        break 

    elif ans == "see_all_acc":
        admin_see_acc()

    elif ans == "remove_acc":     
        admin_remove_acc()     

    elif ans == "see_all_notes":
        admin_see_notes()

    else: 
        print("incorrect input")