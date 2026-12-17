import os
import sqlite3

DATABASE_PATH = os.getenv("DATABASE_PATH", "detyrat.db")

def merr_lidhjen():
    lidhja = sqlite3.connect(DATABASE_PATH)
    lidhja.row_factory = sqlite3.Row
    return lidhja