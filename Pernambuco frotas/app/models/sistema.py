from app.extensions import db
from app.models.base import agora


class Parametro(db.Model):
    __tablename__ = "parametros"

    chave = db.Column(db.String(60), primary_key=True)
    valor = db.Column(db.String(200), nullable=False)
    descricao = db.Column(db.String(200))
    atualizado_em = db.Column(db.DateTime, nullable=False, default=agora, onupdate=agora)
    atualizado_por_id = db.Column(db.ForeignKey("usuarios.id"))


class Auditoria(db.Model):
    __tablename__ = "auditoria"
    __table_args__ = (db.Index("ix_auditoria_entidade", "entidade", "entidade_id"),)

    id = db.Column(db.Integer, primary_key=True)
    usuario_id = db.Column(db.ForeignKey("usuarios.id"))  # vazio em login inválido
    acao = db.Column(db.String(60), nullable=False)
    entidade = db.Column(db.String(60))
    entidade_id = db.Column(db.Integer)
    antes = db.Column(db.JSON)
    depois = db.Column(db.JSON)
    ip = db.Column(db.String(45))
    criado_em = db.Column(db.DateTime, nullable=False, default=agora, index=True)


class Importacao(db.Model):
    """Estrutura prevista para importar planilhas (sem tela por enquanto)."""

    __tablename__ = "importacoes"

    id = db.Column(db.Integer, primary_key=True)
    arquivo_nome = db.Column(db.String(200), nullable=False)
    usuario_id = db.Column(db.ForeignKey("usuarios.id"), nullable=False)
    resumo = db.Column(db.JSON)
    criado_em = db.Column(db.DateTime, nullable=False, default=agora)