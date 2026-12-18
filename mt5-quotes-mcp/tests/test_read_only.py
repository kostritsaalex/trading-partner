"""Static scan: the server's code cannot trade or log in (TP-US0744 AC 1, AC 2).

The allowlist is written out here on purpose and never imported from src, so a
change in src cannot widen what the test accepts.
"""

import ast
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "src"
FIXTURE = ROOT / "tests" / "fixtures" / "forbidden_call.py"

ALLOWED = {
    "initialize", "shutdown", "last_error", "terminal_info", "account_info",
    "symbol_info", "symbol_info_tick", "symbol_select", "symbols_get",
    "copy_rates_from_pos", "copy_ticks_range", "COPY_TICKS_ALL",
    "TICK_FLAG_BID", "TICK_FLAG_ASK",
    "TIMEFRAME_M1", "TIMEFRAME_M5", "TIMEFRAME_M15", "TIMEFRAME_M30",
    "TIMEFRAME_H1", "TIMEFRAME_H4", "TIMEFRAME_D1",
    "SYMBOL_TRADE_MODE_DISABLED", "SYMBOL_TRADE_MODE_LONGONLY",
    "SYMBOL_TRADE_MODE_SHORTONLY", "SYMBOL_TRADE_MODE_CLOSEONLY",
    "SYMBOL_TRADE_MODE_FULL",
}
FORBIDDEN = {
    "order_send", "order_check", "order_calc_margin", "order_calc_profit",
    "positions_get", "positions_total", "orders_get", "orders_total",
    "history_orders_get", "history_deals_get",
}
CREDENTIAL_KEYWORDS = {"login", "password", "server"}


def scan_source(text: str) -> list[str]:
    """Return one finding per forbidden use of the MetaTrader5 module."""
    tree = ast.parse(text)
    aliases = set()
    hits = []
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for name in node.names:
                if name.name == "MetaTrader5":
                    aliases.add(name.asname or name.name)
        elif isinstance(node, ast.ImportFrom) and node.module == "MetaTrader5":
            hits.append(f"from-import:{node.lineno}")

    attribute_values = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Attribute) and isinstance(node.value, ast.Name) \
                and node.value.id in aliases:
            attribute_values.add(id(node.value))
            if node.attr in FORBIDDEN:
                hits.append(f"forbidden:{node.attr}:{node.lineno}")
            elif node.attr not in ALLOWED:
                hits.append(f"not-allowed:{node.attr}:{node.lineno}")

    for node in ast.walk(tree):
        # The module object itself may only be used as `mt5.<attr>`; passing it
        # on (getattr, aliasing) would hide what is called.
        if isinstance(node, ast.Name) and node.id in aliases \
                and id(node) not in attribute_values:
            hits.append(f"module-use:{node.lineno}")
        if not (isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute)
                and isinstance(node.func.value, ast.Name)
                and node.func.value.id in aliases):
            continue
        func = node.func.attr
        starred = any(isinstance(a, ast.Starred) for a in node.args) or \
            any(k.arg is None for k in node.keywords)
        if func == "initialize":
            keywords = {k.arg for k in node.keywords}
            if len(node.args) > 1 or keywords & CREDENTIAL_KEYWORDS or starred:
                hits.append(f"initialize:{node.lineno}")
        elif func == "symbol_select":
            ok = (len(node.args) == 2 and not node.keywords and not starred
                  and isinstance(node.args[1], ast.Constant)
                  and node.args[1].value is True)
            if not ok:
                hits.append(f"symbol_select:{node.lineno}")
    return hits


def test_src_has_no_forbidden_mt5_use():
    files = sorted(SRC.rglob("*.py"))
    assert files, "no source files found"
    hits = {str(f.relative_to(ROOT)): scan_source(f.read_text(encoding="utf-8"))
            for f in files}
    assert {f: h for f, h in hits.items() if h} == {}


def test_only_mt5_read_imports_metatrader5():
    importers = [f.name for f in SRC.rglob("*.py")
                 if "MetaTrader5" in f.read_text(encoding="utf-8")]
    assert importers == ["mt5_read.py"]


def test_scanner_reports_each_forbidden_form_in_fixture():
    hits = scan_source(FIXTURE.read_text(encoding="utf-8"))
    assert hits == [
        "forbidden:order_send:6",
        "initialize:7",
        "symbol_select:8",
        "symbol_select:9",
        "symbol_select:10",
    ]


def test_scanner_accepts_the_allowed_forms():
    text = (
        "import MetaTrader5 as mt5\n"
        "mt5.initialize(path)\n"
        "mt5.symbol_select(s, True)\n"
        "mt5.copy_rates_from_pos(s, mt5.TIMEFRAME_H1, 0, 10)\n"
    )
    assert scan_source(text) == []


def test_scanner_rejects_evasions():
    text = (
        "import MetaTrader5 as mt5\n"
        "from MetaTrader5 import order_send\n"
        "m = mt5\n"
        "mt5.initialize(path, login=1)\n"
        "mt5.initialize(**opts)\n"
        "mt5.symbol_select(s, 1)\n"
        "mt5.version()\n"
    )
    assert scan_source(text) == [
        "from-import:2",
        "not-allowed:version:7",
        "module-use:3",
        "initialize:4",
        "initialize:5",
        "symbol_select:6",
    ]
