from app.extensions import db
from app.models.base import agora

perfis_permissoes = db.Table(
    "perfis_permissoes",
    db.Column("perfil_id", db.ForeignKey("perfis.id"), primary_key=True),
    db.Column("permissao_id", db.ForeignKey("permissoes.id"), primary_key=True),
)


class Perfil(db.Model):
    __tablename__ = "perfis"

    id = db.Column(db.Integer, primary_key=True)
    nome = db.Column(db.String(50), unique=True, nullable=False)
    descricao = db.Column(db.String(200))

    permissoes = db.relationship(
        "Permissao", secondary=perfis_permissoes, back_populates="perfis"
    )
    usuarios = db.relationship("Usuario", back_populates="perfil")


class Permissao(db.Model):
    __tablename__ = "permissoes"

    id = db.Column(db.Integer, primary_key=True)
    codigo = db.Column(db.String(60), unique=True, nullable=False)
    descricao = db.Column(db.String(200))

    perfis = db.relationship(
        "Perfil", secondary=perfis_permissoes, back_populates="permissoes"
    )


class Usuario(db.Model):
    __tablename__ = "usuarios"

    id = db.Column(db.Integer, primary_key=True)
    nome_usuario = db.Column(db.String(40), unique=True, nullable=False)
    nome_completo = db.Column(db.String(120), nullable=False)
    email = db.Column(db.String(120), unique=True)
    senha_hash = db.Column(db.String(255), nullable=False)
    perfil_id = db.Column(db.ForeignKey("perfis.id"), nullable=False)
    ativo = db.Column(db.Boolean, nullable=False, default=True)
    ultimo_acesso = db.Column(db.DateTime)
    criado_em = db.Column(db.DateTime, nullable=False, default=agora)

    perfil = db.relationship("Perfil", back_populates="usuarios")