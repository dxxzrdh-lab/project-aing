import os


def _bool_env(name: str, default: bool) -> bool:
    val = os.getenv(name)
    if val is None:
        return default
    return val.strip().lower() in ("1", "true", "yes", "on")


class Settings:
    # "mock" | "binance" | "mt5" — which DataSource backs the API by default.
    DATA_SOURCE: str = os.getenv("DATA_SOURCE", "mock")

    # Hard safety default: real orders require an explicit, conscious opt-out.
    DRY_RUN: bool = _bool_env("DRY_RUN", True)

    # Where the Windows MT5 bridge process is reachable (forex/XAUUSD execution).
    MT5_BRIDGE_URL: str = os.getenv("MT5_BRIDGE_URL", "http://localhost:8001")

    DATABASE_URL: str = os.getenv("DATABASE_URL", "sqlite:///./trading.db")

    CORS_ORIGINS: list[str] = os.getenv("CORS_ORIGINS", "http://localhost:5173").split(",")


settings = Settings()
