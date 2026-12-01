from flask import Blueprint, jsonify, render_template

bp = Blueprint("main", __name__)


@bp.route("/")
def inicio():
    return render_template("main/inicio.html")


@bp.route("/saude")
def saude():
    return jsonify(status="ok")