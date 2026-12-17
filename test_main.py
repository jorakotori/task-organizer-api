import os
import sqlite3
import pytest

os.environ["DATABASE_PATH"] = "test_detyrat.db"

from fastapi.testclient import TestClient
from app.main import app, password_hash

@pytest.fixture(autouse=True)

def pergatit_databazen_e_testit():
    lidhja = sqlite3.connect("test_detyrat.db")
    kursori = lidhja.cursor()
    kursori.execute(
        """
        CREATE TABLE IF NOT EXISTS perdoruesit (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            emri_perdoruesit TEXT NOT NULL UNIQUE,
            fjalekalimi_hash TEXT NOT NULL
        )
        """
    )
    kursori.execute(
        """
        CREATE TABLE IF NOT EXISTS detyrat (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            titulli TEXT NOT NULL,
            perfunduar INTEGER NOT NULL DEFAULT 0,
            perdoruesi_id INTEGER REFERENCES perdoruesit(id)
        )
        """
    )
    kursori.execute("DELETE FROM detyrat")
    kursori.execute("DELETE FROM perdoruesit")
    fjalekalimi_hash = password_hash.hash("mesimi123")
    kursori.execute(
        """
        INSERT INTO perdoruesit (emri_perdoruesit, fjalekalimi_hash)
        VALUES (?, ?)
        """,
        ("jora", fjalekalimi_hash)
    )
    fjalekalimi_hash_ana = password_hash.hash("mesimi456")
    kursori.execute(
        """
        INSERT INTO perdoruesit (emri_perdoruesit, fjalekalimi_hash)
        VALUES (?, ?)
        """,
        ("ana", fjalekalimi_hash_ana)
    )
    lidhja.commit()
    lidhja.close()

client = TestClient(app)

@pytest.fixture
def headers_jora():
    pergjigjja_hyrjes = client.post(
        "/hyr",
        json={
            "emri_perdoruesit": "jora",
            "fjalekalimi": "mesimi123"
        }
    )
    assert pergjigjja_hyrjes.status_code == 200
    token = pergjigjja_hyrjes.json()["access_token"]
    return {
          "Authorization": f"Bearer {token}"
    }

@pytest.fixture
def headers_ana():
    pergjigjja_hyrjes = client.post(
        "/hyr",
        json={
            "emri_perdoruesit": "ana",
            "fjalekalimi": "mesimi456"
        }
    )
    assert pergjigjja_hyrjes.status_code == 200
    token = pergjigjja_hyrjes.json()["access_token"]
    return {
          "Authorization": f"Bearer {token}"
    }

def test_root():
    pergjigjja = client.get("/")
    assert pergjigjja.status_code == 200
    assert pergjigjja.json() == {
        "message": "API per Menaxhimin e Detyrave",
        "version": "1.0.0",
        "docs": "/docs"
    }

def test_profili_pa_token():
    pergjigjja = client.get("/profili")
    assert pergjigjja.status_code == 401
    assert pergjigjja.json() == {
        "detail": "Not authenticated"
    }

def test_hyrje_me_fjalekalim_gabim():
    pergjigjja = client.post(
        "/hyr",
        json={
            "emri_perdoruesit": "jora",
            "fjalekalimi": "gabim123"
        }
    )

    assert pergjigjja.status_code == 401
    assert pergjigjja.json() == {
        "detail": "Emri ose fjalekalimi eshte i pasakte"
    }

def test_hyrje_suksesshme():
    pergjigjja = client.post(
        "/hyr",
        json={
            "emri_perdoruesit": "jora",
            "fjalekalimi": "mesimi123"
        }
    )

    assert pergjigjja.status_code == 200
    te_dhenat = pergjigjja.json()
    assert "access_token" in te_dhenat
    assert te_dhenat["token_type"] == "bearer"

def test_profili_me_token(headers_jora):
    pergjigjja_profilit = client.get(
        "/profili",
        headers=headers_jora
    )
    assert pergjigjja_profilit.status_code == 200
    assert pergjigjja_profilit.json()["emri_perdoruesit"] == "jora"

def test_profili_me_token_te_pavlefshem():
    headers = {
        "Authorization": "Bearer token-i-rreme"
    }
    pergjigjja = client.get(
        "/profili",
        headers=headers
    )
    assert pergjigjja.status_code == 401
    assert pergjigjja.json() == {
        "detail": "Token i pavlefshem ose i skaduar"
    }

def test_shfaq_detyrat_me_token(headers_jora):
    pergjigjja = client.get(
        "/detyrat",
        headers=headers_jora
    )
    assert pergjigjja.status_code == 200
    assert isinstance(pergjigjja.json(), list)

def test_krijo_perditeso_dhe_fshij_detyren(headers_jora):
    pergjigjja = client.post(
        "/detyrat",
        json={
            "titulli": "Detyre testuese",
            "perfunduar": False
        },
        headers=headers_jora
    )
    assert pergjigjja.status_code == 201
    te_dhenat = pergjigjja.json()
    assert te_dhenat["titulli"] == "Detyre testuese"
    assert te_dhenat["perfunduar"] is False
    assert "id" in te_dhenat
    detyra_id = te_dhenat["id"]
    pergjigjja_patch = client.patch(
        f"/detyrat/{detyra_id}",
        json={"perfunduar": True},
        headers=headers_jora
    )
    assert pergjigjja_patch.status_code == 200
    assert pergjigjja_patch.json()["perfunduar"] is True
    pergjigjja_delete = client.delete(
        f"/detyrat/{detyra_id}",
        headers=headers_jora
    )
    assert pergjigjja_delete.status_code == 200
    assert pergjigjja_delete.json()["message"] == "Detyra u fshi"
    assert pergjigjja_delete.json()["id"] == detyra_id
    pergjigjja_pas_fshirjes = client.get(
        f"/detyrat/{detyra_id}",
        headers=headers_jora
    )
    assert pergjigjja_pas_fshirjes.status_code == 404
    assert pergjigjja_pas_fshirjes.json() == {
        "detail": "Detyra nuk u gjet"
    }

def test_perdoruesi_nuk_lexon_detyren_e_tjetrit(
        headers_jora,
        headers_ana
):
    pergjigjja_krijimit = client.post(
        "/detyrat",
        json={
            "titulli": "Detyra private e Jores",
            "perfunduar": False
        },
        headers=headers_jora
    )
    assert pergjigjja_krijimit.status_code == 201
    detyra_id = pergjigjja_krijimit.json()["id"]
    pergjigjja_anes = client.get(
        f"/detyrat/{detyra_id}",
        headers=headers_ana
    )
    assert pergjigjja_anes.status_code == 404
    assert pergjigjja_anes.json() == {
        "detail": "Detyra nuk u gjet"
    }

@pytest.mark.parametrize(
      ("titulli", "lloji_gabimit"),
      [
          ("", "string_too_short"),
          ("   ", "string_too_short"),
          ("a" * 101, "string_too_long"),
      ]
)
def test_krijo_detyre_me_titull_te_pavlefshem(headers_jora, titulli, lloji_gabimit):
    pergjigjja = client.post(
        "/detyrat",
        json={
            "titulli": titulli,
            "perfunduar": False
        },
        headers=headers_jora
    )
    assert pergjigjja.status_code == 422
    te_dhenat = pergjigjja.json()
    assert te_dhenat["detail"][0]["type"] == lloji_gabimit
    assert te_dhenat["detail"][0]["loc"] == ["body", "titulli"]

def test_krijo_detyre_pa_token():
    pergjigjja = client.post(
        "/detyrat",
        json={
            "titulli": "Detyre pa token",
            "perfunduar": False
        }
    )
    assert pergjigjja.status_code == 401
    assert pergjigjja.json() == {
        "detail": "Not authenticated"
    }