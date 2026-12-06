"""Borrower detail endpoints: latest prediction and top reasons."""

from flask import Blueprint, jsonify

bp = Blueprint("borrowers", __name__)


@bp.get("/<borrower_id>")
def get_borrower(borrower_id: str):
    return jsonify(error="not implemented"), 501
