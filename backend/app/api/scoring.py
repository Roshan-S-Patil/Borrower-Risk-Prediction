"""Scoring endpoints (plan days 9-11): score one borrower, trigger score-all."""

from flask import Blueprint, jsonify

bp = Blueprint("scoring", __name__)


@bp.post("/score")
def score_one():
    return jsonify(error="not implemented"), 501


@bp.post("/score-all")
def score_all():
    return jsonify(error="not implemented"), 501
