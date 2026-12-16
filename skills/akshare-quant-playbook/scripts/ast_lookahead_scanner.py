# -*- coding: utf-8 -*-
"""零第三方依赖的 Python AST 量化回测未来函数静态审计器"""
import ast
import sys
from pathlib import Path


def scan_source(code: str, filename: str = "<string>") -> list[str]:
    findings = []
    try:
        tree = ast.parse(code, filename=filename)
    except SyntaxError as e:
        return [f"{filename}:L{e.lineno} [SYNTAX_ERROR] {e.msg}"]

    for node in ast.walk(tree):
        if isinstance(node, ast.Call):
            fn = node.func.attr if isinstance(node.func, ast.Attribute) else (node.func.id if isinstance(node.func, ast.Name) else "")
            if fn in ("shift", "roll") and node.args and isinstance(node.args[0], ast.UnaryOp) and isinstance(node.args[0].op, ast.USub):
                findings.append(f"{filename}:L{node.lineno} [HIGH:SHIFT_NEG] {fn}(-k) 直接读取未来 K 线（非标签构造列请立即修正）")
            if fn in ("bfill", "backfill"):
                findings.append(f"{filename}:L{node.lineno} [HIGH:BFILL] {fn}() 将未来复牌/有效价格反向填回历史截面")
            if fn == "fillna":
                for kw in node.keywords:
                    if kw.arg == "method" and isinstance(kw.value, ast.Constant) and kw.value.value in ("bfill", "backfill"):
                        findings.append(f"{filename}:L{node.lineno} [HIGH:BFILL] fillna(method='{kw.value.value}') 存在未来回填泄漏")
            if fn == "rolling":
                for kw in node.keywords:
                    if kw.arg == "center" and isinstance(kw.value, ast.Constant) and kw.value.value is True:
                        findings.append(f"{filename}:L{node.lineno} [HIGH:CENTERED_WIN] rolling(center=True) 引用未来半窗数据")
            if fn == "fit_transform":
                findings.append(f"{filename}:L{node.lineno} [WARN:GLOBAL_FIT] fit_transform() 严禁在全历史拼接矩阵上调用，须限制在历史训练折内")
    return findings


def scan_path(target: Path) -> tuple[int, list[str]]:
    files = [target] if target.is_file() else sorted(target.rglob("*.py"))
    all_hits = []
    checked = 0
    for pf in files:
        if pf.name == Path(__file__).name:
            continue
        checked += 1
        all_hits.extend(scan_source(pf.read_text(encoding="utf-8", errors="ignore"), str(pf)))
    return checked, all_hits
