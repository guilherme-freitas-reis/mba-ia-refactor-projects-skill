import os
import secrets

from dotenv import load_dotenv

load_dotenv()


class Config:
    SECRET_KEY = os.getenv('SECRET_KEY') or secrets.token_hex(32)
    SQLALCHEMY_DATABASE_URI = os.getenv('DATABASE_URL') or 'sqlite:///tasks.db'
    DEBUG = os.getenv('DEBUG', 'false').lower() == 'true'
    HOST = os.getenv('HOST') or '0.0.0.0'
    PORT = int(os.getenv('PORT') or '5000')
    CORS_ORIGINS = [origin.strip() for origin in (os.getenv('CORS_ORIGINS') or '*').split(',')]
    TOKEN_MAX_AGE_SECONDS = int(os.getenv('TOKEN_MAX_AGE_SECONDS') or '3600')
