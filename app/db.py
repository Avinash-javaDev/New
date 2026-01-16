from dotenv import load_dotenv
load_dotenv()

from pymongo import MongoClient
import os

client = MongoClient(os.getenv("MONGO_URI"))
db = client["crm"]
clients_collection = db["clients"]
