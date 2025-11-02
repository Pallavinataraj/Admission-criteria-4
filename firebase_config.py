import firebase_admin
from firebase_admin import credentials, firestore, storage, auth

firebase_initialized = False
db = None
bucket = None

def initialize_firebase():
    global firebase_initialized, db, bucket
    try:
        cred = credentials.Certificate("serviceAccountKey.json")
        firebase_admin.initialize_app(cred, {
            'storageBucket': 'your-project-id.appspot.com'
        })
        db = firestore.client()
        bucket = storage.bucket()
        firebase_initialized = True
        print("✅ Firebase connected successfully.")
    except Exception as e:
        firebase_initialized = False
        print("⚠️ Firebase initialization failed. Running in demo mode:", e)

def get_firestore():
    return db

def get_storage():
    return bucket

def is_initialized():
    return firebase_initialized

def get_firebase_config():
    """Return Firebase config for client-side SDK"""
    return {
        "apiKey": "your-api-key",
        "authDomain": "your-project-id.firebaseapp.com",
        "projectId": "your-project-id",
        "storageBucket": "your-project-id.appspot.com",
        "messagingSenderId": "your-sender-id",
        "appId": "your-app-id"
    }
