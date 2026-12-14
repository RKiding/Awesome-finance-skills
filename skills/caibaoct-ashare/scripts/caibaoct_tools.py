"""
Pure-stdlib HTTP & JSON-RPC client for 财报CT (`https://caibaoct.com`).
Zero third-party dependencies — safe to embed directly in JoinQuant, MyQuant, VN.PY, or minimal containers.
"""
from __future__ import annotations

import json
import os
import re
import urllib.error
import urllib.parse
import urllib.request
from typing import Any

VERSION = "9.0.0"
DEFAULT_BASE_URL = "https://caibaoct.com"
DEFAULT_MCP_URL = "https://caibaoct.com/mcp"


def _normalize_codes(codes: str | list[str] | tuple[str, ...]) -> list[str]:
    if isinstance(codes, str):
        parts = re.split(r"[,，;；、\s|/]+", codes.strip())
    else:
        parts = []
        for item in codes:
            parts.extend(re.split(r"[,，;；、\s|/]+", str(item).strip()))
    seen: set[str] = set()
    out: list[str] = []
    for raw in parts:
        tok = raw.strip()
        if not tok:
            continue
        # Normalize JoinQuant `.XSHG` / `.XSHE` or `SH600519` formats into 6-digit symbol automatically
        m_jq = re.match(r"^(?:SH|SZ|BJ)?(\d{6})(?:\.(?:XSHG|XSHE|SH|SZ|BJ))?$", tok, flags=re.IGNORECASE)
        clean = m_jq.group(1) if m_jq else tok
        key = clean.upper()
        if key not in seen:
            seen.add(key)
            out.append(clean)
    return out


class CaibaoCTClient:
    """Stateless read-only client for `https://caibaoct.com` OpenAPI & MCP endpoints."""

    def __init__(
        self,
        base_url: str | None = None,
        plugin_key: str | None = None,
        timeout: float = 20.0,
    ) -> None:
        raw_base = (base_url or os.environ.get("CAIBAOCT_BASE_URL") or DEFAULT_BASE_URL).strip().rstrip("/")
        self.base_url = raw_base or DEFAULT_BASE_URL
        self.plugin_key = (
            plugin_key
            if plugin_key is not None
            else (os.environ.get("CAIBAOCT_PLUGIN_KEY") or os.environ.get("X_PLUGIN_KEY") or "")
        ).strip()
        self.timeout = float(timeout)

    def _headers(self, extra: dict[str, str] | None = None) -> dict[str, str]:
        hdrs = {
            "Accept": "application/json",
            "User-Agent": f"caibaoct-python/{VERSION} (+https://caibaoct.com)",
        }
        if self.plugin_key:
            hdrs["X-Plugin-Key"] = self.plugin_key
        if extra:
            hdrs.update(extra)
        return hdrs

    def _get_json(self, path: str, params: dict[str, str] | None = None) -> dict[str, Any]:
        qs = f"?{urllib.parse.urlencode(params)}" if params else ""
        url = f"{self.base_url}{path}{qs}"
        req = urllib.request.Request(url, headers=self._headers(), method="GET")
        with urllib.request.urlopen(req, timeout=self.timeout) as resp:
            return json.loads(resp.read().decode("utf-8"))

    def get_stock_batch(self, codes: str | list[str] | tuple[str, ...]) -> list[dict[str, Any]]:
        """Fetch statutory financial CT summaries for 1..N stocks with automatic batch continuation."""
        pending = _normalize_codes(codes)
        if not pending:
            return []
        collected: list[dict[str, Any]] = []
        safety_rounds = 0
        while pending and safety_rounds < 50:
            safety_rounds += 1
            chunk = pending[:25]
            overflow = pending[25:]
            data = self._get_json("/api/v1/stock/batch", {"codes": ",".join(chunk)})
            items = data.get("items") or []
            if isinstance(items, list):
                collected.extend(items)
            rem = data.get("remaining_codes") or []
            pending = ([str(x) for x in rem] if data.get("has_more") and rem else []) + overflow
        return collected

    def filter_candidate_pool(
        self,
        codes: str | list[str] | tuple[str, ...],
        *,
        reject_watch: bool = False,
    ) -> tuple[list[str], list[dict[str, Any]]]:
        """
        Quantitative negative risk filter (排雷负向剔除滤网):
          - By default (`reject_watch=False`), vetoes only objective `#0002` statutory hard-redline stocks
            (`signal_level == "danger"`), preserving `safe`, `watch`, and `unrated` financial stocks.
          - Set `reject_watch=True` for conservative pools to also exclude `watch` tier candidates.
        Returns `(passed_symbols, vetoed_records)`.
        """
        items = self.get_stock_batch(codes)
        blocked_levels = {"danger", "watch"} if reject_watch else {"danger"}
        passed: list[str] = []
        vetoed: list[dict[str, Any]] = []
        for it in items:
            lvl = str(it.get("signal_level") or "")
            sym = str(it.get("symbol") or "")
            if lvl in blocked_levels:
                vetoed.append(
                    {
                        "symbol": sym,
                        "ts_code": it.get("ts_code"),
                        "name": it.get("name"),
                        "signal_level": lvl,
                        "signal_label": it.get("signal_label"),
                        "redline_count": it.get("redline_count")
                        or (it.get("governance_redlines") or {}).get("redline_count", 0),
                        "primary_conclusion": it.get("primary_conclusion"),
                        "official_report_verify_hint": it.get("official_report_verify_hint"),
                        "deep_link": it.get("deep_link"),
                    }
                )
            elif sym:
                passed.append(sym)
        return passed, vetoed

    def screen_risk_pool(
        self,
        pool_type: str = "redline",
        sector: str = "ALL",
        market_cap: str = "ALL",
    ) -> dict[str, Any]:
        return self._get_json(
            "/api/v1/market/pool",
            {"pool_type": pool_type, "sector": sector, "market_cap": market_cap},
        )

    def get_industry_radar(self, sector_or_chain: str = "ALL") -> dict[str, Any]:
        return self._get_json("/api/v1/industry/radar", {"sector_or_chain": sector_or_chain})


def get_stock_batch(
    codes: str | list[str] | tuple[str, ...],
    *,
    plugin_key: str | None = None,
    base_url: str | None = None,
) -> list[dict[str, Any]]:
    return CaibaoCTClient(base_url=base_url, plugin_key=plugin_key).get_stock_batch(codes)


def filter_candidate_pool(
    codes: str | list[str] | tuple[str, ...],
    *,
    reject_watch: bool = False,
    plugin_key: str | None = None,
    base_url: str | None = None,
) -> tuple[list[str], list[dict[str, Any]]]:
    return CaibaoCTClient(base_url=base_url, plugin_key=plugin_key).filter_candidate_pool(
        codes, reject_watch=reject_watch
    )


def screen_risk_pool(
    pool_type: str = "redline",
    sector: str = "ALL",
    market_cap: str = "ALL",
    *,
    plugin_key: str | None = None,
    base_url: str | None = None,
) -> dict[str, Any]:
    return CaibaoCTClient(base_url=base_url, plugin_key=plugin_key).screen_risk_pool(
        pool_type=pool_type, sector=sector, market_cap=market_cap
    )


def get_industry_radar(
    sector_or_chain: str = "ALL",
    *,
    plugin_key: str | None = None,
    base_url: str | None = None,
) -> dict[str, Any]:
    return CaibaoCTClient(base_url=base_url, plugin_key=plugin_key).get_industry_radar(
        sector_or_chain=sector_or_chain
    )
