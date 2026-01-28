
import os
from dotenv import load_dotenv

load_dotenv()  

class Config:
    SECRET_KEY = os.getenv('SECRET_KEY') or 'fallback-secret-for-toy'

    
    DB_CONFIG = {
        'dbname':   os.getenv('DB_NAME', 'expense_tracker'),
        'user':     os.getenv('DB_USER', 'postgres'),
        'password': os.getenv('DB_PASSWORD', ''),
        'host':     os.getenv('DB_HOST', 'localhost'),
        'port':     os.getenv('DB_PORT', '5432')
    }

    
    SESSION_COOKIE_SECURE = False
    SESSION_COOKIE_HTTPONLY = True