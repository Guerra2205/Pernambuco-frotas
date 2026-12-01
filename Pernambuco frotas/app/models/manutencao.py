from sqlalchemy import CheckConstraint, ForeignKey, Index, UniqueConstraint

from app.extensions import db
from app.models.base import agora


manutencao_planos = db.Table(
    "manutencao_planos",
    db.Column("manutencao_id", ForeignKey("manutencoes.id"), primary_key=True),
    db.Column("plano_id", ForeignKey("planos_preventivos.id"), primary_key=True),
)


class PlanoPreventivo(db.Model):
    __tablename__ = "planos_preventivos"
    __table_args__ = (CheckConstraint("intervalo > 0", name="intervalo_positivo"),)

    id = db.Column(db.Integer, primary_key=True)
    tipo_id = db.Column(ForeignKey("tipos_equipamento.id"), nullable=False)
    nome = db.Column(db.String(120), nullable=False)
    intervalo = db.Column(db.Numeric(12, 1), nullable=False)
    ativo = db.Column(db.Boolean, nullable=False, default=True)

    tipo = db.relationship("TipoEquipamento", back_populates="planos")
    ciclos = db.relationship("CicloPreventivo", back_populates="plano")
    coberturas_maiores = db.relationship(
        "PlanoCobertura", foreign_keys="PlanoCobertura.plano_maior_id",
        back_populates="plano_maior"
    )
    coberturas_menores = db.relationship(
        "PlanoCobertura", foreign_keys="PlanoCobertura.plano_menor_id",
        back_populates="plano_menor"
    )
    manutencoes = db.relationship(
        "Manutencao", secondary=manutencao_planos, back_populates="planos"
    )


class PlanoCobertura(db.Model):
    __tablename__ = "planos_cobertura"
    __table_args__ = (
        CheckConstraint("plano_maior_id <> plano_menor_id", name="planos_diferentes"),
        UniqueConstraint("plano_maior_id", "plano_menor_id"),
    )

    id = db.Column(db.Integer, primary_key=True)
    plano_maior_id = db.Column(ForeignKey("planos_preventivos.id"), nullable=False)
    plano_menor_id = db.Column(ForeignKey("planos_preventivos.id"), nullable=False)

    plano_maior = db.relationship(
        "PlanoPreventivo", foreign_keys=[plano_maior_id],
        back_populates="coberturas_maiores"
    )
    plano_menor = db.relationship(
        "PlanoPreventivo", foreign_keys=[plano_menor_id],
        back_populates="coberturas_menores"
    )


class CicloPreventivo(db.Model):
    __tablename__ = "ciclos_preventivos"
    __table_args__ = (
        CheckConstraint("status IN ('aberto','encerrado')", name="status_valido"),
        Index(
            "ix_ciclo_aberto_equipamento_plano", "equipamento_id", "plano_id",
            unique=True, sqlite_where=db.text("status = 'aberto'")
        ),
    )

    id = db.Column(db.Integer, primary_key=True)
    equipamento_id = db.Column(ForeignKey("equipamentos.id"), nullable=False)
    plano_id = db.Column(ForeignKey("planos_preventivos.id"), nullable=False)
    leitura_base = db.Column(db.Numeric(12, 1), nullable=False)
    data_base = db.Column(db.Date, nullable=False)
    intervalo_aplicado = db.Column(db.Numeric(12, 1), nullable=False)
    status = db.Column(db.String(15), nullable=False, default="aberto")
    encerrado_em = db.Column(db.DateTime)

    equipamento = db.relationship("Equipamento", back_populates="ciclos")
    plano = db.relationship("PlanoPreventivo", back_populates="ciclos")


class Manutencao(db.Model):
    __tablename__ = "manutencoes"

    id = db.Column(db.Integer, primary_key=True)
    equipamento_id = db.Column(ForeignKey("equipamentos.id"), nullable=False)
    data_manutencao = db.Column(db.Date, nullable=False)
    descricao = db.Column(db.Text, nullable=False)
    observacoes = db.Column(db.Text)
    criado_em = db.Column(db.DateTime, nullable=False, default=agora)

    equipamento = db.relationship("Equipamento", back_populates="manutencoes")
    itens = db.relationship("ManutencaoItem", back_populates="manutencao")
    planos = db.relationship(
        "PlanoPreventivo", secondary=manutencao_planos, back_populates="manutencoes"
    )


class ManutencaoItem(db.Model):
    __tablename__ = "manutencao_itens"

    id = db.Column(db.Integer, primary_key=True)
    manutencao_id = db.Column(ForeignKey("manutencoes.id"), nullable=False)
    descricao = db.Column(db.String(200), nullable=False)
    quantidade = db.Column(db.Numeric(12, 2), nullable=False, default=1)
    observacoes = db.Column(db.Text)

    manutencao = db.relationship("Manutencao", back_populates="itens")
