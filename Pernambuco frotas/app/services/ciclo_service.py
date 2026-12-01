"""Regras de cálculo dos ciclos preventivos e dos alertas operacionais."""

from datetime import date
from decimal import Decimal

from sqlalchemy import select

from app.extensions import db
from app.models import CicloPreventivo, Equipamento, Leitura, Parametro
from app.models.base import agora


_PARAMETROS_PADRAO = {
    "alerta_percentual": ("90", "Percentual do intervalo que inicia o alerta preventivo."),
    "sem_leitura_dias": ("7", "Dias sem leitura para alertar equipamento ativo."),
}


def _parametro_decimal(chave: str) -> Decimal:
    """Obtém um parâmetro do banco e inicializa seu padrão na primeira consulta."""
    padrao, descricao = _PARAMETROS_PADRAO[chave]
    parametro = db.session.get(Parametro, chave)
    if parametro is None:
        parametro = Parametro(chave=chave, valor=padrao, descricao=descricao)
        db.session.add(parametro)
        db.session.flush()
    try:
        valor = Decimal(parametro.valor)
    except Exception as exc:
        raise ValueError(f"O parâmetro {chave!r} deve conter um número válido.") from exc
    if valor <= 0:
        raise ValueError(f"O parâmetro {chave!r} deve ser maior que zero.")
    return valor


def calcular_ciclo(ciclo: CicloPreventivo, leitura_atual) -> dict:
    """Calcula progresso e situação usando o intervalo gravado no ciclo/plano."""
    base = Decimal(ciclo.leitura_base)
    intervalo = Decimal(ciclo.intervalo_aplicado)
    leitura = Decimal(leitura_atual)
    if intervalo <= 0:
        raise ValueError("O intervalo aplicado deve ser maior que zero.")

    percentual_alerta = _parametro_decimal("alerta_percentual")
    consumo = max(Decimal("0"), leitura - base)
    percentual = consumo * Decimal("100") / intervalo
    if percentual >= Decimal("100"):
        situacao = "vencida"
    elif percentual >= percentual_alerta:
        situacao = "alerta"
    else:
        situacao = "normal"
    return {
        "situacao": situacao,
        "leitura_base": base,
        "leitura_atual": leitura,
        "intervalo": intervalo,
        "consumo": consumo,
        "percentual": percentual,
        "proxima_leitura": base + intervalo,
        "unidade": ciclo.plano.tipo.unidade,
    }


def alertas_sem_leitura(hoje: date | None = None) -> list[Equipamento]:
    """Lista equipamentos ativos cuja última leitura válida venceu o prazo."""
    hoje = hoje or date.today()
    dias = int(_parametro_decimal("sem_leitura_dias"))
    equipamentos = db.session.scalars(
        select(Equipamento).where(Equipamento.ativo.is_(True))
    ).all()
    atrasados = []
    for equipamento in equipamentos:
        ultima = db.session.scalar(
            select(Leitura)
            .where(Leitura.equipamento_id == equipamento.id, Leitura.status == "valida")
            .order_by(Leitura.data_leitura.desc(), Leitura.id.desc())
            .limit(1)
        )
        if ultima is None or (hoje - ultima.data_leitura).days >= dias:
            atrasados.append(equipamento)
    return atrasados


def concluir_ciclo(
    ciclo: CicloPreventivo,
    tipo_manutencao: str,
    leitura_conclusao,
    data_conclusao: date,
) -> CicloPreventivo:
    """Conclui uma preventiva iniciando novo ciclo na leitura real informada.

    Conclusões corretivas preservam o marco preventivo e retornam o ciclo atual.
    A persistência da manutenção é responsabilidade do serviço de manutenção.
    """
    if tipo_manutencao not in {"preventiva", "corretiva"}:
        raise ValueError("tipo_manutencao deve ser 'preventiva' ou 'corretiva'.")
    if tipo_manutencao == "corretiva":
        return ciclo
    leitura = Decimal(leitura_conclusao)
    if leitura < 0:
        raise ValueError("A leitura de conclusão não pode ser negativa.")

    ciclo.status = "encerrado"
    ciclo.encerrado_em = agora()
    novo_ciclo = CicloPreventivo(
        equipamento_id=ciclo.equipamento_id,
        plano_id=ciclo.plano_id,
        leitura_base=leitura,
        data_base=data_conclusao,
        intervalo_aplicado=ciclo.intervalo_aplicado,
        status="aberto",
    )
    db.session.add(novo_ciclo)
    db.session.flush()
    return novo_ciclo
