import os
from datetime import UTC, datetime, timedelta
import jwt
from dotenv import load_dotenv
from fastapi import Depends, HTTPException
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from pwdlib import PasswordHash
from app.database import merr_lidhjen

load_dotenv()
SECRET_KEY = os.getenv("SECRET_KEY")
if SECRET_KEY is None:
    raise RuntimeError("SECRET_KEY mungon")

ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 30
password_hash = PasswordHash.recommended()
siguria = HTTPBearer()

def krijo_access_token(emri_perdoruesit: str):
    skadimi = datetime.now(UTC) + timedelta(
        minutes=ACCESS_TOKEN_EXPIRE_MINUTES
    )
    te_dhenat = {
        "sub": emri_perdoruesit,
        "exp": skadimi
    }
    return jwt.encode(
        te_dhenat, SECRET_KEY, algorithm=ALGORITHM
    )

def merr_perdoruesin_aktual(
        kredincialet: HTTPAuthorizationCredentials = Depends(siguria)
):
    token = kredincialet.credentials
    try:
        te_dhenat = jwt.decode(
            token, SECRET_KEY, algorithms=[ALGORITHM]
        )
    except jwt.InvalidTokenError:
        raise HTTPException(
            status_code=401, detail="Token i pavlefshem ose i skaduar"
        )
    emri_perdoruesit = te_dhenat.get("sub")
    if emri_perdoruesit is None:
        raise HTTPException(
            status_code=401, detail="Token i pavlefshem ose i skaduar"
        )
    lidhja = merr_lidhjen()
    kursori = lidhja.cursor()
    kursori.execute(
        "SELECT id, emri_perdoruesit FROM perdoruesit WHERE emri_perdoruesit = ?",
        (emri_perdoruesit,)
    )
    perdoruesi_db = kursori.fetchone()
    lidhja.close()
    if perdoruesi_db is None:
        raise HTTPException(
            status_code=401,
            detail="Perdoruesi nuk ekziston"
        )
    return dict(perdoruesi_db)