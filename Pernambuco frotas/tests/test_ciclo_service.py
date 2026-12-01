from datetime import date, timedelta
from decimal import Decimal

from app.extensions import db
from app.models import (
    CicloPreventivo,
    Equipamento,
    Leitura,
    Perfil,
    PlanoPreventivo,
    TipoEquipamento,
    Usuario,
)
from app.services.ciclo_service import alertas_sem_leitura, calcular_ciclo, concluir_ciclo


def criar_ciclo(app, categoria, unidade, intervalo, leitura_base="0"):
    perfil = Perfil(nome=f"Admin {categoria}")
    usuario = Usuario(
        nome_usuario=f"admin_{categoria}", nome_completo="Admin", senha_hash="x", perfil=perfil
    )
    tipo = TipoEquipamento(nome=f"Tipo {categoria}", categoria=categoria, unidade=unidade)
    equipamento = Equipamento(codigo=f"EQ-{categoria}", nome="Equipamento", tipo=tipo)
    plano = PlanoPreventivo(tipo=tipo, nome="Plano", intervalo=Decimal(intervalo))
    ciclo = CicloPreventivo(
        equipamento=equipamento,
        plano=plano,
        leitura_base=Decimal(leitura_base),
        data_base=date(2026, 1, 1),
        intervalo_aplicado=Decimal(intervalo),
    )
    db.session.add_all([perfil, usuario, tipo, equipamento, plano, ciclo])
    db.session.commit()
    return usuario, equipamento, plano, ciclo


def test_intervalo_500_horas_vem_do_plano_no_banco(app):
    _, _, _, ciclo = criar_ciclo(app, "maquina", "h", "500")
    resultado = calcular_ciclo(ciclo, "450")
    assert resultado["intervalo"] == Decimal("500.0")
    assert resultado["situacao"] == "alerta"


def test_intervalo_10000_km_vem_do_plano_no_banco(app):
    _, _, _, ciclo = criar_ciclo(app, "caminhao", "km", "10000")
    resultado = calcular_ciclo(ciclo, "9000")
    assert resultado["intervalo"] == Decimal("10000.0")
    assert resultado["situacao"] == "alerta"


def test_alerta_inicia_em_90_porcento(app):
    _, _, _, ciclo = criar_ciclo(app, "maquina", "h", "500")
    assert calcular_ciclo(ciclo, "449.9")["situacao"] == "normal"
    assert calcular_ciclo(ciclo, "450")["situacao"] == "alerta"


def test_vencimento_inicia_em_100_porcento(app):
    _, _, _, ciclo = criar_ciclo(app, "maquina", "h", "500")
    assert calcular_ciclo(ciclo, "499.9")["situacao"] == "alerta"
    assert calcular_ciclo(ciclo, "500")["situacao"] == "vencida"


def test_preventiva_inicia_novo_ciclo_na_leitura_real_de_conclusao(app):
    _, equipamento, plano, ciclo = criar_ciclo(app, "maquina", "h", "500", "100")
    novo = concluir_ciclo(ciclo, "preventiva", "637.5", date(2026, 2, 1))
    assert ciclo.status == "encerrado"
    assert novo.leitura_base == Decimal("637.5")
    assert novo.data_base == date(2026, 2, 1)
    assert novo.equipamento_id == equipamento.id
    assert novo.plano_id == plano.id
    assert novo.intervalo_aplicado == Decimal("500.0")


def test_corretiva_nao_reinicia_ciclo(app):
    _, _, _, ciclo = criar_ciclo(app, "maquina", "h", "500", "100")
    novo = concluir_ciclo(ciclo, "corretiva", "637.5", date(2026, 2, 1))
    assert novo is ciclo
    assert ciclo.status == "aberto"
    assert ciclo.leitura_base == Decimal("100.0")
    assert db.session.query(CicloPreventivo).count() == 1


def test_alerta_equipamento_ativo_sem_leitura_ha_sete_dias(app):
    _, antigo, _, _ = criar_ciclo(app, "maquina", "h", "500")
    _, recente, _, _ = criar_ciclo(app, "caminhao", "km", "10000")
    usuario = db.session.query(Usuario).filter_by(nome_usuario="admin_maquina").one()
    db.session.add_all(
        [
            Leitura(
                equipamento_id=antigo.id,
                valor=Decimal("1"),
                data_leitura=date(2026, 3, 1),
                registrado_por_id=usuario.id,
            ),
            Leitura(
                equipamento_id=recente.id,
                valor=Decimal("1"),
                data_leitura=date(2026, 3, 5),
                registrado_por_id=usuario.id,
            ),
        ]
    )
    db.session.commit()
    resultado = alertas_sem_leitura(date(2026, 3, 8))
    assert [equip.codigo for equip in resultado] == [antigo.codigo]


def test_equipamento_ativo_sem_nenhuma_leitura_gera_alerta(app):
    _, equipamento, _, _ = criar_ciclo(app, "maquina", "h", "500")
    assert alertas_sem_leitura(date.today()) == [equipamento]
