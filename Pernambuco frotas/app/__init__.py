from flask import Flask

from app.extensions import db, migrate
from config import CHAVES_PROIBIDAS, Config


def create_app(config_class=Config):
    app = Flask(__name__)
    app.config.from_object(config_class)

    if app.config["APP_ENV"] == "production" and not app.config["TESTING"]:
        chave = app.config["SECRET_KEY"]
        if chave in CHAVES_PROIBIDAS or len(chave) < 32:
            raise RuntimeError(
                "SECRET_KEY ausente, padrão ou curta demais. Defina uma chave de "
                "pelo menos 32 caracteres no ambiente. Para gerar: "
                'python -c "import secrets; print(secrets.token_hex(32))"'
            )

    for pasta in (app.config["INSTANCE_DIR"], app.config["BACKUP_DIR"]):
        pasta.mkdir(parents=True, exist_ok=True)

    db.init_app(app)
    migrate.init_app(app, db, render_as_batch=True)

    from app import models  # noqa: F401  (registra as tabelas)

    from app.main.routes import bp as main_bp
    app.register_blueprint(main_bp)

    return app