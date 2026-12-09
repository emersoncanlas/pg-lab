import os 
from dotenv import load_dotenv

load_dotenv()

DATABASE_URL:str|None=os.getenv("DATABASE_URL")
if not DATABASE_URL: 
    raise RuntimeError("Missing Database Url")