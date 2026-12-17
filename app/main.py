from fastapi import Depends, FastAPI, HTTPException
from app.database import merr_lidhjen
from app.models import (
      Detyra,
      DetyraPerditesim,
      DetyraPergjigje,
      FshirjePergjigje,
      PerdoruesKrijim,
      PerdoruesPergjigje,
      PerdoruesHyrje,
      HyrjePergjigje,
      TokenPergjigje,
)
from app.auth import (
      krijo_access_token,
      merr_perdoruesin_aktual,
      password_hash,
)

app = FastAPI(
    title="API per Menaxhimin e Detyrave",
    description="API per krijimin dhe menaxhimin e detyrave personale",
    version="1.0.0",
)

@app.get("/", tags=["Te pergjithshme"])
def root():
    return {
        "message": "API per Menaxhimin e Detyrave",
        "version": "1.0.0",
        "docs": "/docs"
    }

@app.get("/profili", tags=["Autentikimi"])
def shfaq_profilin(
    perdoruesi_aktual: dict = Depends(merr_perdoruesin_aktual)
):
    return {
        "message": "Token i vlefshem",
        "id":  perdoruesi_aktual["id"],
        "emri_perdoruesit": perdoruesi_aktual["emri_perdoruesit"]
    }

@app.post("/hyr", response_model=TokenPergjigje, tags=["Autentikimi"])
def hyr(perdoruesi: PerdoruesHyrje):
    lidhja = merr_lidhjen()
    kursori = lidhja.cursor()
    kursori.execute(
        "SELECT * FROM perdoruesit WHERE emri_perdoruesit = ?",
        (perdoruesi.emri_perdoruesit,)
    )
    perdoruesi_db = kursori.fetchone()
    lidhja.close()
    if perdoruesi_db is None:
        raise HTTPException(
            status_code=401,
            detail="Emri ose fjalekalimi eshte i pasakte"
        )
    fjalekalimi_sakte = password_hash.verify(
        perdoruesi.fjalekalimi,
        perdoruesi_db["fjalekalimi_hash"]
    )
    if fjalekalimi_sakte is False:
        raise HTTPException(
            status_code=401,
            detail="Emri ose fjalekalimi eshte i pasakte"
        )
    access_token = krijo_access_token(
        perdoruesi_db["emri_perdoruesit"]
    )
    return {
        "access_token": access_token,
        "token_type": "bearer"
    }

@app.post("/regjistrohu", status_code=201, response_model=PerdoruesPergjigje, tags=["Autentikimi"])
def regjistrohu(perdoruesi: PerdoruesKrijim):
    fjalekalimi_hash = password_hash.hash(perdoruesi.fjalekalimi)
    lidhja = merr_lidhjen()
    kursori = lidhja.cursor()
    kursori.execute(
        "SELECT id FROM perdoruesit WHERE emri_perdoruesit = ?",
        (perdoruesi.emri_perdoruesit,)
    )
    perdoruesi_ekziston = kursori.fetchone()
    if perdoruesi_ekziston is not None:
        lidhja.close()
        raise HTTPException(
            status_code=409,
            detail="Emri i perdoruesit ekziston"
        )
    kursori.execute(
        """
        INSERT INTO perdoruesit (emri_perdoruesit, fjalekalimi_hash)
        VALUES (?, ?)
        """,
        (perdoruesi.emri_perdoruesit, fjalekalimi_hash)
    )
    perdoruesi_id = kursori.lastrowid
    lidhja.commit()
    lidhja.close()
    return {
        "id": perdoruesi_id,
        "emri_perdoruesit": perdoruesi.emri_perdoruesit
    }

@app.post("/detyrat", status_code = 201, response_model=DetyraPergjigje, tags=["Detyrat"])
def krijo_detyrat(detyra: Detyra, perdoruesi_aktual: dict = Depends(merr_perdoruesin_aktual)):
    lidhja = merr_lidhjen()
    kursori = lidhja.cursor()
    kursori.execute(
        """
        INSERT INTO detyrat (titulli, perfunduar, perdoruesi_id) VALUES (?, ?, ?)
        """,
        (detyra.titulli, detyra.perfunduar, perdoruesi_aktual["id"])
    )
    detyra_id = kursori.lastrowid
    lidhja.commit()
    lidhja.close()
    return {
        "id": detyra_id,
        "titulli": detyra.titulli,
        "perfunduar": detyra.perfunduar
    }

@app.get("/detyrat", response_model=list[DetyraPergjigje], tags=["Detyrat"])
def shfaq_detyrat(perdoruesi_aktual: dict = Depends(merr_perdoruesin_aktual)):
    lidhja = merr_lidhjen()
    kursori = lidhja.cursor()
    kursori.execute(
        "SELECT * FROM detyrat WHERE perdoruesi_id = ?",
        (perdoruesi_aktual["id"],)
    )
    rreshtat = kursori.fetchall()
    detyrat_nga_db = []
    for rreshti in rreshtat:
        detyrat_nga_db.append(dict(rreshti))
    lidhja.close()
    return detyrat_nga_db

@app.get("/detyrat/{detyra_id}", response_model=DetyraPergjigje, tags=["Detyrat"])
def id_e_detyres(
    detyra_id: int,
    perdoruesi_aktual: dict = Depends(merr_perdoruesin_aktual)
    ):
    lidhja = merr_lidhjen()
    kursori = lidhja.cursor()
    kursori.execute(
        """
        SELECT * FROM detyrat
        WHERE id = ? AND perdoruesi_id = ?
        """,
        (detyra_id, perdoruesi_aktual["id"])
    )
    detyra = kursori.fetchone()
    lidhja.close()
    if detyra is None:
        raise HTTPException(status_code=404, detail="Detyra nuk u gjet")
    return dict(detyra)


@app.patch("/detyrat/{detyra_id}", response_model=DetyraPergjigje, tags=["Detyrat"])
def perditeso_detyren(
    detyra_id: int,
    ndryshimet: DetyraPerditesim,
    perdoruesi_aktual: dict = Depends(merr_perdoruesin_aktual)
    ):
    lidhja = merr_lidhjen()
    kursori = lidhja.cursor()
    kursori.execute(
        """
        SELECT * FROM detyrat
        WHERE id = ? AND perdoruesi_id = ?
        """,
        (detyra_id, perdoruesi_aktual["id"])
    )
    detyra = kursori.fetchone()
    if detyra is None:
        lidhja.close()
        raise HTTPException(status_code=404, detail="Detyra nuk u gjet")
    titulli_ri = ndryshimet.titulli
    if titulli_ri is None:
        titulli_ri = detyra["titulli"]
    perfunduar_ri = ndryshimet.perfunduar
    if perfunduar_ri is None:
        perfunduar_ri = detyra["perfunduar"]
    kursori.execute(
        """
        UPDATE detyrat
        SET titulli = ?, perfunduar = ? WHERE id = ? AND perdoruesi_id = ?
        """,
        (titulli_ri, perfunduar_ri, detyra_id, perdoruesi_aktual["id"])
    )
    lidhja.commit()
    lidhja.close()
    return {
        "id": detyra_id,
        "titulli": titulli_ri,
        "perfunduar": perfunduar_ri
    }

@app.delete("/detyrat/{detyra_id}", response_model=FshirjePergjigje, tags=["Detyrat"])
def fshij_detyren(
    detyra_id: int,
    perdoruesi_aktual: dict = Depends(merr_perdoruesin_aktual)
    ):
    lidhja = merr_lidhjen()
    kursori = lidhja.cursor()
    kursori.execute(
        """
        DELETE FROM detyrat WHERE id = ? AND perdoruesi_id = ?
        """,
        (detyra_id, perdoruesi_aktual["id"])
    )
    if kursori.rowcount == 0:
        lidhja.close()
        raise HTTPException(status_code=404, detail="Detyra nuk u gjet")
    lidhja.commit()
    lidhja.close()
    return {"message": "Detyra u fshi", "id": detyra_id}
