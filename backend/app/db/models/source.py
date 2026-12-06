"""Source / factor data. Every row carries available_date for point-in-time correctness."""

from app.db.models._base import available_date, created_at, num
from app.extensions import db


class BorrowerFinancials(db.Model):
    __tablename__ = "borrower_financials"
    id = db.Column(db.Integer, primary_key=True)
    borrower_id = db.Column(db.Integer, db.ForeignKey("borrowers.id"), nullable=False)
    period_end_date = db.Column(db.Date, nullable=False)
    available_date = available_date()  # filing / results date
    debt_to_ebitda = num()
    interest_coverage = num()
    st_debt_to_cash = num()  # short-term debt due in 12 months / cash
    cfo_to_ebitda_pct = num()
    related_party_pct_revenue = num()
    ebitda_margin_pct = num()  # trend derived across periods
    revenue_growth_yoy_pct = num()
    auditor_qualified_opinion = db.Column(db.Boolean)
    # lenders only
    gross_npa_pct = num()
    capital_adequacy_pct = num()
    alm_gap_1y_pct = num()
    st_wholesale_funding_pct = num()
    __table_args__ = (db.UniqueConstraint("borrower_id", "period_end_date"),)


class BorrowerMarketData(db.Model):
    __tablename__ = "borrower_market_data"
    id = db.Column(db.Integer, primary_key=True)
    borrower_id = db.Column(db.Integer, db.ForeignKey("borrowers.id"), nullable=False)
    as_of_date = db.Column(db.Date, nullable=False)
    available_date = available_date()
    equity_price = num()  # 3-month drawdown derived
    promoter_pledged_pct = num()
    __table_args__ = (db.UniqueConstraint("borrower_id", "as_of_date"),)


class CreditRating(db.Model):
    """One row per rating action. instrument_id is null for an issuer rating."""

    __tablename__ = "credit_ratings"
    id = db.Column(db.Integer, primary_key=True)
    borrower_id = db.Column(db.Integer, db.ForeignKey("borrowers.id"), nullable=False, index=True)
    instrument_id = db.Column(db.Integer, db.ForeignKey("instruments.id"), index=True)
    agency = db.Column(db.String(32), nullable=False)
    rating = db.Column(db.String(16), nullable=False)  # AAA, AA+, ..., D
    rating_notch = db.Column(db.Integer, nullable=False)  # AAA=1 ... D=highest; change derived
    outlook = db.Column(db.String(16))  # positive / stable / negative / developing
    watch = db.Column(db.String(16))  # watch_positive / watch_negative / none
    action_type = db.Column(db.String(16))  # assigned / upgrade / downgrade / affirm / default / withdrawn
    action_date = db.Column(db.Date, nullable=False, index=True)
    available_date = available_date()
    rationale_text = db.Column(db.Text)
    rationale_tone_score = num(6, 4)  # -1 (cautious) .. 1 (positive)


class InstrumentMarketData(db.Model):
    __tablename__ = "instrument_market_data"
    id = db.Column(db.Integer, primary_key=True)
    instrument_id = db.Column(db.Integer, db.ForeignKey("instruments.id"), nullable=False)
    as_of_date = db.Column(db.Date, nullable=False)
    available_date = available_date()
    price = num()
    ytm_pct = num()
    spread_bps = num()  # spread over govt bond; 1-month change derived
    modified_duration = num()
    collateral_cover = num()
    trading_days_per_month = db.Column(db.Integer)
    bid_ask_bps = num()
    __table_args__ = (db.UniqueConstraint("instrument_id", "as_of_date"),)


class BorrowerEvent(db.Model):
    """Discrete events: insolvency/legal case, auditor resignation, delayed filing, CFO/key mgmt exit ..."""

    __tablename__ = "borrower_events"
    id = db.Column(db.Integer, primary_key=True)
    borrower_id = db.Column(db.Integer, db.ForeignKey("borrowers.id"), nullable=False, index=True)
    event_type = db.Column(db.String(48), nullable=False, index=True)
    event_date = db.Column(db.Date, nullable=False)
    available_date = available_date()
    days_late = db.Column(db.Integer)  # for delayed_filing
    severity = db.Column(db.String(16))  # low / medium / high
    description = db.Column(db.Text)
    source = db.Column(db.String(128))
    created_at = created_at()


class NewsSentiment(db.Model):
    __tablename__ = "news_sentiment"
    id = db.Column(db.Integer, primary_key=True)
    borrower_id = db.Column(db.Integer, db.ForeignKey("borrowers.id"), nullable=False, index=True)
    published_at = db.Column(db.DateTime, nullable=False, index=True)
    source = db.Column(db.String(128))
    headline = db.Column(db.Text)
    url = db.Column(db.Text)
    sentiment_score = num(6, 4)  # -1 .. 1


class SectorMetrics(db.Model):
    __tablename__ = "sector_metrics"
    id = db.Column(db.Integer, primary_key=True)
    sector_id = db.Column(db.Integer, db.ForeignKey("sectors.id"), nullable=False)
    as_of_date = db.Column(db.Date, nullable=False)
    available_date = available_date()
    default_rate_trailing_pct = num()
    downgrade_upgrade_ratio = num()
    adverse_regulatory_change = db.Column(db.Boolean)
    key_input_price_change_pct = num()
    __table_args__ = (db.UniqueConstraint("sector_id", "as_of_date"),)


class MacroIndicators(db.Model):
    __tablename__ = "macro_indicators"
    id = db.Column(db.Integer, primary_key=True)
    as_of_date = db.Column(db.Date, nullable=False, unique=True)
    available_date = available_date()
    policy_rate_pct = num()
    policy_bias = db.Column(db.String(16))  # easing / neutral / tightening
    cpi_inflation_pct = num()
    gsec_10y_yield_pct = num()
    gsec_1y_yield_pct = num()  # curve slope (10Y-1Y) derived
    system_liquidity = db.Column(db.String(16))  # surplus / deficit
    system_liquidity_amount = num(20, 2)
    aa_aaa_spread_bps = num()
    gdp_growth_pct = num()
    foreign_debt_flows = num(20, 2)  # net, negative = outflow
    govt_borrowing_vs_expectation = db.Column(db.String(16))  # higher / inline / lower
    fx_change_3m_pct = num()


class FundMetrics(db.Model):
    __tablename__ = "fund_metrics"
    id = db.Column(db.Integer, primary_key=True)
    fund_id = db.Column(db.Integer, db.ForeignKey("funds.id"), nullable=False)
    as_of_date = db.Column(db.Date, nullable=False)
    available_date = available_date()
    aum = num(20, 2)
    liquid_assets_pct = num()
    top10_investor_pct = num()
    net_flows_1m_pct = num()
    corporate_investor_pct = num()
    modified_duration = num()
    ytm_pct = num()
    peer_category_ytm_pct = num()
    expense_ratio_pct = num()
    __table_args__ = (db.UniqueConstraint("fund_id", "as_of_date"),)


class FundHolding(db.Model):
    """Issuer concentration, group exposure and below-AA share are derived from holdings."""

    __tablename__ = "fund_holdings"
    id = db.Column(db.Integer, primary_key=True)
    fund_id = db.Column(db.Integer, db.ForeignKey("funds.id"), nullable=False)
    instrument_id = db.Column(db.Integer, db.ForeignKey("instruments.id"), nullable=False, index=True)
    as_of_date = db.Column(db.Date, nullable=False)
    available_date = available_date()
    market_value = num(20, 2)
    weight_pct = num()
    __table_args__ = (db.UniqueConstraint("fund_id", "instrument_id", "as_of_date"),)


class DefaultEvent(db.Model):
    """Business-approved, reconciled default events: the source of the default_3m label."""

    __tablename__ = "default_events"
    id = db.Column(db.Integer, primary_key=True)
    borrower_id = db.Column(db.Integer, db.ForeignKey("borrowers.id"), nullable=False, index=True)
    instrument_id = db.Column(db.Integer, db.ForeignKey("instruments.id"))
    default_type = db.Column(db.String(32), nullable=False)  # payment_default / bankruptcy / distressed_exchange / rating_d
    default_date = db.Column(db.Date, nullable=False, index=True)
    available_date = available_date()
    source = db.Column(db.String(128))
    source_event_id = db.Column(db.Integer, db.ForeignKey("borrower_events.id"))
    reconciliation_status = db.Column(db.String(16), default="pending", nullable=False)  # pending / matched / added / rejected
    is_approved = db.Column(db.Boolean, default=False, nullable=False)
    definition_version = db.Column(db.String(16), nullable=False, default="v1")
    notes = db.Column(db.Text)
    created_at = created_at()
