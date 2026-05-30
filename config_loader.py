"""AI Bravo — Typed Configuration with Pydantic Settings

Replaces the flat-dict config_loader.py with strongly-typed,
validated configuration using Pydantic BaseSettings.
"""

import os
from typing import Optional, Literal
from pydantic import Field
from pydantic_settings import BaseSettings


class BravoConfig(BaseSettings):
    """Strongly-typed configuration for the AI Bravo trading engine."""

    # ── Trading Mode ──
    mode: Literal["ctrader"] = Field("ctrader", alias="BRAVO_MODE")

    # ── cTrader Mode ──
    ctrader_client_id: Optional[str] = Field(None, alias="CTRADER_CLIENT_ID")
    ctrader_client_secret: Optional[str] = Field(None, alias="CTRADER_CLIENT_SECRET")
    ctrader_access_token: Optional[str] = Field(None, alias="CTRADER_ACCESS_TOKEN")
    ctrader_account_id: Optional[str] = Field(None, alias="CTRADER_ACCOUNT_ID")
    ctrader_environment: str = Field("live", alias="CTRADER_ENVIRONMENT")
    prop_firm: Optional[str] = Field(None, alias="PROP_FIRM")

    # ── Trading ──
    assets: str = Field("BTC", alias="BRAVO_ASSETS")
    interval: str = Field("1h", alias="BRAVO_INTERVAL")

    # ── ATLAS LLM ──
    llm_provider: str = Field("openai", alias="LLM_PROVIDER")
    llm_model: Optional[str] = Field(None, alias="LLM_MODEL")

    # ── API Keys ──
    openai_api_key: Optional[str] = Field(None, alias="OPENAI_API_KEY")
    anthropic_api_key: Optional[str] = Field(None, alias="ANTHROPIC_API_KEY")
    google_api_key: Optional[str] = Field(None, alias="GOOGLE_API_KEY")
    gemini_api_key: Optional[str] = Field(None, alias="GEMINI_API_KEY")
    groq_api_key: Optional[str] = Field(None, alias="GROQ_API_KEY")
    openrouter_api_key: Optional[str] = Field(None, alias="OPENROUTER_API_KEY")
    apifreellm_api_key: Optional[str] = Field(None, alias="APIFREELLM_API_KEY")
    news_api_key: Optional[str] = Field(None, alias="NEWS_API_KEY")

    # ── Dashboard / API ──
    dashboard_host: str = Field("127.0.0.1", alias="DASHBOARD_HOST")
    dashboard_port: int = Field(8000, alias="DASHBOARD_PORT")
    api_token: Optional[str] = Field(None, alias="BRAVO_API_TOKEN")

    # ── Telegram ──
    telegram_api_id: Optional[str] = Field(None, alias="TELEGRAM_API_ID")
    telegram_api_hash: Optional[str] = Field(None, alias="TELEGRAM_API_HASH")

    # ── Paths ──
    db_path: str = Field("data/db/telegram_intel.db", alias="BRAVO_DB_PATH")
    log_dir: str = Field("data/logs", alias="BRAVO_LOG_DIR")

    model_config = {
        "env_file": ".env",
        "env_file_encoding": "utf-8",
        "extra": "ignore",
        "populate_by_name": True,
    }

    @property
    def asset_list(self) -> list[str]:
        """Parse space-separated assets string into a list."""
        return [a.strip() for a in self.assets.split() if a.strip()]

    def to_legacy_dict(self) -> dict:
        """Backward-compatible dict for code that still reads CONFIG[key]."""
        return {
            "ctrader_client_id": self.ctrader_client_id,
            "ctrader_client_secret": self.ctrader_client_secret,
            "ctrader_access_token": self.ctrader_access_token,
            "ctrader_account_id": self.ctrader_account_id,
            "ctrader_environment": self.ctrader_environment,
            "prop_firm": self.prop_firm,
            "mode": self.mode,
            "assets": self.assets,
            "interval": self.interval,
            "llm_provider": self.llm_provider,
            "llm_model": self.llm_model,
            "openai_api_key": self.openai_api_key,
            "anthropic_api_key": self.anthropic_api_key,
            "google_api_key": self.google_api_key,
            "api_host": self.dashboard_host,
            "api_port": str(self.dashboard_port),
        }


# Singleton — backward compat: `from config_loader import CONFIG`
_config = BravoConfig()
CONFIG = _config.to_legacy_dict()
