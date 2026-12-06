"""Ranked risk table endpoint (plan day 12)."""

from flask import Blueprint, jsonify

bp = Blueprint("risk", __name__)


@bp.get("/ranked")
def ranked():
    return jsonify(error="not implemented"), 501
