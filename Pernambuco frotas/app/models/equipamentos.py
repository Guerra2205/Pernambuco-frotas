from sqlalchemy import CheckConstraint, Index, UniqueConstraint

from app.extensions import db
from app.models.base import agora


class TipoEquipamento(db.Model):
    __tablename__ = "tipos_equipamento"
    __table_args__ = (
        CheckConstraint("categoria IN ('maquina','caminhao')", name="categoria_valida"),
        CheckConstraint("unidade IN ('h','km')", name="unidade_valida"),
    )

    id = db.Column(db.Integer, primary_key=True)
    nome = db.Column(db.String(80), unique=True, nullable=False)
    categoria = db.Column(db.String(20), nullable=False)  # maquina | caminhao
    unidade = db.Column(db.String(5), nullable=False)  # h | km
    ativo = db.Column(db.Boolean, nullable=False, default=True)

    equipamentos = db.relationship("Equipamento", back_populates="tipo")
    planos = db.relationship("PlanoPreventivo", back_populates="tipo")


class Equipamento(db.Model):
    __tablename__ = "equipamentos"
    __table_args__ = (
        CheckConstraint(
            "status IN ('operando','em_manutencao','parado')", name="status_valido"
        ),
        CheckConstraint(
            "ativo OR motivo_desativacao IS NOT NULL", name="desativacao_com_motivo"
        ),
    )

    id = db.Column(db.Integer, primary_key=True)
    codigo = db.Column(db.String(40), unique=True, nullable=False)
    nome = db.Column(db.String(120), nullable=False)
    tipo_id = db.Column(db.ForeignKey("tipos_equipamento.id"), nullable=False)
    marca = db.Column(db.String(80))
    modelo = db.Column(db.String(80))
    ano_fabricacao = db.Column(db.Integer)
    identificacao = db.Column(db.String(60))  # placa ou número de série
    observacoes = db.Column(db.Text)
    status = db.Column(db.String(20), nullable=False, default="operando")
    ativo = db.Column(db.Boolean, nullable=False, default=True)
    motivo_desativacao = db.Column(db.Text)
    desativado_em = db.Column(db.DateTime)
    criado_em = db.Column(db.DateTime, nullable=False, default=agora)

    tipo = db.relationship("TipoEquipamento", back_populates="equipamentos")
    leituras = db.relationship("Leitura", back_populates="equipamento")
    ciclos = db.relationship("CicloPreventivo", back_populates="equipamento")
    manutencoes = db.relationship("Manutencao", back_populates="equipamento")


class Leitura(db.Model):
    """Leitura de horímetro/km. Nunca é editada nem apagada: correção = nova linha."""

    __tablename__ = "leituras"
    __table_args__ = (
        CheckConstraint("valor >= 0", name="valor_nao_negativo"),
        CheckConstraint(
            "origem IN ('manual','importacao','manutencao','correcao')",
            name="origem_valida",
        ),
        CheckConstraint("status IN ('valida','substituida')", name="status_valido"),
        CheckConstraint(
            "origem <> 'correcao' OR substitui_leitura_id IS NOT NULL",
            name="correcao_referencia_original",
        ),
        CheckConstraint(
            "substitui_leitura_id IS NULL OR "
            "(justificativa IS NOT NULL AND autorizado_por_id IS NOT NULL)",
            name="correcao_com_justificativa_e_autorizacao",
        ),
        UniqueConstraint("substitui_leitura_id"),  # uma leitura só é corrigida uma vez
        Index("ix_leituras_equipamento_data", "equipamento_id", "data_leitura", "id"),
    )

    id = db.Column(db.Integer, primary_key=True)
    equipamento_id = db.Column(db.ForeignKey("equipamentos.id"), nullable=False)
    valor = db.Column(db.Numeric(12, 1), nullable=False)
    data_leitura = db.Column(db.Date, nullable=False)  # data da medição
    origem = db.Column(db.String(20), nullable=False, default="manual")
    status = db.Column(db.String(15), nullable=False, default="valida")
    registrado_por_id = db.Column(db.ForeignKey("usuarios.id"), nullable=False)
    registrado_em = db.Column(db.DateTime, nullable=False, default=agora)
    substitui_leitura_id = db.Column(db.ForeignKey("leituras.id"))
    justificativa = db.Column(db.Text)
    autorizado_por_id = db.Column(db.ForeignKey("usuarios.id"))

    equipamento = db.relationship("Equipamento", back_populates="leituras")
    registrado_por = db.relationship("Usuario", foreign_keys=[registrado_por_id])
    autorizado_por = db.relationship("Usuario", foreign_keys=[autorizado_por_id])