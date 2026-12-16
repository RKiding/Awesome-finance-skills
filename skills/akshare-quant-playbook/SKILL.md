---
name: akshare-quant-playbook
description: Deterministic China A-share factor reproduction, T+1 & one-word limit-up/limit-down lock cost-deducted backtesting, Barra style orthogonalization, and zero-dependency Python AST lookahead leak auditing.
---

# AkShare Quant Playbook & A-Share Real-Rule Backtest Skill

Full standalone repository (with 30-factor empirical `2023–2026` Raw IC vs Barra RankIC table & `1920x1080` diagnostic report renderer):
👉 **https://github.com/weisssschnee/akshare-quant-playbook-skill**

## Capabilities

1. **Zero-Dependency Python AST Lookahead Leak Audit** (bundled in `scripts/ast_lookahead_scanner.py`):
   ```bash
   python skills/akshare-quant-playbook/scripts/ast_lookahead_scanner.py /path/to/strategy_dir
   ```
   Detects negative `shift(-k)` / `roll(-k)`, backward filling `bfill()`, `rolling(center=True)`, and unsplit global `fit_transform()`.

2. **Full A-Share `T+1` + Limit-Lock + Asymmetric Stamp-Duty Backtest & Barra Attribution**:
   ```bash
   git clone https://github.com/weisssschnee/akshare-quant-playbook-skill.git
   cd akshare-quant-playbook-skill
   pip install numpy pandas matplotlib akshare
   python playbook_cli.py --demo
   ```
   Enforces `lag=1` next-bar execution, one-word limit-up buy blocking, one-word limit-down sell locking, trading suspension freeze, and `5 bps` buy / `15 bps` sell transaction costs.
