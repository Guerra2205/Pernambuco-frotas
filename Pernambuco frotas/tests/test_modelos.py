from datetime import date
from decimal import Decimal

import pytest
from sqlalchemy.exc import IntegrityError

from app.extensions import db
from app.models import (
    CicloPreventivo,
    Equipamento,
    Leitura,
    Perfil,
    PlanoCobertura,
    PlanoPreventivo,
    TipoEquipamento,
    Usuario,
)


@pytest.fixture()
def base(app):
    perfil = Perfil(nome="Administrador")
    usuario = Usuario(nome_usuario="admin", nome_completo="Admin", senha_hash="x", perfil=perfil)
    tipo = TipoEquipamento(nome="Escavadeira", categoria="maquina", unidade="h")
    equip = Equipamento(codigo="ESC-01", nome="Escavadeira 01", tipo=tipo)
    p500 = PlanoPreventivo(tipo=tipo, nome="Revisão 500 h", intervalo=Decimal("500"))
    p250 = PlanoPreventivo(tipo=tipo, nome="Revisão 250 h", intervalo=Decimal("250"))
    db.session.add_all([perfil, usuario, tipo, equip, p500, p250])
    db.session.commit()
    return {"usuario": usuario, "equip": equip, "p500": p500, "p250": p250}


def leitura(b, valor, **extra):
    return Leitura(
        equipamento_id=b["equip"].id,
        valor=Decimal(valor),
        data_leitura=date(2026, 1, 10),
        origem=extra.pop("origem", "manual"),
        registrado_por_id=b["usuario"].id,
        **extra,
    )


def ciclo(b, plano, status="aberto"):
    return CicloPreventivo(
        equipamento_id=b["equip"].id,
        plano_id=plano.id,
        leitura_base=Decimal("0"),
        data_base=date(2026, 1, 1),
        intervalo_aplicado=plano.intervalo,
        status=status,
    )


def falha_ao_gravar():
    with pytest.raises(IntegrityError):
        db.session.commit()
    db.session.rollback()


def test_nome_usuario_unico(base):
    db.session.add(Usuario(nome_usuario="admin", nome_completo="Outro", senha_hash="x", perfil_id=1))
    falha_ao_gravar()


def test_leitura_negativa_recusada(base):
    db.session.add(leitura(base, "-1"))
    falha_ao_gravar()


def test_correcao_sem_justificativa_ou_autorizacao_recusada(base):
    original = leitura(base, "100")
    db.session.add(original)
    db.session.commit()
    db.session.add(leitura(base, "90", origem="correcao", substitui_leitura_id=original.id))
    falha_ao_gravar()


def test_correcao_valida_e_leitura_so_corrigida_uma_vez(base):
    original = leitura(base, "100")
    db.session.add(original)
    db.session.commit()
    dados = dict(
        origem="correcao",
        substitui_leitura_id=original.id,
        justificativa="Erro de digitação",
        autorizado_por_id=base["usuario"].id,
    )
    db.session.add(leitura(base, "90", **dados))
    db.session.commit()  # primeira correção é aceita
    db.session.add(leitura(base, "95", **dados))
    falha_ao_gravar()  # segunda correção da mesma leitura é recusada


def test_origem_correcao_exige_leitura_original(base):
    db.session.add(leitura(base, "90", origem="correcao"))
    falha_ao_gravar()


def test_so_um_ciclo_aberto_por_equipamento_e_plano(base):
    db.session.add(ciclo(base, base["p500"]))
    db.session.commit()
    db.session.add(ciclo(base, base["p500"]))
    falha_ao_gravar()


def test_ciclo_encerrado_nao_bloqueia_novo_ciclo_aberto(base):
    from app.models.base import agora

    antigo = ciclo(base, base["p500"], status="encerrado")
    antigo.encerrado_em = agora()
    db.session.add_all([antigo, ciclo(base, base["p500"])])
    db.session.commit()


def test_planos_diferentes_podem_ter_ciclos_abertos_ao_mesmo_tempo(base):
    db.session.add_all([ciclo(base, base["p500"]), ciclo(base, base["p250"])])
    db.session.commit()


def test_plano_nao_cobre_a_si_mesmo(base):
    db.session.add(PlanoCobertura(plano_maior_id=base["p500"].id, plano_menor_id=base["p500"].id))
    falha_ao_gravar()


def test_cobertura_500_sobre_250_aceita(base):
    db.session.add(PlanoCobertura(plano_maior_id=base["p500"].id, plano_menor_id=base["p250"].id))
    db.session.commit()