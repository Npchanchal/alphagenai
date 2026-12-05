"""GCI guided-metric catalog — only quantified guidance metrics belong in GCI."""

from __future__ import annotations

from typing import Any, Dict, List, Optional, Sequence  # Any used by metric_relevance_for_company

# Canonical catalog. Seed aliases must normalize into these ids.
METRICS: List[Dict[str, Any]] = [
    {
        "id": "revenue_growth_pct",
        "display_name": "Revenue growth %",
        "unit": "pct",
        "family": "growth",
        "sectors": [],
        "aliases": ["revenue_growth", "rev_growth_pct", "yoy_revenue_pct", "top_line_growth"],
        "tier": "core",
        "bands_preferred": True,
        "basis": "reported",
    },
    {
        "id": "revenue_growth_cc_pct",
        "display_name": "Revenue growth (constant currency) %",
        "unit": "pct",
        "family": "growth",
        "sectors": [],
        "aliases": ["cc_revenue_growth", "constant_currency_growth"],
        "tier": "core",
        "bands_preferred": True,
        "basis": "constant_currency",
    },
    {
        "id": "operating_margin_pct",
        "display_name": "Operating margin %",
        "unit": "pct",
        "family": "margin",
        "sectors": [],
        "aliases": ["op_margin_pct", "operating_margin", "ebit_margin_pct"],
        "tier": "core",
        "bands_preferred": True,
    },
    {
        "id": "ebitda_margin_pct",
        "display_name": "EBITDA margin %",
        "unit": "pct",
        "family": "margin",
        "sectors": [],
        "aliases": ["ebitda_margin", "margin_ebitda"],
        "tier": "core",
        "bands_preferred": True,
    },
    {
        "id": "ebitda_growth_pct",
        "display_name": "EBITDA growth %",
        "unit": "pct",
        "family": "growth",
        "sectors": [],
        "aliases": ["ebitda_growth"],
        "tier": "core",
        "bands_preferred": True,
    },
    {
        "id": "net_margin_pct",
        "display_name": "Net / PAT margin %",
        "unit": "pct",
        "family": "margin",
        "sectors": [],
        "aliases": ["pat_margin_pct", "pat_margin", "npm_pct", "net_profit_margin"],
        "tier": "core",
        "bands_preferred": True,
    },
    {
        "id": "capex_guidance",
        "display_name": "Capex guidance",
        "unit": "inr_cr",
        "family": "capital",
        "sectors": [],
        "aliases": ["capex", "capex_inr_cr", "capital_expenditure"],
        "tier": "core",
        "bands_preferred": True,
        "direction": "two_sided",
    },
    {
        "id": "fcf_guidance",
        "display_name": "Free cash flow guidance",
        "unit": "inr_cr",
        "family": "capital",
        "sectors": [],
        "aliases": ["fcf", "free_cash_flow"],
        "tier": "core",
        "bands_preferred": False,
    },
    {
        "id": "wc_days",
        "display_name": "Working-capital days",
        "unit": "days",
        "family": "capital",
        "sectors": [],
        "aliases": ["working_capital_days", "nwc_days", "cash_conversion_days"],
        "tier": "core",
        "bands_preferred": True,
        "direction": "lower",
    },
    {
        "id": "utilization_pct",
        "display_name": "Capacity / utilization %",
        "unit": "pct",
        "family": "volume",
        "sectors": ["Industrials", "Metals", "Auto", "Manufacturing"],
        "aliases": ["capacity_utilization_pct", "plant_utilization_pct"],
        "tier": "sector",
        "bands_preferred": True,
    },
    {
        "id": "nim_pct",
        "display_name": "Net interest margin %",
        "unit": "pct",
        "family": "sector",
        "sectors": ["Financials", "Banks", "NBFC"],
        "aliases": ["nim", "net_interest_margin"],
        "tier": "sector",
        "bands_preferred": True,
    },
    {
        "id": "loan_growth_pct",
        "display_name": "Loan / advances growth %",
        "unit": "pct",
        "family": "sector",
        "sectors": ["Financials", "Banks", "NBFC"],
        "aliases": ["advances_growth_pct", "credit_growth_pct"],
        "tier": "sector",
        "bands_preferred": True,
    },
    {
        "id": "underlying_volume_growth_pct",
        "display_name": "Underlying volume growth %",
        "unit": "pct",
        "family": "volume",
        "sectors": ["FMCG", "Consumer", "Staples"],
        "aliases": ["volume_growth_pct", "uvg_pct"],
        "tier": "sector",
        "bands_preferred": True,
    },
    {
        "id": "cigarette_volume_growth_pct",
        "display_name": "Cigarette volume growth %",
        "unit": "pct",
        "family": "volume",
        "sectors": ["FMCG", "Staples"],
        "aliases": ["cig_volume_growth"],
        "tier": "sector",
        "bands_preferred": True,
    },
    {
        "id": "wholesale_volume_growth_pct",
        "display_name": "Wholesale volume growth %",
        "unit": "pct",
        "family": "volume",
        "sectors": ["Auto", "Automobiles"],
        "aliases": ["wholesale_volume"],
        "tier": "sector",
        "bands_preferred": True,
    },
    {
        "id": "same_store_sales_pct",
        "display_name": "Same-store sales growth %",
        "unit": "pct",
        "family": "volume",
        "sectors": ["Retail", "Consumer"],
        "aliases": ["sss_pct", "sssg", "like_for_like_sales"],
        "tier": "sector",
        "bands_preferred": True,
    },
    {
        "id": "arpu_growth_pct",
        "display_name": "ARPU growth %",
        "unit": "pct",
        "family": "sector",
        "sectors": ["Telecom", "Communication"],
        "aliases": ["arpu_growth", "arpu"],
        "tier": "sector",
        "bands_preferred": True,
    },
    {
        "id": "jewelry_ebitda_margin_pct",
        "display_name": "Jewellery EBITDA margin %",
        "unit": "pct",
        "family": "margin",
        "sectors": ["Consumer", "Retail"],
        "aliases": ["jewellery_ebitda_margin_pct"],
        "tier": "sector",
        "bands_preferred": True,
    },
    {
        "id": "rd_spend_pct_of_revenue",
        "display_name": "R&D spend % of revenue",
        "unit": "pct",
        "family": "capital",
        "sectors": ["Pharma", "Healthcare", "IT Services"],
        "aliases": ["rd_pct", "r_and_d_pct", "research_spend_pct"],
        "tier": "sector",
        "bands_preferred": True,
        "direction": "two_sided",
    },
    {
        "id": "cost_savings_pct_of_revenue",
        "display_name": "Cost savings % of revenue",
        "unit": "pct",
        "family": "margin",
        "sectors": ["FMCG", "Consumer", "Staples"],
        "aliases": ["cost_efficiency_pct", "savings_pct_sales"],
        "tier": "sector",
        "bands_preferred": True,
    },
    {
        "id": "ape_growth_pct",
        "display_name": "APE / new business growth %",
        "unit": "pct",
        "family": "growth",
        "sectors": ["Insurance", "Financials"],
        "aliases": ["individual_ape_growth", "nb_ape_growth", "wrp_growth_pct"],
        "tier": "sector",
        "bands_preferred": True,
    },
    {
        "id": "vnb_growth_pct",
        "display_name": "VNB growth %",
        "unit": "pct",
        "family": "growth",
        "sectors": ["Insurance", "Financials"],
        "aliases": ["value_of_new_business_growth", "vonb_growth"],
        "tier": "sector",
        "bands_preferred": True,
    },
    {
        "id": "vnb_margin_pct",
        "display_name": "VNB / new business margin %",
        "unit": "pct",
        "family": "margin",
        "sectors": ["Insurance", "Financials"],
        "aliases": ["new_business_margin_pct", "nbm_pct", "vonb_margin"],
        "tier": "sector",
        "bands_preferred": True,
    },
    {
        "id": "roev_pct",
        "display_name": "Operating return on embedded value %",
        "unit": "pct",
        "family": "margin",
        "sectors": ["Insurance", "Financials"],
        "aliases": ["operating_roev", "return_on_embedded_value"],
        "tier": "sector",
        "bands_preferred": True,
    },
    {
        "id": "occupancy_pct",
        "display_name": "Hospital bed occupancy %",
        "unit": "pct",
        "family": "volume",
        "sectors": ["Healthcare", "Hospitals"],
        "aliases": ["bed_occupancy_pct", "occupancy_rate"],
        "tier": "sector",
        "bands_preferred": True,
    },
    {
        "id": "arpo_growth_pct",
        "display_name": "ARPOB growth %",
        "unit": "pct",
        "family": "growth",
        "sectors": ["Healthcare", "Hospitals"],
        "aliases": ["arpob_growth_pct", "arpo_b_growth"],
        "tier": "sector",
        "bands_preferred": True,
    },
    {
        "id": "production_volume_mmt",
        "display_name": "Production / cargo volume (MMT)",
        "unit": "mmt",
        "family": "volume",
        "sectors": ["Energy", "Infrastructure", "Mining"],
        "aliases": ["cargo_volume_mmt", "coal_production_mmt", "throughput_mmt"],
        "tier": "sector",
        "bands_preferred": True,
    },
    {
        "id": "vehicle_volume_units",
        "display_name": "Vehicle sales volume (units)",
        "unit": "units",
        "family": "volume",
        "sectors": ["Auto", "Automobiles"],
        "aliases": ["unit_sales", "wholesale_units"],
        "tier": "sector",
        "bands_preferred": False,
    },
    {
        "id": "gross_margin_pct",
        "display_name": "Gross margin %",
        "unit": "pct",
        "family": "margin",
        "sectors": [],
        "aliases": ["gross_margin", "gm_pct"],
        "tier": "core",
        "bands_preferred": True,
    },
    # US results releases guide in dollars. Money is stored in US$ millions; EPS in US$.
    {
        "id": "revenue_usd_mn",
        "display_name": "Revenue (US$ m)",
        "unit": "usd_mn",
        "family": "level",
        "sectors": [],
        "aliases": ["revenue_usd", "net_sales_usd", "total_revenue_usd"],
        "tier": "core",
        "bands_preferred": True,
        "markets": ["US"],
    },
    {
        "id": "eps_diluted_usd",
        "display_name": "Diluted EPS (GAAP, US$)",
        "unit": "usd",
        "family": "level",
        "sectors": [],
        "aliases": ["gaap_eps", "eps_gaap", "diluted_eps"],
        "tier": "core",
        "bands_preferred": True,
        "markets": ["US"],
    },
    {
        "id": "eps_adjusted_usd",
        "display_name": "Adjusted EPS (non-GAAP, US$)",
        "unit": "usd",
        "family": "level",
        "sectors": [],
        "aliases": ["non_gaap_eps", "adjusted_eps", "eps_adjusted"],
        "tier": "core",
        "bands_preferred": True,
        "markets": ["US"],
    },
    {
        "id": "adjusted_ebitda_usd_mn",
        "display_name": "Adjusted EBITDA (US$ m)",
        "unit": "usd_mn",
        "family": "level",
        "sectors": [],
        "aliases": ["adjusted_ebitda_usd", "ebitda_usd"],
        "tier": "core",
        "bands_preferred": True,
        "markets": ["US"],
    },
    {
        "id": "fcf_usd_mn",
        "display_name": "Free cash flow (US$ m)",
        "unit": "usd_mn",
        "family": "capital",
        "sectors": [],
        "aliases": ["free_cash_flow_usd"],
        "tier": "core",
        "bands_preferred": False,
        "markets": ["US"],
    },
    {
        "id": "capex_usd_mn",
        "display_name": "Capex (US$ m)",
        "unit": "usd_mn",
        "family": "capital",
        "sectors": [],
        "aliases": ["capital_expenditure_usd", "capex_usd"],
        "tier": "core",
        "bands_preferred": True,
        "direction": "two_sided",
        "markets": ["US"],
    },
    # Optional GRIL extended metrics (INTELLENS_GRIL_EXTENDED=1). Not in extract until then.
    {
        "id": "tax_rate_pct",
        "display_name": "Effective tax rate %",
        "unit": "pct",
        "family": "margin",
        "sectors": [],
        "aliases": ["effective_tax_rate", "tax_rate", "etr_pct"],
        "tier": "core",
        "bands_preferred": True,
        "direction": "two_sided",
        "gril_extended": True,
    },
    {
        "id": "roce_pct",
        "display_name": "Return on capital employed %",
        "unit": "pct",
        "family": "margin",
        "sectors": [],
        "aliases": ["roce", "return_on_capital_employed"],
        "tier": "core",
        "bands_preferred": True,
        "gril_extended": True,
    },
    {
        "id": "roe_pct",
        "display_name": "Return on equity %",
        "unit": "pct",
        "family": "margin",
        "sectors": [],
        "aliases": ["roe", "return_on_equity"],
        "tier": "core",
        "bands_preferred": True,
        "gril_extended": True,
    },
    {
        "id": "shares_change_pct",
        "display_name": "Shares outstanding change %",
        "unit": "pct",
        "family": "capital",
        "sectors": [],
        "aliases": ["share_count_change_pct", "dilution_pct", "shares_outstanding_change"],
        "tier": "core",
        "bands_preferred": True,
        "direction": "two_sided",
        "gril_extended": True,
    },
    {
        "id": "dividend_payout_pct",
        "display_name": "Dividend payout %",
        "unit": "pct",
        "family": "capital",
        "sectors": [],
        "aliases": ["payout_ratio", "dividend_payout", "payout_pct"],
        "tier": "core",
        "bands_preferred": True,
        "direction": "two_sided",
        "gril_extended": True,
    },
    {
        "id": "order_inflow_guidance",
        "display_name": "Order inflow / order book guidance",
        "unit": "inr_cr",
        "family": "volume",
        "sectors": ["Capital Goods", "Construction", "Engineering", "Infrastructure", "Industrials"],
        "aliases": ["order_inflow", "order_book", "orderbook", "new_orders"],
        "tier": "sector",
        "bands_preferred": True,
        "direction": "higher",
        "gril_extended": True,
    },
    {
        "id": "credit_cost_pct",
        "display_name": "Credit cost %",
        "unit": "pct",
        "family": "sector",
        "sectors": ["Financials", "Banks", "NBFC"],
        "aliases": ["credit_cost", "provisions_pct", "credit_cost_ratio"],
        "tier": "sector",
        "bands_preferred": True,
        "direction": "lower",
        "gril_extended": True,
    },
    {
        "id": "gnpa_pct",
        "display_name": "Gross NPA %",
        "unit": "pct",
        "family": "sector",
        "sectors": ["Financials", "Banks", "NBFC"],
        "aliases": ["gnpa", "gross_npa_pct", "gross_npa"],
        "tier": "sector",
        "bands_preferred": True,
        "direction": "lower",
        "gril_extended": True,
    },
    {
        "id": "load_factor_pct",
        "display_name": "Passenger / load factor %",
        "unit": "pct",
        "family": "volume",
        "sectors": ["Airlines", "Aviation", "Transportation"],
        "aliases": ["load_factor", "plf_pct", "passenger_load_factor"],
        "tier": "sector",
        "bands_preferred": True,
        "gril_extended": True,
    },
    {
        "id": "pre_sales_guidance",
        "display_name": "Pre-sales / bookings guidance",
        "unit": "inr_cr",
        "family": "volume",
        "sectors": ["Real Estate", "Realty", "Construction"],
        "aliases": ["presales", "pre_sales", "bookings_guidance"],
        "tier": "sector",
        "bands_preferred": True,
        "gril_extended": True,
    },
    {
        "id": "asp_growth_pct",
        "display_name": "ASP / price realisation growth %",
        "unit": "pct",
        "family": "volume",
        "sectors": ["Auto", "Automobiles", "Consumer", "FMCG", "Staples"],
        "aliases": ["asp_growth", "price_realisation_growth", "realisation_growth_pct"],
        "tier": "sector",
        "bands_preferred": True,
        "gril_extended": True,
    },
    {
        "id": "headcount_growth_pct",
        "display_name": "Headcount growth %",
        "unit": "pct",
        "family": "volume",
        "sectors": ["IT Services", "IT", "Services"],
        "aliases": ["employee_growth_pct", "hiring_growth_pct", "headcount_pct"],
        "tier": "sector",
        "bands_preferred": True,
        "direction": "two_sided",
        "gril_extended": True,
    },
    # ── GRIL §5 MECE line items (observation fill for scored India sectors) ──
    # Flag-gated: never enter extract / published path until INTELLENS_GRIL_EXTENDED=1
    # and methodology review. Formalisation fields are first-class taxonomy maturity.
    {
        "id": "gross_sales",
        "display_name": "Gross sales",
        "unit": "inr_cr",
        "family": "level",
        "sectors": [],
        "aliases": ["gross_turnover", "gross_revenue", "gross_sales_inr_cr"],
        "tier": "core",
        "bands_preferred": True,
        "gril_extended": True,
        "layer": "universal",
        "maturity_level": "universal",
        "definition": "Gross sales / turnover before returns, discounts and taxes as guided by the issuer.",
        "calculation_basis": "Issuer-stated gross sales for the guided period.",
        "scope": "Consolidated unless the quote states standalone.",
        "reconciliation": "Reconcile to reported gross sales or state none when non-GAAP.",
    },
    {
        "id": "net_sales",
        "display_name": "Net sales / revenue from operations",
        "unit": "inr_cr",
        "family": "level",
        "sectors": [],
        "aliases": ["revenue_from_operations", "net_revenue", "net_sales_inr_cr", "revenue_inr_cr"],
        "tier": "core",
        "bands_preferred": True,
        "gril_extended": True,
        "layer": "universal",
        "maturity_level": "universal",
        "definition": "Net sales or revenue from operations for the guided period.",
        "calculation_basis": "Issuer-stated net sales / revenue from operations.",
        "scope": "Consolidated unless the quote states standalone.",
        "reconciliation": "Reconcile to Ind AS revenue from operations when non-GAAP labels are used.",
    },
    {
        "id": "gross_profit",
        "display_name": "Gross profit",
        "unit": "inr_cr",
        "family": "level",
        "sectors": [],
        "aliases": ["gross_profit_inr_cr", "gp_inr_cr"],
        "tier": "core",
        "bands_preferred": True,
        "gril_extended": True,
        "layer": "universal",
        "maturity_level": "universal",
        "definition": "Gross profit as a standalone guided level (not only margin-derived).",
        "calculation_basis": "Gross sales or net sales minus cost of sales, as defined by the issuer.",
        "scope": "Consolidated unless the quote states standalone.",
        "reconciliation": "Reconcile to reported gross profit line when present.",
    },
    {
        "id": "employee_cost",
        "display_name": "Employee benefits / staff cost",
        "unit": "inr_cr",
        "family": "level",
        "sectors": [],
        "aliases": ["staff_cost", "employee_benefits", "personnel_cost", "employee_cost_inr_cr"],
        "tier": "core",
        "bands_preferred": True,
        "direction": "two_sided",
        "gril_extended": True,
        "layer": "universal",
        "maturity_level": "universal",
        "definition": "Employee benefits expense guided for the period.",
        "calculation_basis": "Issuer-stated employee / staff cost.",
        "scope": "Consolidated unless stated otherwise.",
        "reconciliation": "Reconcile to employee benefits expense in the P&L.",
    },
    {
        "id": "interest_expense",
        "display_name": "Interest / finance cost",
        "unit": "inr_cr",
        "family": "level",
        "sectors": [],
        "aliases": ["finance_cost", "finance_costs", "interest_cost", "borrowing_cost"],
        "tier": "core",
        "bands_preferred": True,
        "direction": "lower",
        "gril_extended": True,
        "layer": "universal",
        "maturity_level": "universal",
        "definition": "Interest expense or finance cost for the guided period.",
        "calculation_basis": "Issuer-stated finance cost.",
        "scope": "Consolidated unless stated otherwise.",
        "reconciliation": "Reconcile to finance costs in the P&L.",
    },
    {
        "id": "ebit_guidance",
        "display_name": "EBIT / operating profit",
        "unit": "inr_cr",
        "family": "level",
        "sectors": [],
        "aliases": ["ebit", "operating_profit", "ebit_inr_cr", "operating_profit_inr_cr"],
        "tier": "core",
        "bands_preferred": True,
        "gril_extended": True,
        "layer": "universal",
        "maturity_level": "universal",
        "definition": "EBIT or operating profit level for the guided period.",
        "calculation_basis": "Issuer-stated EBIT / operating profit.",
        "scope": "Consolidated unless stated otherwise.",
        "reconciliation": "Reconcile to reported operating profit / EBIT.",
    },
    {
        "id": "pat_guidance",
        "display_name": "PAT / net profit",
        "unit": "inr_cr",
        "family": "level",
        "sectors": [],
        "aliases": ["pat", "net_profit", "net_income", "profit_after_tax", "pat_inr_cr"],
        "tier": "core",
        "bands_preferred": True,
        "gril_extended": True,
        "layer": "universal",
        "maturity_level": "universal",
        "definition": "Profit after tax / net profit for the guided period.",
        "calculation_basis": "Issuer-stated PAT or net profit.",
        "scope": "Consolidated unless stated otherwise.",
        "reconciliation": "Reconcile to reported PAT attributable to owners when stated.",
    },
    {
        "id": "depreciation_amortisation",
        "display_name": "Depreciation and amortisation",
        "unit": "inr_cr",
        "family": "level",
        "sectors": [],
        "aliases": ["depreciation", "amortisation", "amortization", "d_and_a", "da_inr_cr"],
        "tier": "core",
        "bands_preferred": True,
        "direction": "two_sided",
        "gril_extended": True,
        "layer": "universal",
        "maturity_level": "universal",
        "definition": "Depreciation and amortisation expense for the guided period.",
        "calculation_basis": "Issuer-stated D&A.",
        "scope": "Consolidated unless stated otherwise.",
        "reconciliation": "Reconcile to D&A in the P&L or cash-flow bridge.",
    },
    {
        "id": "capital_employed",
        "display_name": "Capital employed",
        "unit": "inr_cr",
        "family": "capital",
        "sectors": [],
        "aliases": ["capital_employed_inr_cr", "invested_capital", "average_capital_employed"],
        "tier": "core",
        "bands_preferred": True,
        "direction": "two_sided",
        "gril_extended": True,
        "layer": "universal",
        "maturity_level": "universal",
        "definition": "Capital employed or invested capital guided as a denominator for returns.",
        "calculation_basis": "Issuer definition of capital employed / invested capital.",
        "scope": "Consolidated unless stated otherwise.",
        "reconciliation": "State the issuer formula (equity + debt − cash, or equivalent).",
    },
    {
        "id": "total_debt",
        "display_name": "Total debt",
        "unit": "inr_cr",
        "family": "capital",
        "sectors": [],
        "aliases": ["gross_debt", "borrowings", "total_borrowings"],
        "tier": "core",
        "bands_preferred": True,
        "direction": "two_sided",
        "gril_extended": True,
        "layer": "universal",
        "maturity_level": "universal",
        "definition": "Total debt / borrowings for the guided period or as-of date.",
        "calculation_basis": "Issuer-stated gross debt.",
        "scope": "Consolidated unless stated otherwise.",
        "reconciliation": "Reconcile to short- and long-term borrowings.",
    },
    {
        "id": "net_debt",
        "display_name": "Net debt",
        "unit": "inr_cr",
        "family": "capital",
        "sectors": [],
        "aliases": ["net_debt_inr_cr", "net_borrowings"],
        "tier": "core",
        "bands_preferred": True,
        "direction": "lower",
        "gril_extended": True,
        "layer": "universal",
        "maturity_level": "universal",
        "definition": "Net debt (total debt less cash and cash equivalents) as guided.",
        "calculation_basis": "Issuer definition of net debt.",
        "scope": "Consolidated unless stated otherwise.",
        "reconciliation": "State cash items netted.",
    },
    {
        "id": "total_equity",
        "display_name": "Total equity / net worth",
        "unit": "inr_cr",
        "family": "capital",
        "sectors": [],
        "aliases": ["net_worth", "shareholders_equity", "total_equity_inr_cr"],
        "tier": "core",
        "bands_preferred": True,
        "direction": "two_sided",
        "gril_extended": True,
        "layer": "universal",
        "maturity_level": "universal",
        "definition": "Total equity or net worth for the guided period.",
        "calculation_basis": "Issuer-stated equity / net worth.",
        "scope": "Consolidated unless stated otherwise.",
        "reconciliation": "Reconcile to equity attributable to owners when stated.",
    },
    {
        "id": "operating_cash_flow",
        "display_name": "Operating cash flow",
        "unit": "inr_cr",
        "family": "capital",
        "sectors": [],
        "aliases": ["ocf", "cfo", "cash_from_operations", "operating_cash_flow_inr_cr"],
        "tier": "core",
        "bands_preferred": True,
        "gril_extended": True,
        "layer": "universal",
        "maturity_level": "universal",
        "definition": "Cash flow from operating activities for the guided period.",
        "calculation_basis": "Issuer-stated CFO / OCF.",
        "scope": "Consolidated unless stated otherwise.",
        "reconciliation": "Reconcile to cash-flow statement operating section.",
    },
    {
        "id": "dividends_paid",
        "display_name": "Dividends paid",
        "unit": "inr_cr",
        "family": "capital",
        "sectors": [],
        "aliases": ["dividend_paid", "dividends_distributed", "cash_dividends"],
        "tier": "core",
        "bands_preferred": True,
        "direction": "two_sided",
        "gril_extended": True,
        "layer": "universal",
        "maturity_level": "universal",
        "definition": "Cash dividends paid (distribution), not EPS dilution.",
        "calculation_basis": "Issuer-stated dividends paid.",
        "scope": "Consolidated unless stated otherwise.",
        "reconciliation": "Reconcile to financing cash-flow dividends line.",
    },
    {
        "id": "rd_spend",
        "display_name": "R&D spend",
        "unit": "inr_cr",
        "family": "volume",
        "sectors": ["Pharma", "Pharmaceuticals", "Healthcare", "IT", "Auto"],
        "aliases": ["research_and_development", "rd_expense", "r_and_d"],
        "tier": "sector",
        "bands_preferred": True,
        "direction": "two_sided",
        "gril_extended": True,
        "layer": "operating",
        "maturity_level": "industry",
        "definition": "Research and development spend for the guided period.",
        "calculation_basis": "Issuer-stated R&D expense or capitalised R&D as quoted.",
        "scope": "As stated in the source quote.",
        "reconciliation": "State whether capitalised development is included.",
    },
]

#: Markets whose filings use a currency unit. Metrics without ``markets`` are global.
_UNIT_MARKETS = {"inr_cr": ("IN",), "usd_mn": ("US",), "usd": ("US",)}


def metric_markets(metric: Dict[str, Any]) -> Optional[Sequence[str]]:
    return metric.get("markets") or _UNIT_MARKETS.get(str(metric.get("unit") or ""))


def metrics_for_market(market_id: str, *, include_gril_extended: Optional[bool] = None) -> List[Dict[str, Any]]:
    """Metrics eligible for extract in ``market_id``.

    Extended GRIL metrics (``gril_extended: True``) stay out of the extract prompt
    unless ``INTELLENS_GRIL_EXTENDED=1`` or ``include_gril_extended=True``.
    """
    mid = (market_id or "").upper()
    if include_gril_extended is None:
        try:
            from app.services.feature_flags import gril_extended_enabled

            include_gril_extended = gril_extended_enabled()
        except Exception:
            include_gril_extended = False
    out: List[Dict[str, Any]] = []
    for m in METRICS:
        if metric_markets(m) and mid not in (metric_markets(m) or ()):
            continue
        if m.get("gril_extended") and not include_gril_extended:
            continue
        out.append(m)
    return out

#: Which side of the guided range is good news. ``higher`` (default): above the
#: range is a beat. ``lower``: below the range is a beat (costs, days).
#: ``two_sided``: landing outside the range either way is a miss (spend plans).
DIRECTIONS = ("higher", "lower", "two_sided")
#: Units measured in percentage points. Their width floor is absolute, not relative.
RATE_UNITS = ("pct",)

CORE_METRICS = [m for m in METRICS if m["tier"] == "core"]

_BY_ID: Dict[str, Dict[str, Any]] = {m["id"]: m for m in METRICS}
_ALIAS: Dict[str, str] = {}
for m in METRICS:
    _ALIAS[m["id"].lower()] = m["id"]
    for a in m.get("aliases", []):
        _ALIAS[str(a).lower()] = m["id"]


def display_name_for(metric_id: str) -> str:
    """Human label for a catalog id (alerts, exports, public copy)."""
    row = get_metric(metric_id)
    if row:
        return str(row.get("display_name") or metric_id)
    return str(metric_id).replace("_", " ")


def get_metric(metric_id: str) -> Optional[Dict[str, Any]]:
    if metric_id in _BY_ID:
        return _BY_ID[metric_id]
    nid = normalize_metric(metric_id)
    return _BY_ID.get(nid) if nid else None


def metric_direction(metric_id: str) -> str:
    row = get_metric(metric_id)
    direction = (row or {}).get("direction", "higher")
    return direction if direction in DIRECTIONS else "higher"


_BASIS_ALIASES = {
    "cc": "constant_currency",
    "constant_currency": "constant_currency",
    "constantcurrency": "constant_currency",
    "reported": "reported",
    "inr": "reported",
    "reported_inr": "reported",
}


def normalize_basis(value: Optional[str]) -> Optional[str]:
    """constant_currency | reported | None. Unknown text stays None."""
    key = str(value or "").strip().lower().replace("-", "_").replace(" ", "_")
    if not key:
        return None
    return _BASIS_ALIASES.get(key)


def metric_basis(metric_id: str) -> Optional[str]:
    row = get_metric(metric_id) or {}
    return normalize_basis(row.get("basis"))


def metric_is_rate(metric_id: str) -> bool:
    row = get_metric(metric_id)
    if row:
        return row.get("unit") in RATE_UNITS
    return str(metric_id).lower().endswith(("_pct", "_percent"))


def metric_is_growth(metric_id: str) -> bool:
    """A percentage change on a prior-period base (revenue growth, SSSG, volume growth).

    Locked v2.4 scores them as stated. The v2.5 proposal D-02 scores the implied
    level ``1 + g``; the delivery ruleset reads the miss against a points floor;
    the Growth Accuracy companion index reports it in percentage points.
    """
    if not metric_is_rate(metric_id):
        return False
    row = get_metric(metric_id) or {}
    mid = str(row.get("id") or metric_id).lower()
    return row.get("family") == "growth" or "growth" in mid or mid == "same_store_sales_pct"


def list_metrics(sector: Optional[str] = None) -> List[Dict[str, Any]]:
    if not sector:
        return list(METRICS)
    s = sector.lower()
    out = []
    for m in METRICS:
        sectors = m.get("sectors") or []
        if not sectors or any(s in x.lower() or x.lower() in s for x in sectors):
            out.append(m)
    return out


def normalize_metric(raw: Optional[str]) -> Optional[str]:
    """Map raw / alias string → catalog id, or None if unknown."""
    if raw is None:
        return None
    key = str(raw).strip().lower().replace(" ", "_").replace("-", "_")
    if not key:
        return None
    if key in _ALIAS:
        return _ALIAS[key]
    # soft: strip trailing _pct duplicates etc.
    if key.endswith("_percent"):
        return _ALIAS.get(key.replace("_percent", "_pct"))
    return None


def suggest_metrics(raw: str, limit: int = 5) -> List[str]:
    key = str(raw).strip().lower()
    scored = []
    for m in METRICS:
        blob = f"{m['id']} {m['display_name']} {' '.join(m.get('aliases', []))}".lower()
        score = sum(1 for tok in key.replace("_", " ").split() if tok and tok in blob)
        if score:
            scored.append((score, m["id"]))
    scored.sort(reverse=True)
    return [i for _, i in scored[:limit]] or [m["id"] for m in CORE_METRICS[:limit]]


def require_metric(raw: Optional[str], *, allow_custom: bool = False) -> str:
    """Return catalog id or raise ValueError with suggestions."""
    nid = normalize_metric(raw)
    if nid:
        return nid
    if allow_custom and raw:
        # experimental passthrough — caller should tag tier
        return str(raw).strip()
    suggestions = suggest_metrics(str(raw or ""))
    raise ValueError(
        f"Unknown GCI metric {raw!r}. Use catalog id. Suggestions: {', '.join(suggestions)}"
    )


def normalize_statement_metrics(
    rows: Sequence[Dict[str, Any]],
    *,
    allow_custom: bool = False,
) -> List[Dict[str, Any]]:
    out: List[Dict[str, Any]] = []
    for row in rows:
        r = dict(row)
        r["metric"] = require_metric(r.get("metric"), allow_custom=allow_custom)
        out.append(r)
    return out


#: Taxonomy vintage for GRIL §5 / formalisation change control (not a published GCI level).
TAXONOMY_VERSION = "2026-12-05.gril-s5"

#: First-class formalisation fields on every catalog entry (spec §8.4).
FORMALISATION_FIELDS = (
    "definition",
    "calculation_basis",
    "unit",
    "scope",
    "reconciliation",
)

LAYERS = ("universal", "operating", "industry", "sub_industry", "company")
MATURITY_LEVELS = ("provisional", "industry", "universal", "admitted")


def formalisation_of(metric: Dict[str, Any]) -> Dict[str, Any]:
    """Normalised formalisation block for a catalog row (missing keys → None)."""
    unit = metric.get("unit")
    return {
        "definition": metric.get("definition"),
        "calculation_basis": metric.get("calculation_basis") or metric.get("basis"),
        "unit": unit,
        "scope": metric.get("scope"),
        "reconciliation": metric.get("reconciliation"),
        "layer": metric.get("layer")
        or ("industry" if metric.get("tier") == "sector" else "universal"),
        "maturity_level": metric.get("maturity_level")
        or ("industry" if metric.get("tier") == "sector" else "universal"),
        "aliases": list(metric.get("aliases") or []),
        "complete": formalisation_complete(metric),
    }


def formalisation_complete(metric: Dict[str, Any]) -> bool:
    """True when definition, basis, unit, scope and reconciliation are all present."""
    basis = metric.get("calculation_basis") or metric.get("basis")
    return bool(
        str(metric.get("definition") or "").strip()
        and str(basis or "").strip()
        and str(metric.get("unit") or "").strip()
        and str(metric.get("scope") or "").strip()
        and str(metric.get("reconciliation") or "").strip()
    )


def with_formalisation(metric: Dict[str, Any]) -> Dict[str, Any]:
    """Catalog row plus a ``formalisation`` object for API / review UI."""
    out = dict(metric)
    out["formalisation"] = formalisation_of(metric)
    out["taxonomy_version"] = TAXONOMY_VERSION
    return out


def catalog_summary() -> Dict[str, Any]:
    formalised = sum(1 for m in METRICS if formalisation_complete(m))
    extended = sum(1 for m in METRICS if m.get("gril_extended"))
    return {
        "count": len(METRICS),
        "core_count": len(CORE_METRICS),
        "sector_count": sum(1 for m in METRICS if m["tier"] == "sector"),
        "gril_extended_count": extended,
        "formalisation_complete_count": formalised,
        "taxonomy_version": TAXONOMY_VERSION,
        "metrics": METRICS,
    }


def _metric_row(metric_id: str) -> Optional[Dict[str, Any]]:
    return next((m for m in METRICS if m["id"] == metric_id), None)


def sector_expected_metrics(sector: Optional[str]) -> List[Dict[str, Any]]:
    """Sector-tier catalog rows that apply to ``sector`` (never invents scores).

    GRIL-extended industry metrics stay off the watchlist until the extended flag is on.
    """
    try:
        from app.services.feature_flags import gril_extended_enabled

        extended = gril_extended_enabled()
    except Exception:
        extended = False
    out = []
    for m in list_metrics(sector):
        if m.get("tier") != "sector":
            continue
        if m.get("gril_extended") and not extended:
            continue
        out.append(m)
    return out


def build_metric_relevance(
    sector: Optional[str],
    *,
    by_metric: Optional[Dict[str, float]] = None,
    context_metrics: Optional[Dict[str, float]] = None,
    periods_by_metric: Optional[Dict[str, int]] = None,
    pending_metrics: Optional[Sequence[str]] = None,
    thin_threshold: int = 2,
) -> Dict[str, Any]:
    """Map sector nature → expected / scored / context / gaps for UI lenses.

    Sector tags never invent a score. A missing expected metric is a coverage gap,
    not a delivery miss.
    """
    by_metric = dict(by_metric or {})
    context_metrics = dict(context_metrics or {})
    periods_by_metric = dict(periods_by_metric or {})
    pending = sorted({str(m) for m in (pending_metrics or []) if m})

    sector_rows = sector_expected_metrics(sector)
    sector_ids = [m["id"] for m in sector_rows]
    # Watchlist = sector expectations ∪ anything already on the company record.
    watch_ids = list(
        dict.fromkeys(
            sector_ids
            + list(by_metric.keys())
            + list(context_metrics.keys())
            + pending
        )
    )

    def _entry(mid: str, *, role: str) -> Dict[str, Any]:
        row = _metric_row(mid) or {"id": mid, "display_name": mid, "tier": "custom", "sectors": []}
        periods = int(periods_by_metric.get(mid) or 0)
        gci = by_metric.get(mid)
        if gci is None and mid in context_metrics:
            gci = context_metrics.get(mid)
        return {
            "metric": mid,
            "display_name": row.get("display_name") or mid,
            "tier": row.get("tier") or "custom",
            "sector_tagged": mid in sector_ids,
            "role": role,
            "gci": gci,
            "periods": periods,
            "pending_guidance_cite": mid in pending and mid not in by_metric and mid not in context_metrics,
        }

    scored = [_entry(m, role="composite") for m in by_metric]
    context = [_entry(m, role="context") for m in context_metrics if m not in by_metric]

    gaps: List[Dict[str, Any]] = []
    for mid in watch_ids:
        if mid in by_metric:
            continue
        periods = int(periods_by_metric.get(mid) or 0)
        in_context = mid in context_metrics
        is_pending = mid in pending
        # Sector expectations missing entirely, or thin/context, or pending cite.
        if mid in sector_ids or is_pending or (in_context and periods < thin_threshold):
            reason = (
                "pending_guidance_cite"
                if is_pending and not in_context
                else "thin_context"
                if in_context
                else "unscored_sector_metric"
            )
            gaps.append({**_entry(mid, role="gap"), "gap_reason": reason})

    # Primary: deepest scored sector-tagged metric, else deepest composite metric,
    # else first sector gap (watchlist only — still no invented score).
    scored_sorted = sorted(
        scored,
        key=lambda e: (
            0 if e["sector_tagged"] else 1,
            -int(e["periods"] or 0),
            e["metric"],
        ),
    )
    primary = scored_sorted[0] if scored_sorted else (gaps[0] if gaps else None)

    return {
        "sector": sector or None,
        "expected": [
            {
                "metric": m["id"],
                "display_name": m.get("display_name") or m["id"],
                "tier": m.get("tier"),
            }
            for m in sector_rows
        ],
        "scored": scored,
        "context": context,
        "gaps": gaps,
        "primary": primary,
        "primary_metric": (primary or {}).get("metric"),
        "primary_metric_gci": (primary or {}).get("gci") if primary and primary.get("role") == "composite" else None,
        "metric_gap_count": len(gaps),
    }


def metric_relevance_for_company(
    company_id: str,
    *,
    sector: Optional[str] = None,
    by_metric: Optional[Dict[str, float]] = None,
    context_metrics: Optional[Dict[str, float]] = None,
    periods_by_metric: Optional[Dict[str, int]] = None,
    outcomes: Optional[Sequence[Any]] = None,
) -> Dict[str, Any]:
    """Convenience wrapper: derive pending cites from outcomes when provided."""
    pending: List[str] = []
    if outcomes is not None:
        try:
            from app.services.score_policy import is_pending_guidance_cite

            for o in outcomes:
                metric = getattr(o, "metric", None) or (o.get("metric") if isinstance(o, dict) else None)
                if metric and is_pending_guidance_cite(o):
                    pending.append(str(metric))
        except Exception:
            pending = []
    if sector is None and company_id:
        try:
            from app.data.seed import list_companies

            company = next((c for c in list_companies() if c["id"] == company_id), None)
            sector = (company or {}).get("sector")
        except Exception:
            sector = None
    return build_metric_relevance(
        sector,
        by_metric=by_metric,
        context_metrics=context_metrics,
        periods_by_metric=periods_by_metric,
        pending_metrics=pending,
    )
