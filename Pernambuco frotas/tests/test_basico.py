import pytest

from app import create_app
from config import TestConfig


def criar_cliente():
    return create_app(TestConfig).test_client()


def test_saude():
    resposta = criar_cliente().get("/saude")
    assert resposta.status_code == 200
    assert resposta.get_json() == {"status": "ok"}


def test_pagina_inicial_em_portugues():
    resposta = criar_cliente().get("/")
    assert resposta.status_code == 200
    assert "Pernambuco Frota" in resposta.get_data(as_text=True)


class ProducaoChaveFraca(TestConfig):
    TESTING = False
    APP_ENV = "production"
    SECRET_KEY = "curta"


class ProducaoChaveForte(TestConfig):
    TESTING = False
    APP_ENV = "production"
    SECRET_KEY = "x" * 40


def test_producao_recusa_chave_fraca():
    with pytest.raises(RuntimeError):
        create_app(ProducaoChaveFraca)


def test_producao_aceita_chave_forte():
    assert create_app(ProducaoChaveForte) is not None