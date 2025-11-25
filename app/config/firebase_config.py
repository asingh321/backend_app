# app/firebase_config.py OR user-app/firebase_config.py
import firebase_admin
from firebase_admin import credentials, messaging
import os

# Fix: only go up once (not twice)
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
KEY_PATH = os.path.join(BASE_DIR, "crt", "wellness-app-30381-firebase-adminsdk-fbsvc-637fc500d5.json")

# Debug: print the path being used
print("Firebase key path:", KEY_PATH)
print("Exists?", os.path.exists(KEY_PATH))

# Initialize Firebase Admin SDK (only once)
if not firebase_admin._apps:
    cred = credentials.Certificate(KEY_PATH)
    firebase_admin.initialize_app(cred)
