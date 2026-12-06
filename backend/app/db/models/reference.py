"""Reference / master data: sectors, groups, borrowers, instruments, funds, factor catalog."""

from app.db.models._base import created_at, num
from app.extensions import db


class Sector(db.Model):
    __tablename__ = "sectors"
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(128), nullable=False, unique=True)


class IssuerGroup(db.Model):
    """Business group / conglomerate, used for single-group exposure."""

    __tablename__ = "issuer_groups"
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(128), nullable=False, unique=True)


class Borrower(db.Model):
    __tablename__ = "borrowers"
    id = db.Column(db.Integer, primary_key=True)
    borrower_code = db.Column(db.String(64), nullable=False, unique=True)
    name = db.Column(db.String(256), nullable=False)
    sector_id = db.Column(db.Integer, db.ForeignKey("sectors.id"), index=True)
    issuer_group_id = db.Column(db.Integer, db.ForeignKey("issuer_groups.id"), index=True)
    is_lender = db.Column(db.Boolean, default=False, nullable=False)  # enables lender-only factors
    country = db.Column(db.String(64))
    status = db.Column(db.String(16), default="active", nullable=False)  # active / defaulted / inactive
    created_at = created_at()


class Instrument(db.Model):
    __tablename__ = "instruments"
    id = db.Column(db.Integer, primary_key=True)
    isin = db.Column(db.String(32), nullable=False, unique=True)
    borrower_id = db.Column(db.Integer, db.ForeignKey("borrowers.id"), nullable=False, index=True)
    instrument_type = db.Column(db.String(32))  # NCD, CP, bond, loan ...
    seniority = db.Column(db.String(32))  # senior / subordinated
    is_secured = db.Column(db.Boolean)
    coupon_pct = num(9, 4)
    issue_date = db.Column(db.Date)
    maturity_date = db.Column(db.Date)  # residual maturity is derived
    call_date = db.Column(db.Date)
    put_date = db.Column(db.Date)
    currency = db.Column(db.String(3), default="INR")


class Fund(db.Model):
    __tablename__ = "funds"
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(256), nullable=False, unique=True)
    category = db.Column(db.String(64))


class FactorDefinition(db.Model):
    """Catalog of risk factors with expert weights; drives the expert scorecard."""

    __tablename__ = "factor_definitions"
    code = db.Column(db.String(64), primary_key=True)
    category = db.Column(db.String(32), nullable=False)  # borrower / instrument / fund / macro / sector / event
    term = db.Column(db.String(128), nullable=False)
    unit = db.Column(db.String(16))  # x, pct, bps, flag, score, years, notches ...
    weight = db.Column(db.Integer, nullable=False)  # 1-10
    direction = db.Column(db.String(24), nullable=False)  # higher_is_riskier / lower_is_riskier / flag
    red_flag_threshold = num(18, 4)
    applies_to = db.Column(db.String(16), default="all", nullable=False)  # all / lender
    source_column = db.Column(db.String(128))  # table.column or "derived:<formula>"
    description = db.Column(db.Text)
