import logging
from typing import Dict, List, Any, Tuple
from trading.ctrader_client import CTraderExchange
from trading.paper_exchange import PaperExchange
from core.rule_engine import RuleEngine

logger = logging.getLogger("AccountManager")

class AccountManager:
    """
    Manages multiple trading accounts and their rule validation.
    """

    def __init__(self):
        self.accounts: Dict[str, Dict[str, Any]] = {}
        self.rule_engine = RuleEngine()

    def add_account(self, account_id: str, config: Dict[str, Any], profile: Dict[str, Any]):
        """Adds a configured account to the pool."""
        broker_type = config.get("broker_type", "CTRADER")

        if broker_type == "CTRADER":
            exchange = CTraderExchange()
            # Explicitly override config via injection in a real system
            exchange.app_id = config.get("client_id")
            exchange.app_secret = config.get("client_secret")
            exchange.account_id = config.get("account_id")
            exchange.token = config.get("access_token")
        else:
            exchange = PaperExchange()

        self.accounts[account_id] = {
            "config": config,
            "profile": profile,
            "exchange": exchange,
            "connected": False
        }

        logger.info(f"Added Account {account_id} with profile {profile.get('name')}")

    def connect_all(self):
        for acc_id, acc_data in self.accounts.items():
            try:
                res = acc_data["exchange"].connect()
                if res.get("status") in ["ok", "connecting"]:
                    acc_data["connected"] = True
            except Exception as e:
                logger.error(f"Failed to connect account {acc_id}: {e}")

    def disconnect_all(self):
        for acc_id, acc_data in self.accounts.items():
            if hasattr(acc_data["exchange"], "disconnect"):
                acc_data["exchange"].disconnect()

    def get_exchanges(self) -> List[Tuple[str, Any, Dict]]:
        """Yields (account_id, exchange_instance, profile) for iteration."""
        return [(k, v["exchange"], v["profile"]) for k, v in self.accounts.items() if v["connected"]]
