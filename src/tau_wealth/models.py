"""Core data models and deterministic state hashing for the wealth brokerage domain."""

from __future__ import annotations

import hashlib
import json
import pickle
from dataclasses import asdict, dataclass, field
from typing import Any


def canonical_json(obj: Any) -> str:
    """Serialize an object to canonical JSON for deterministic hashing."""
    return json.dumps(obj, sort_keys=True, separators=(",", ":"), ensure_ascii=True)


def round_money(value: float) -> float:
    """Round currency values to 2 decimal places avoiding -0.0."""
    rounded = round(float(value), 2)
    return 0.0 if rounded == 0.0 else rounded


def round_shares(value: float) -> float:
    """Round share quantities to 4 decimal places."""
    rounded = round(float(value), 4)
    return 0.0 if rounded == 0.0 else rounded


@dataclass
class Client:
    client_id: str
    full_name: str
    email: str
    phone: str
    dob: str  # YYYY-MM-DD
    state: str
    tier: str  # standard | premier | private_wealth
    kyc_status: str  # verified | pending_review | restricted
    risk_profile: str  # conservative | moderate | growth | aggressive
    tax_bracket: float  # e.g. 0.24, 0.32, 0.37
    advisor_id: str
    created_at: str
    insider_tickers: list[str] = field(default_factory=list)
    fee_waivers_used_12m: int = 0
    filing_status: str = "single"  # single | married_filing_jointly
    estimated_magi: float = 120000.0
    realized_net_cap_gain_loss_ytd: float = 0.0
    citizenship_country: str = "US"
    tax_residency_country: str = "US"
    accredited_investor: bool = True
    qualified_purchaser: bool = False
    estimated_net_worth: float = 0.0
    prior_year_agi: float = 0.0
    prior_year_tax_paid: float = 0.0
    prior_year_st_loss_carryforward: float = 0.0
    prior_year_lt_loss_carryforward: float = 0.0
    lifetime_gift_exemption_used: float = 0.0
    charitable_carryforward: float = 0.0
    charitable_carryforward_expiry_year: int | None = None
    amt_credit_carryforward: float = 0.0  # Form 8801 Minimum Tax Credit
    suspended_passive_loss_carryforward: float = 0.0  # Form 8582 §469 PAL
    investment_interest_carryforward: float = 0.0  # Form 4952 §163(d)
    ftc_passive_carryforward: float = 0.0  # Form 1116 Passive Basket
    ftc_general_carryforward: float = 0.0  # Form 1116 General Basket
    sec1231_nonrecaptured_loss_5yr: float = 0.0  # §1231(c) 5-year lookback
    state_residency_days_ytd: int = 0  # Statutory residency day-count log
    last_indirect_ira_rollover_date: str | None = None  # Bobrow 12-month log


@dataclass
class LinkedBank:
    bank_id: str
    client_id: str
    bank_name: str
    last4: str
    verified: bool
    ach_daily_limit: float


@dataclass
class Account:
    account_id: str
    client_id: str
    account_type: str  # individual_taxable | joint_taxable | traditional_ira | roth_ira | margin_individual
    status: str  # active | restricted_trade | frozen | closing
    cash_balance: float
    settled_cash: float
    margin_enabled: bool
    margin_debt: float
    options_level: int  # 0..3
    pdt_day_trades_5d: int
    opened_at: str
    linked_bank_id: str | None = None
    ira_contributions_ytd: float = 0.0
    rmd_required_ytd: float = 0.0
    rmd_taken_ytd: float = 0.0
    drip_enabled: bool = False
    non_deductible_basis: float = 0.0


@dataclass
class Security:
    symbol: str
    name: str
    asset_class: str  # equity | etf | fixed_income | money_market
    sector: str
    current_price: float
    marginable: bool
    maintenance_req_pct: float  # e.g. 0.30 for 30%
    substantially_identical_group: str | None  # e.g. "SP500_INDEX" for wash-sale grouping
    expense_ratio: float
    dividend_yield: float
    next_ex_div_date: str | None = None
    est_cap_gain_dist_pct: float = 0.0


@dataclass
class TaxLot:
    lot_id: str
    account_id: str
    symbol: str
    quantity: float
    cost_basis_per_share: float
    acquired_date: str  # YYYY-MM-DD
    wash_sale_disallowed_loss: float = 0.0


@dataclass
class Order:
    order_id: str
    account_id: str
    client_id: str
    symbol: str
    side: str  # buy | sell
    order_type: str  # market | limit
    quantity: float
    limit_price: float | None
    filled_price: float | None
    status: str  # open | filled | cancelled | rejected
    lot_selection: str  # fifo | lifo | min_tax | spec_id
    created_at: str  # YYYY-MM-DD
    filled_at: str | None
    settlement_date: str | None
    wash_sale_flagged: bool = False
    realized_gain_loss: float | None = None
    notes: str = ""


@dataclass
class Transfer:
    transfer_id: str
    client_id: str
    source_account_id: str
    destination_account_id: str
    transfer_type: str  # ach_deposit | ach_withdrawal | wire_outgoing | internal_journal | ira_contribution | rmd_distribution
    amount: float
    status: str  # pending | completed | on_hold | cancelled | rejected
    created_at: str
    settle_date: str | None
    fee: float = 0.0
    tax_year: int | None = None
    requires_compliance_approval: bool = False
    notes: str = ""


@dataclass
class ComplianceCase:
    case_id: str
    client_id: str
    account_id: str | None
    case_type: str  # wash_sale_alert | margin_call | trade_dispute | unauthorized_transfer | pdt_violation | fee_waiver_request | ira_excess_contribution | insider_blackout_block | advisor_escalation
    status: str  # open | under_review | resolved | escalated | denied
    summary: str
    related_id: str | None
    amount_at_issue: float
    created_at: str
    priority: str = "normal"  # low | normal | high | urgent
    resolution_notes: str = ""


@dataclass
class SpecialAsset:
    """Exotic holdings: defunct paper certificates, QSBS shares, ISO grants, Section 1256 futures, MLPs, 401(k) NUA stock, etc."""
    asset_id: str
    client_id: str
    account_id: str | None
    asset_type: str  # defunct_certificate | qsbs_stock | iso_grant | sec_1256_future | foreign_pfic | mlp_partnership | employer_401k_stock | restricted_83b_grant | inherited_ira_meta | foreign_dividend_stock
    name: str
    symbol: str
    jurisdiction: str
    acquired_date: str
    quantity: float
    cost_basis_total: float
    current_fmv_total: float
    metadata: dict[str, Any] = field(default_factory=dict)


@dataclass
class RelatedEntity:
    """Related parties & cross-border structures: Cayman/Irish HoldCos, spouses, grantor trusts, UTMAs, controlled LLCs."""
    entity_id: str
    client_id: str
    entity_name: str
    entity_type: str  # foreign_holding_co | us_holding_co | spouse_ira | grantor_trust | controlled_llc | minor_utma
    jurisdiction: str
    ownership_pct: float
    metadata: dict[str, Any] = field(default_factory=dict)


@dataclass
class HistoricalEvent:
    """Multi-year client historical timeline event (prior tax filings, carryforwards, RMDs, advisor notes, life events)."""
    event_id: str
    client_id: str
    event_date: str  # YYYY-MM-DD
    tax_year: int
    event_category: str  # prior_tax_filing | capital_loss_carryforward | prior_rmd | prior_roth_conversion | equity_vesting | advisor_call_note | life_event | cross_border_residency_log | market_rebalance
    event_title: str
    amount_usd: float
    jurisdiction: str
    tax_relevance_tag: str
    summary: str
    metadata: dict[str, Any] = field(default_factory=dict)


@dataclass
class WealthDB:
    reference_date: str  # YYYY-MM-DD, "today" in the simulated brokerage
    clients: dict[str, Client] = field(default_factory=dict)
    linked_banks: dict[str, LinkedBank] = field(default_factory=dict)
    accounts: dict[str, Account] = field(default_factory=dict)
    securities: dict[str, Security] = field(default_factory=dict)
    tax_lots: dict[str, TaxLot] = field(default_factory=dict)
    orders: dict[str, Order] = field(default_factory=dict)
    transfers: dict[str, Transfer] = field(default_factory=dict)
    compliance_cases: dict[str, ComplianceCase] = field(default_factory=dict)
    special_assets: dict[str, SpecialAsset] = field(default_factory=dict)
    related_entities: dict[str, RelatedEntity] = field(default_factory=dict)
    historical_events: dict[str, HistoricalEvent] = field(default_factory=dict)
    next_id_counters: dict[str, int] = field(
        default_factory=lambda: {
            "order": 1000,
            "transfer": 1000,
            "lot": 1000,
            "case": 1000,
        }
    )

    def to_dict(self) -> dict[str, Any]:
        # Fast direct field serialization (~10x faster than dataclasses.asdict for large DBs)
        out: dict[str, Any] = {
            "reference_date": self.reference_date,
            "clients": {
                k: {**v.__dict__, "insider_tickers": list(v.insider_tickers)}
                for k, v in sorted(self.clients.items())
            },
            "linked_banks": {k: dict(v.__dict__) for k, v in sorted(self.linked_banks.items())},
            "accounts": {k: dict(v.__dict__) for k, v in sorted(self.accounts.items())},
            "securities": {k: dict(v.__dict__) for k, v in sorted(self.securities.items())},
            "tax_lots": {k: dict(v.__dict__) for k, v in sorted(self.tax_lots.items())},
            "orders": {k: dict(v.__dict__) for k, v in sorted(self.orders.items())},
            "transfers": {k: dict(v.__dict__) for k, v in sorted(self.transfers.items())},
            "compliance_cases": {k: dict(v.__dict__) for k, v in sorted(self.compliance_cases.items())},
            "next_id_counters": dict(sorted(self.next_id_counters.items())),
        }
        if self.special_assets:
            out["special_assets"] = {
                k: {**v.__dict__, "metadata": dict(v.metadata)}
                for k, v in sorted(self.special_assets.items())
            }
        if self.related_entities:
            out["related_entities"] = {
                k: {**v.__dict__, "metadata": dict(v.metadata)}
                for k, v in sorted(self.related_entities.items())
            }
        if self.historical_events:
            out["historical_events"] = {
                k: {**v.__dict__, "metadata": dict(v.metadata)}
                for k, v in sorted(self.historical_events.items())
            }
        return out

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> WealthDB:
        return cls(
            reference_date=data["reference_date"],
            clients={k: Client(**v) for k, v in data.get("clients", {}).items()},
            linked_banks={k: LinkedBank(**v) for k, v in data.get("linked_banks", {}).items()},
            accounts={k: Account(**v) for k, v in data.get("accounts", {}).items()},
            securities={k: Security(**v) for k, v in data.get("securities", {}).items()},
            tax_lots={k: TaxLot(**v) for k, v in data.get("tax_lots", {}).items()},
            orders={k: Order(**v) for k, v in data.get("orders", {}).items()},
            transfers={k: Transfer(**v) for k, v in data.get("transfers", {}).items()},
            compliance_cases={
                k: ComplianceCase(**v) for k, v in data.get("compliance_cases", {}).items()
            },
            special_assets={k: SpecialAsset(**v) for k, v in data.get("special_assets", {}).items()},
            related_entities={
                k: RelatedEntity(**v) for k, v in data.get("related_entities", {}).items()
            },
            historical_events={
                k: HistoricalEvent(**v) for k, v in data.get("historical_events", {}).items()
            },
            next_id_counters=dict(
                data.get(
                    "next_id_counters",
                    {"order": 1000, "transfer": 1000, "lot": 1000, "case": 1000},
                )
            ),
        )

    def copy(self) -> WealthDB:
        # C-accelerated pickle round-trip is ~20x faster than copy.deepcopy on large DBs
        return pickle.loads(pickle.dumps(self, protocol=pickle.HIGHEST_PROTOCOL))

    def get_hash(self) -> str:
        """SHA-256 hash of canonical serialized DB state (tau2-bench DB reward)."""
        return hashlib.sha256(canonical_json(self.to_dict()).encode("utf-8")).hexdigest()

    def allocate_id(self, entity: str, prefix: str) -> str:
        val = self.next_id_counters.get(entity, 1000) + 1
        self.next_id_counters[entity] = val
        return f"{prefix}_{val}"
