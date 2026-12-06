"""seed factor_definitions

Revision ID: 0002
Revises: 0001
Create Date: 2026-12-06

Expert factor catalog: weight 1-10, direction, red-flag threshold (where the business rule gives
one) and where the value comes from (table.column, or derived:<formula> computed in the ML pipeline).
"""
from alembic import op
import sqlalchemy as sa

revision = "0002"
down_revision = "0001"
branch_labels = None
depends_on = None

H, L, F = "higher_is_riskier", "lower_is_riskier", "flag"

# (code, category, term, unit, weight, direction, red_flag_threshold, applies_to, source_column, description)
FACTORS = [
    # Borrower / issuer
    ("debt_to_ebitda", "borrower", "Debt / EBITDA", "x", 9, H, 4.5, "all", "borrower_financials.debt_to_ebitda",
     "Higher means a weaker ability to repay. Above roughly 4-5x, reduce exposure or demand a higher spread."),
    ("interest_coverage", "borrower", "Interest coverage ratio", "x", 9, L, 1.5, "all", "borrower_financials.interest_coverage",
     "Lower means higher default risk. Below 1.5x is a red flag, so avoid or exit."),
    ("st_debt_to_cash", "borrower", "Short-term debt due in 12 months / cash", "x", 9, H, 1.0, "all", "borrower_financials.st_debt_to_cash",
     "Above 1x means the borrower depends on refinancing, which is risky when markets tighten."),
    ("cfo_to_ebitda", "borrower", "Cash flow from operations / EBITDA", "pct", 8, L, None, "all", "borrower_financials.cfo_to_ebitda_pct",
     "Low conversion suggests profits aren't turning into cash. Treat reported earnings with caution."),
    ("promoter_pledged", "borrower", "Promoter shares pledged", "pct", 8, H, 25, "all", "borrower_market_data.promoter_pledged_pct",
     "Higher signals financial stress at the owner level. Above about 25-30%, review or avoid."),
    ("auditor_red_flag", "borrower", "Auditor resignation / qualified opinion", "flag", 8, F, 1, "all",
     "borrower_events[auditor_resignation] OR borrower_financials.auditor_qualified_opinion",
     "A strong governance red flag. Trigger an immediate review, usually followed by an exit."),
    ("related_party_pct_revenue", "borrower", "Related-party transactions (% of revenue)", "pct", 6, H, None, "all",
     "borrower_financials.related_party_pct_revenue",
     "Higher means a risk of money leaking to group entities. Lower your exposure limit."),
    ("ebitda_margin_trend", "borrower", "EBITDA margin trend", "pct", 6, L, None, "all",
     "derived: ebitda_margin_pct(latest) - ebitda_margin_pct(prior year)",
     "Falling margins weaken repayment ability. Watchlist the issuer."),
    ("revenue_growth_yoy", "borrower", "Revenue growth YoY", "pct", 5, L, 0, "all", "borrower_financials.revenue_growth_yoy_pct",
     "A sustained decline is an early stress signal."),
    ("equity_drawdown_3m", "borrower", "Equity price drawdown (3 months)", "pct", 7, L, None, "all",
     "derived: equity_price / max(equity_price over 3m) - 1",
     "The equity market often prices distress before rating agencies do. Review the holding."),
    ("gross_npa", "borrower", "Gross NPA", "pct", 8, H, None, "lender", "borrower_financials.gross_npa_pct",
     "Rising NPAs mean deteriorating asset quality. Reduce exposure."),
    ("capital_adequacy", "borrower", "Capital adequacy", "pct", 7, L, None, "lender", "borrower_financials.capital_adequacy_pct",
     "Lower means a thinner loss cushion. Be cautious near the regulatory minimum."),
    ("alm_gap_1y", "borrower", "Asset-liability gap, under 1 year", "pct", 9, L, 0, "lender", "borrower_financials.alm_gap_1y_pct",
     "A negative gap means liabilities mature before assets, creating liquidity crisis risk."),
    ("st_wholesale_funding", "borrower", "Short-term wholesale funding share", "pct", 8, H, None, "lender",
     "borrower_financials.st_wholesale_funding_pct", "Higher means fragile funding. Avoid during tight liquidity."),
    # Instrument
    ("credit_rating", "instrument", "Credit rating", "notch", 8, H, None, "all", "credit_ratings.rating_notch",
     "Lower ratings mean higher risk and higher yield, and must stay within the mandate limits."),
    ("rating_outlook", "instrument", "Rating outlook / watch", "flag", 7, F, 1, "all", "credit_ratings.outlook, credit_ratings.watch",
     "A negative outlook often precedes a downgrade. Reduce exposure ahead of it."),
    ("rating_change_12m", "instrument", "Rating change (last 12 months)", "notches", 8, L, -1, "all",
     "derived: rating_notch(12m ago) - rating_notch(now)  (negative = downgrade)",
     "Downgrades tend to continue (momentum). Avoid adding to the position."),
    ("spread_over_gsec", "instrument", "Spread over govt bond", "bps", 8, H, None, "all", "instrument_market_data.spread_bps",
     "A spread much wider than same-rated peers signals hidden concern, unless fundamentals are fine."),
    ("spread_change_1m", "instrument", "Spread change (1 month)", "bps", 7, H, None, "all",
     "derived: spread_bps(now) - spread_bps(1m ago)", "Sharp widening means the market is pricing stress. Investigate."),
    ("seniority_security", "instrument", "Seniority / security", "flag", 6, F, None, "all", "instruments.seniority, instruments.is_secured",
     "Secured and senior debt recovers more after default, so more risk is acceptable."),
    ("collateral_cover", "instrument", "Collateral cover", "x", 6, L, 1.0, "all", "instrument_market_data.collateral_cover",
     "Higher cover means better recovery if the borrower defaults."),
    ("modified_duration", "instrument", "Modified duration", "years", 8, H, None, "all", "instrument_market_data.modified_duration",
     "Price sensitivity to a 1% rate move. Drives rate risk sizing."),
    ("residual_maturity", "instrument", "Residual maturity", "years", 6, H, None, "all",
     "derived: (instruments.maturity_date - as_of_date) / 365", "Longer maturity means more exposure to both rates and credit."),
    ("trading_frequency", "instrument", "Trading frequency", "days/month", 7, L, None, "all", "instrument_market_data.trading_days_per_month",
     "Illiquid bonds are hard to sell in a redemption crunch. Cap their weight."),
    ("bid_ask_spread", "instrument", "Bid-ask spread", "bps", 6, H, None, "all", "instrument_market_data.bid_ask_bps",
     "Wider spreads mean a higher cost to exit."),
    ("call_put_option", "instrument", "Call / put option", "flag", 4, F, None, "all", "instruments.call_date, instruments.put_date",
     "A call caps upside when rates fall, and a put gives an early exit. Adjust the valuation."),
    # Fund / portfolio
    ("liquid_assets", "fund", "Liquid assets (cash, T-bills, govt bonds)", "pct", 9, L, None, "all", "fund_metrics.liquid_assets_pct",
     "Must cover likely redemptions. If too low, raise liquidity."),
    ("top10_investor_share", "fund", "Top 10 investors' share of AUM", "pct", 9, H, None, "all", "fund_metrics.top10_investor_pct",
     "A concentrated investor base risks a sudden large redemption. Hold more liquidity."),
    ("net_flows_1m", "fund", "Net flows (1 month)", "pct", 8, L, None, "all", "fund_metrics.net_flows_1m_pct",
     "Sustained outflows force selling. Pre-emptively sell the liquid assets first."),
    ("corporate_investor_share", "fund", "Corporate / institutional investor share", "pct", 7, H, None, "all",
     "fund_metrics.corporate_investor_pct", "These investors exit fastest in a crisis. Hold more of a liquidity buffer."),
    ("portfolio_modified_duration", "fund", "Portfolio modified duration", "years", 8, H, None, "all", "fund_metrics.modified_duration",
     "Align with your rate view: extend if rates are expected to fall, shorten if expected to rise."),
    ("top10_issuer_concentration", "fund", "Top 10 issuer concentration", "pct", 8, H, None, "all",
     "derived: sum of top 10 issuer weights from fund_holdings", "Higher means one default hits NAV hard. Diversify."),
    ("single_group_exposure", "fund", "Single group exposure", "pct", 8, H, None, "all",
     "derived: max issuer_group weight from fund_holdings + borrowers", "Group contagion risk. Cap exposure per group."),
    ("holdings_below_aa", "fund", "Holdings rated below AA", "pct", 8, H, None, "all",
     "derived: weight of fund_holdings with rating below AA", "More credit risk. Check against the mandate and risk appetite."),
    ("ytm_vs_peers", "fund", "Portfolio YTM vs category peers", "pct", 6, H, None, "all",
     "derived: fund_metrics.ytm_pct - fund_metrics.peer_category_ytm_pct",
     "A yield above similarly rated peers suggests hidden credit or liquidity risk."),
    ("expense_ratio", "fund", "Expense ratio", "pct", 3, H, None, "all", "fund_metrics.expense_ratio_pct",
     "A direct drag on returns, which matters most in low-yield categories."),
    # Macro and rate
    ("policy_rate", "macro", "Policy rate and expected direction", "pct", 9, H, None, "all",
     "macro_indicators.policy_rate_pct, macro_indicators.policy_bias",
     "If easing is expected, extend duration. If hikes are expected, shorten it."),
    ("cpi_inflation", "macro", "CPI inflation", "pct", 8, H, None, "all", "macro_indicators.cpi_inflation_pct",
     "Rising inflation increases the risk of rate hikes. Shorten duration."),
    ("gsec_10y_yield", "macro", "10-year govt bond yield", "pct", 8, H, None, "all", "macro_indicators.gsec_10y_yield_pct",
     "The core benchmark for the level of rates and for mark-to-market risk."),
    ("system_liquidity", "macro", "System banking liquidity", "flag", 7, F, None, "all",
     "macro_indicators.system_liquidity, macro_indicators.system_liquidity_amount",
     "A deficit pushes short rates up and widens spreads. Hold more liquidity."),
    ("aa_aaa_spread", "macro", "Market AA-AAA spread", "bps", 7, H, None, "all", "macro_indicators.aa_aaa_spread_bps",
     "Widening means the market is risk-off. Reduce lower-rated exposure."),
    ("yield_curve_slope", "macro", "Yield curve slope (10Y - 1Y)", "bps", 6, L, 0, "all",
     "derived: (gsec_10y_yield_pct - gsec_1y_yield_pct) * 100",
     "A steep curve rewards roll-down. A flat or inverted curve favors the short end."),
    ("gdp_growth", "macro", "GDP growth", "pct", 5, L, None, "all", "macro_indicators.gdp_growth_pct",
     "A slowdown leads to more defaults. Tighten credit selection."),
    ("foreign_debt_flows", "macro", "Foreign flows into debt", "amount", 5, L, 0, "all", "macro_indicators.foreign_debt_flows",
     "Outflows push yields up. Be cautious on duration."),
    ("govt_borrowing_vs_expectation", "macro", "Govt borrowing vs expectation", "flag", 5, F, None, "all",
     "macro_indicators.govt_borrowing_vs_expectation", "More bond supply pushes yields up. Shorten duration."),
    ("fx_change_3m", "macro", "Currency move (3 months)", "pct", 4, L, None, "all", "macro_indicators.fx_change_3m_pct",
     "Depreciation can trigger rate defence. Hurts issuers with foreign currency debt."),
    # Sector
    ("sector_default_rate", "sector", "Sector default rate (trailing)", "pct", 7, H, None, "all", "sector_metrics.default_rate_trailing_pct",
     "Higher means the sector is in stress. Reduce sector allocation."),
    ("sector_downgrade_upgrade_ratio", "sector", "Sector downgrade-to-upgrade ratio", "ratio", 6, H, 1.0, "all",
     "sector_metrics.downgrade_upgrade_ratio", "Above 1 means credit quality is deteriorating. Be cautious."),
    ("adverse_regulatory_change", "sector", "Adverse regulatory change", "flag", 6, F, 1, "all", "sector_metrics.adverse_regulatory_change",
     "Can impair a whole sector quickly. Review all holdings in it."),
    ("key_input_price_change", "sector", "Key input / commodity price change", "pct", 5, H, None, "all",
     "sector_metrics.key_input_price_change_pct", "Hurts margins for sectors dependent on that input."),
    # Event and text signals
    ("insolvency_legal_case", "event", "Insolvency / legal case filed", "flag", 9, F, 1, "all",
     "borrower_events[insolvency_filing, legal_case]", "A near-immediate default risk. Exit if possible."),
    ("delayed_filing", "event", "Delayed financial filing", "days", 7, H, 0, "all", "borrower_events[delayed_filing].days_late",
     "Often hides bad news. Watchlist the issuer."),
    ("news_sentiment", "event", "News sentiment score", "score", 6, L, None, "all",
     "derived: avg news_sentiment.sentiment_score over trailing window", "Persistently negative news is an early warning."),
    ("rating_rationale_tone", "event", "Tone shift in rating rationale", "score", 6, L, None, "all",
     "credit_ratings.rationale_tone_score (change vs previous action)", "Often precedes an outlook change."),
    ("cfo_key_mgmt_exit", "event", "CFO / key management exit", "flag", 6, F, 1, "all",
     "borrower_events[cfo_exit, key_mgmt_exit]", "A governance and stress signal. Review."),
]

COLUMNS = ["code", "category", "term", "unit", "weight", "direction", "red_flag_threshold",
           "applies_to", "source_column", "description"]


def upgrade() -> None:
    table = sa.table("factor_definitions", *(sa.column(c) for c in COLUMNS))
    op.bulk_insert(table, [dict(zip(COLUMNS, row)) for row in FACTORS])


def downgrade() -> None:
    op.execute("DELETE FROM factor_definitions")
