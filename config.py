import os
from dotenv import load_dotenv

basedir = os.path.abspath(os.path.dirname(__file__))
load_dotenv(os.path.join(basedir, '.env'))

class Config:
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'you-will-never-guess'
    SQLALCHEMY_DATABASE_URI = os.environ.get('DATABASE_URL')
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    RECYCLE_BIN_PATH = os.path.join(basedir, '.recycle_bin')
    
    # Ensure recycle bin folder exists
    os.makedirs(RECYCLE_BIN_PATH, exist_ok=True)
