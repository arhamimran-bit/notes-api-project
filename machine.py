from dotenv import load_dotenv
import os 
import requests


url = ("http://127.0.0.1:8000")

load_dotenv()
machine_secret = os.getenv("MACHINE_API")

# machine_secret = None 

def get_stats():
    if machine_secret is None or machine_secret == "":
        return 'Error, theres no machine secret'
    
    receiveing = requests.get(url+"/stats", headers={"Machine-secret": machine_secret})
    if receiveing.status_code==200:

        return receiveing.json()
    else: 
        return receiveing.json()["detail"]

print(get_stats())