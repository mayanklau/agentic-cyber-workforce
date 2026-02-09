"""
Core configuration for the Agentic Cyber Defense Workforce Platform.
Supports multiple environments with validation and type safety.
"""
from __future__ import annotations

import os
from enum import Enum
from functools import lru_cache
from typing import Optional

from pydantic import Field, field_validator
from pydantic_settings import BaseSettings


class Environment(str, Enum):
    DEVELOPMENT = "development"
    STAGING = "staging"
    PRODUCTION = "production"
    TESTING = "testing"


class LLMProvider(str, Enum):
    OPENAI = "openai"
    ANTHROPIC = "anthropic"
    LOCAL = "local"


class Settings(BaseSettings):
    """Application settings with environment variable support."""

    # Application
    APP_NAME: str = "Agentic Cyber Defense Workforce"
    APP_VERSION: str = "1.0.0"
    ENVIRONMENT: Environment = Environment.DEVELOPMENT
    DEBUG: bool = False
    SECRET_KEY: str = "change-me-in-production-use-openssl-rand-hex-32"
    API_PREFIX: str = "/api/v1"
    CORS_ORIGINS: list[str] = ["http://localhost:3000", "http://localhost:5173"]

    # Database
    DATABASE_URL: str = "postgresql+asyncpg://postgres:postgres@localhost:5432/agentic_cyber"
    DATABASE_POOL_SIZE: int = 20
    DATABASE_MAX_OVERFLOW: int = 10
    DATABASE_ECHO: bool = False

    # Redis
    REDIS_URL: str = "redis://localhost:6379/0"
    REDIS_CACHE_TTL: int = 300  # 5 minutes

    # Neo4j Knowledge Graph
    NEO4J_URI: str = "bolt://localhost:7687"
    NEO4J_USER: str = "neo4j"
    NEO4J_PASSWORD: str = "password"

    # Celery Task Queue
    CELERY_BROKER_URL: str = "redis://localhost:6379/1"
    CELERY_RESULT_BACKEND: str = "redis://localhost:6379/2"

    # LLM Configuration
    LLM_PROVIDER: LLMProvider = LLMProvider.OPENAI
    OPENAI_API_KEY: Optional[str] = None
    ANTHROPIC_API_KEY: Optional[str] = None
    LLM_MODEL: str = "gpt-4o"
    LLM_TEMPERATURE: float = 0.1
    LLM_MAX_TOKENS: int = 4096

    # Agent Configuration
    AGENT_MAX_CONCURRENT: int = 50
    AGENT_TIMEOUT_SECONDS: int = 300
    AGENT_RETRY_ATTEMPTS: int = 3
    AGENT_HEARTBEAT_INTERVAL: int = 30

    # Billing
    BILLING_ENABLED: bool = True
    BILLING_CYCLE_DAYS: int = 30
    BILLING_PER_ACTION_COST: float = 0.05
    BASE_AGENT_COST_USD: float = 99.0
    COST_PER_ACTION_USD: float = 0.05

    # Security
    JWT_ALGORITHM: str = "HS256"
    JWT_EXPIRATION_MINUTES: int = 60
    RATE_LIMIT_PER_MINUTE: int = 100

    # Monitoring
    SENTRY_DSN: Optional[str] = None
    PROMETHEUS_ENABLED: bool = True
    LOG_LEVEL: str = "INFO"

    @field_validator("SECRET_KEY")
    @classmethod
    def validate_secret_key(cls, v: str, info) -> str:
        env = info.data.get("ENVIRONMENT", Environment.DEVELOPMENT)
        if env == Environment.PRODUCTION and v == "change-me-in-production-use-openssl-rand-hex-32":
            raise ValueError("SECRET_KEY must be changed in production!")
        return v

    class Config:
        env_file = "configs/.env"
        env_file_encoding = "utf-8"
        case_sensitive = True


@lru_cache()
def get_settings() -> Settings:
    """Cached settings singleton."""
    return Settings()


# Workforce type definitions
WORKFORCE_TYPES = {
    "dlp": {
        "name": "DLP Agentic Workforce",
        "description": "Data Loss Prevention agents that create policies, triage incidents, investigate leaks, and execute response.",
        "agents": ["policy_creator", "incident_triager", "leak_investigator", "response_executor"],
        "base_cost": 299.0,
    },
    "appsec": {
        "name": "AppSec Agentic Workforce",
        "description": "Application Security agents that triage findings, assess exploitability, guide developers, and drive remediation.",
        "agents": ["finding_triager", "exploitability_assessor", "developer_guide", "remediation_driver"],
        "base_cost": 349.0,
    },
    "vm": {
        "name": "VM Agentic Workforce",
        "description": "Vulnerability Management agents that triage, prioritize, open tickets, validate patches, and close the loop.",
        "agents": ["vuln_triager", "prioritizer", "ticket_manager", "patch_validator", "loop_closer"],
        "base_cost": 399.0,
    },
    "cspm": {
        "name": "Cloud Security Agentic Workforce",
        "description": "Cloud Security agents that triage misconfigurations, investigate risks, coordinate remediation, and verify closure.",
        "agents": ["misconfig_triager", "risk_investigator", "remediation_coordinator", "closure_verifier"],
        "base_cost": 449.0,
    },
    "edr": {
        "name": "EDR Agentic Workforce",
        "description": "Endpoint Detection & Response agents automating SecOps and MDR analyst work.",
        "agents": ["alert_analyst", "threat_hunter", "incident_responder", "forensics_collector"],
        "base_cost": 499.0,
    },
    "xdr": {
        "name": "XDR Agentic Workforce",
        "description": "Extended Detection & Response with cross-domain correlation and unified investigation.",
        "agents": ["cross_domain_correlator", "unified_investigator", "automated_responder"],
        "base_cost": 599.0,
    },
}
