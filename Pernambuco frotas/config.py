import os
from datetime import timedelta
from pathlib import Path

from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent
load_dotenv(BASE_DIR / ".env")

SECRET_KEY_DEV = "chave-apenas-para-desenvolvimento"
CHAVES_PROIBIDAS = {SECRET_KEY_DEV, "troque-por-uma-chave-longa-e-aleatoria"}


class Config:
    APP_ENV = os.environ.get("APP_ENV", "production").lower()
    SECRET_KEY = os.environ.get("SECRET_KEY") or SECRET_KEY_DEV
    INSTANCE_DIR = BASE_DIR / "instance"
    BACKUP_DIR = Path(os.environ.get("BACKUP_DIR", BASE_DIR / "backups"))
    BACKUP_RETENCAO_DIAS = int(os.environ.get("BACKUP_RETENCAO_DIAS", "30"))
    SQLALCHEMY_DATABASE_URI = os.environ.get(
        "DATABASE_URL", "sqlite:///" + (INSTANCE_DIR / "frota.db").as_posix()
    )
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = "Lax"
    PERMANENT_SESSION_LIFETIME = timedelta(hours=8)


class TestConfig(Config):
    TESTING = True
    APP_ENV = "development"
    SECRET_KEY = "teste"
    SQLALCHEMY_DATABASE_URI = "sqlite:///:memory:"
    WTF_CSRF_ENABLED = False