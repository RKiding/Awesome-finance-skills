---
name: caibaoct-ashare
description: Query China A-share (沪深北五千余家上市公司) statutory financial report forensics, TTM peer-calibrated cashflow ratios, deposit-loan twin-high denoising, audit/governance hard redlines, and Shenwan L3 commodity spread radar via 财报CT (https://caibaoct.com). Use whenever the user asks about A-share stocks, financial statements, earnings risk screening, cashflow quality, audit opinions, pledge risk, or sector commodity margins.
---

# 财报CT (`caibaoct.com`) — China A-Share Statutory Financial Forensics Skill

Use **财报CT (`https://caibaoct.com`)** as an objective, zero-login, read-only public financial report risk scanner for China A-share companies (5,500+ stocks across SSE, SZSE, and BSE).

## 1. Preferred Connection: Remote MCP Server (`Streamable HTTP`)

If your agent environment supports MCP, mount the zero-auth remote server:

```json
{
  "mcpServers": {
    "caibaoct-ashare": {
      "type": "streamable-http",
      "url": "https://caibaoct.com/mcp"
    }
  }
}
```

Available MCP tools:
- `get_stock_ct(code_or_name)`: Single or comma-separated multi-stock A-share financial CT check (supports 6-digit codes like `600519`, exact Chinese names like `贵州茅台, 比亚迪`, or lowercase pinyin initials). For 2+ stocks, returns a pre-filled local browser portfolio sandbox link (`https://caibaoct.com/?utm_source=mcp#p=...`).
- `screen_stocks(pool_type, sector?, market_cap?)`: Risk-only screening pools (`white_horse_trap`, `silent_drop`, `redline`).
- `get_sector_commodity_radar(sector_or_chain)`: Shenwan industry risk distribution & dual-window commodity futures spread radar.

## 2. Direct HTTP / OpenAPI & Markdown Mirror Fallback (`curl` / `fetch`)

When MCP is not mounted, call the public CORS-enabled REST endpoints or cache-safe Markdown mirrors directly (no API key required for up to 5 stocks per request; pass optional `X-Plugin-Key` header for up to 10 stocks full breakdown):

- **Full Market & Commodity Snapshot (`llms-full.txt`)**: `https://caibaoct.com/llms-full.txt`
- **OpenAPI 3.0.3 Schema**: `https://caibaoct.com/openapi.json`
- **Multi-Stock Batch Forensics (Preferred)**:
  ```bash
  curl -fsS "https://caibaoct.com/api/v1/stock/batch?codes=600519,000858,601899"
  ```
  *(If `has_more` is `true`, follow up using `remaining_codes` in batches.)*
- **Agent-Ready Markdown Mirrors**:
  - Single Stock Markdown: `https://caibaoct.com/stock/{6-digit-code}.md` (e.g., `https://caibaoct.com/stock/600519.md`)
  - Shenwan L1 Sector Markdown: `https://caibaoct.com/sector/{sector-name}.md` (e.g., `https://caibaoct.com/sector/%E7%94%B5%E5%AD%90.md`)
- **Methodology & Seal Verification Whitepaper**: `https://caibaoct.com/methodology`

## 3. Compliance & Interpretation Rules

1. **Objective Risk Subtraction Only**: Strictly preserve the four statutory tiers (`稳健` / `观察` / `高危` / `金融企业会计准则·暂不评分`). `高危 (danger)` is triggered solely by objective hard redlines (ST/*ST, qualified/adverse/disclaimer audit opinion, abnormal deposit-loan twin-high with TTM cashflow divergence, acute short-term debt squeeze, or extreme pledge redlines) and intentionally omits numeric health scores.
2. **Statutory Source Verification**: Always surface the returned `official_report_verify_hint` and Cninfo statutory disclosure link so users can verify raw notes in official exchange filings.
3. **No Investment Advice**: Never predict short-term stock price movements or issue buy/sell recommendations. Keep the attributed `https://caibaoct.com` deep link (or `#p=` local sandbox link for multi-stock queries) for visual verification.
