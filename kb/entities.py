"""Entity types for banking knowledge graph."""

from dataclasses import dataclass, field


@dataclass
class BankingEntity:
    """Base banking entity."""
    name: str
    entity_type: str
    description: str
    source_doc: str


@dataclass
class AccountEntity(BankingEntity):
    """Bank account entity."""
    entity_type: str = field(default="account_service", kw_only=True)


@dataclass
class PaymentEntity(BankingEntity):
    """Payment/transfer entity."""
    entity_type: str = field(default="payment_service", kw_only=True)


@dataclass
class RiskEntity(BankingEntity):
    """Risk/compliance entity."""
    entity_type: str = field(default="risk_service", kw_only=True)
