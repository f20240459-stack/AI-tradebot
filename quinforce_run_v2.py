#!/usr/bin/env python3
"""
Quinforce v2 — Standalone Runner
Put this file in the same folder as Quinforce_v2.html and run:
    python quinforce_run_v2.py
"""

import subprocess, sys, os, threading, time, webbrowser, math, json
from pathlib import Path
from datetime import datetime, timedelta

HERE = Path(__file__).parent
PORT = 5050

PACKAGES = [
    "flask", "flask-cors", "flask-socketio",
    "python-socketio", "eventlet",
    "numpy", "pandas", "pyarrow",
    "yfinance", "requests",
]

def ensure_packages():
    import importlib
    missing = []
    pkg_map = {
        "flask":"flask","flask-cors":"flask_cors","flask-socketio":"flask_socketio",
        "python-socketio":"socketio","eventlet":"eventlet","numpy":"numpy",
        "pandas":"pandas","pyarrow":"pyarrow","yfinance":"yfinance","requests":"requests",
    }
    for pkg, mod in pkg_map.items():
        try: importlib.import_module(mod)
        except ImportError: missing.append(pkg)
    if missing:
        print(f"\n  Installing: {', '.join(missing)} ...")
        subprocess.check_call([sys.executable, "-m", "pip", "install", "--quiet"] + missing)
        print("  Done.\n")
NIFTY500_SYMBOLS = [
    "360ONE", "3MINDIA", "ABB", "ACC", "ACMESOLAR", "AIAENG", "APLAPOLLO",
    "AUBANK", "AWL", "AADHARHFC", "AARTIIND", "AAVAS", "ABBOTINDIA",
    "ACE", "ADANIENSOL", "ADANIENT", "ADANIGREEN", "ADANIPORTS",
    "ADANIPOWER", "ATGL", "ABCAPITAL", "ABFRL", "ABLBL", "ABREL",
    "ABSLAMC", "AEGISLOG", "AEGISVOPAK", "AFCONS", "AFFLE", "AJANTPHARM",
    "AKUMS", "AKZOINDIA", "APLLTD", "ALKEM", "ALKYLAMINE", "ALOKINDS",
    "ARE&M", "AMBER", "AMBUJACEM", "ANANDRATHI", "ANANTRAJ", "ANGELONE",
    "APARINDS", "APOLLOHOSP", "APOLLOTYRE", "APTUS", "ASAHIINDIA",
    "ASHOKLEY", "ASIANPAINT", "ASTERDM", "ASTRAZEN", "ASTRAL", "ATHERENERG",
    "ATUL", "AUROPHARMA", "AIIL", "DMART", "AXISBANK", "BASF", "BEML",
    "BLS", "BSE", "BAJAJ-AUTO", "BAJFINANCE", "BAJAJFINSV", "BAJAJHLDNG",
    "BAJAJHFL", "BALKRISIND", "BALRAMCHIN", "BANDHANBNK", "BANKBARODA",
    "BANKINDIA", "MAHABANK", "BATAINDIA", "BAYERCROP", "BERGEPAINT",
    "BDL", "BEL", "BHARATFORG", "BHEL", "BPCL", "BHARTIARTL",
    "BHARTIHEXA", "BIKAJI", "BIOCON", "BSOFT", "BLUEDART", "BLUEJET",
    "BLUESTARCO", "BBTC", "BOSCHLTD", "FIRSTCRY", "BRIGADE", "BRITANNIA",
    "MAPMYINDIA", "CCL", "CESC", "CGPOWER", "CRISIL", "CAMPUS",
    "CANFINHOME", "CANBK", "CAPLIPOINT", "CGCL", "CARBORUNIV",
    "CASTROLIND", "CEATLTD", "CENTRALBK", "CDSL", "CENTURYPLY", "CERA",
    "CHALET", "CHAMBLFERT", "CHENNPETRO", "CHOICEIN", "CHOLAHLDNG",
    "CHOLAFIN", "CIPLA", "CUB", "CLEAN", "COALINDIA", "COCHINSHIP",
    "COFORGE", "COHANCE", "COLPAL", "CAMS", "CONCORDBIO", "CONCOR",
    "COROMANDEL", "CRAFTSMAN", "CREDITACC", "CROMPTON", "CUMMINSIND",
    "CYIENT", "DCMSHRIRAM", "DLF", "DOMS", "DABUR", "DALBHARAT",
    "DATAPATTNS", "DEEPAKFERT", "DEEPAKNTR", "DELHIVERY", "DEVYANI",
    "DIVISLAB", "DIXON", "AGARWALEYE", "LALPATHLAB", "DRREDDY",
    "EIDPARRY", "EIHOTEL", "EICHERMOT", "ELECON", "ELGIEQUIP", "EMAMILTD",
    "EMCURE", "ENDURANCE", "ENGINERSIN", "ERIS", "ESCORTS", "ETERNAL",
    "EXIDEIND", "NYKAA", "FEDERALBNK", "FACT", "FINCABLES", "FINPIPE",
    "FSL", "FIVESTAR", "FORCEMOT", "FORTIS", "GAIL", "GVT&D", "GMRAIRPORT",
    "GRSE", "GICRE", "GILLETTE", "GLAND", "GLAXO", "GLENMARK", "MEDANTA",
    "GODIGIT", "GPIL", "GODFRYPHLP", "GODREJAGRO", "GODREJCP",
    "GODREJIND", "GODREJPROP", "GRANULES", "GRAPHITE", "GRASIM", "GRAVITA",
    "GESHIP", "FLUOROCHEM", "GUJGASLTD", "GMDCLTD", "GSPL", "HEG",
    "HBLENGINE", "HCLTECH", "HDFCAMC", "HDFCBANK", "HDFCLIFE", "HFCL",
    "HAPPSTMNDS", "HAVELLS", "HEROMOTOCO", "HEXT", "HSCL", "HINDALCO",
    "HAL", "HINDCOPPER", "HINDPETRO", "HINDUNILVR", "HINDZINC",
    "POWERINDIA", "HOMEFIRST", "HONASA", "HONAUT", "HUDCO", "HYUNDAI",
    "ICICIBANK", "ICICIGI", "ICICIPRULI", "IDBI", "IDFCFIRSTB", "IFCI",
    "IIFL", "INOXINDIA", "IRB", "IRCON", "ITCHOTELS", "ITC", "ITI",
    "INDGN", "INDIACEM", "INDIAMART", "INDIANB", "IEX", "INDHOTEL", "IOC",
    "IOB", "IRCTC", "IRFC", "IREDA", "IGL", "INDUSTOWER", "INDUSINDBK",
    "NAUKRI", "INFY", "INOXWIND", "INTELLECT", "INDIGO", "IGIL", "IKS",
    "IPCALAB", "JBCHEPHARM", "JKCEMENT", "JBMA", "JKTYRE", "JMFINANCIL",
    "JSWCEMENT", "JSWENERGY", "JSWINFRA", "JSWSTEEL", "JPPOWER", "J&KBANK",
    "JINDALSAW", "JSL", "JINDALSTEL", "JIOFIN", "JUBLFOOD", "JUBLINGREA",
    "JUBLPHARMA", "JWL", "JYOTHYLAB", "JYOTICNC", "KPRMILL", "KEI",
    "KPITTECH", "KSB", "KAJARIACER", "KPIL", "KALYANKJIL", "KARURVYSYA",
    "KAYNES", "KEC", "KFINTECH", "KIRLOSBROS", "KIRLOSENG", "KOTAKBANK",
    "KIMS", "LTF", "LTTS", "LICHSGFIN", "LTFOODS", "LTIM", "LT",
    "LATENTVIEW", "LAURUSLABS", "THELEELA", "LEMONTREE", "LICI",
    "LINDEINDIA", "LLOYDSME", "LODHA", "LUPIN", "MMTC", "MRF", "MGL",
    "MAHSCOOTER", "MAHSEAMLES", "M&MFIN", "M&M", "MANAPPURAM", "MRPL",
    "MANKIND", "MARICO", "MARUTI", "MFSL", "MAXHEALTH", "MAZDOCK",
    "METROPOLIS", "MINDACORP", "MSUMI", "MOTILALOFS", "MPHASIS", "MCX",
    "MUTHOOTFIN", "NATCOPHARM", "NBCC", "NCC", "NHPC", "NLCINDIA", "NMDC",
    "NSLNISP", "NTPCGREEN", "NTPC", "NH", "NATIONALUM", "NAVA",
    "NAVINFLUOR", "NESTLEIND", "NETWEB", "NEULANDLAB", "NEWGEN",
    "NAM-INDIA", "NIVABUPA", "NUVAMA", "NUVOCO", "OBEROIRLTY", "ONGC",
    "OIL", "OLAELEC", "OLECTRA", "PAYTM", "ONESOURCE", "OFSS", "POLICYBZR",
    "PCBL", "PGEL", "PIIND", "PNBHOUSING", "PTCIL", "PVRINOX", "PAGEIND",
    "PATANJALI", "PERSISTENT", "PETRONET", "PFIZER", "PHOENIXLTD",
    "PIDILITIND", "PPLPHARMA", "POLYMED", "POLYCAB", "POONAWALLA", "PFC",
    "POWERGRID", "PRAJIND", "PREMIERENE", "PRESTIGE", "PGHH", "PNB",
    "RRKABEL", "RBLBANK", "RECLTD", "RHIM", "RITES", "RADICO", "RVNL",
    "RAILTEL", "RAINBOW", "RKFORGE", "RCF", "REDINGTON", "RELIANCE",
    "RELINFRA", "RPOWER", "SBFC", "SBICARD", "SBILIFE", "SJVN", "SRF",
    "SAGILITY", "SAILIFE", "SAMMAANCAP", "MOTHERSON", "SAPPHIRE", "SARDAEN",
    "SAREGAMA", "SCHAEFFLER", "SCHNEIDER", "SCI", "SHREECEM", "SHRIRAMFIN",
    "SHYAMMETL", "ENRIN", "SIEMENS", "SIGNATURE", "SOBHA", "SOLARINDS",
    "SONACOMS", "SONATSOFTW", "STARHEALTH", "SBIN", "SAIL", "SUMICHEM",
    "SUNPHARMA", "SUNTV", "SUNDARMFIN", "SUNDRMFAST", "SUPREMEIND",
    "SUZLON", "SWANCORP", "SWIGGY", "SYNGENE", "SYRMA", "TBOTEK",
    "TVSMOTOR", "TATACHEM", "TATACOMM", "TCS", "TATACONSUM", "TATAELXSI",
    "TATAINVEST", "TMPV", "TATAPOWER", "TATASTEEL", "TATATECH", "TTML",
    "TECHM", "TECHNOE", "TEJASNET", "NIACL", "RAMCOCEM", "THERMAX",
    "TIMKEN", "TITAGARH", "TITAN", "TORNTPHARM", "TORNTPOWER", "TARIL",
    "TRENT", "TRIDENT", "TRIVENI", "TRITURBINE", "TIINDIA", "UCOBANK",
    "UNOMINDA", "UPL", "UTIAMC", "ULTRACEMCO", "UNIONBANK", "UBL",
    "UNITDSPR", "USHAMART", "VGUARD", "DBREALTY", "VTL", "VBL",
    "MANYAVAR", "VEDL", "VENTIVE", "VIJAYA", "VMM", "IDEA", "VOLTAS",
    "WAAREEENER", "WELCORP", "WELSPUNLIV", "WHIRLPOOL", "WIPRO",
    "WOCKPHARMA", "YESBANK", "ZFCVINDIA", "ZEEL", "ZENTEC", "ZENSARTECH",
    "ZYDUSLIFE", "ECLERX"
]

# Yahoo Finance uses .NS suffix for NSE cash-equity symbols.
# Keep this list separate so the rest of the code can iterate over Yahoo-ready tickers.
NIFTY_SAMPLE = [f"{s}.NS" for s in NIFTY500_SYMBOLS]

def create_backend():
    ensure_packages()
    from flask import Flask, jsonify, request, send_file
    from flask_cors import CORS
    from flask_socketio import SocketIO, emit
    import numpy as np
    import pandas as pd

    app = Flask(__name__)
    CORS(app)
    socketio = SocketIO(app, cors_allowed_origins="*", async_mode="threading")

    HTML_FILE  = HERE / "Quinforce_v2.html"
    DATA_DIR   = HERE / "quinforce_data"
    EXPORT_DIR = HERE / "quinforce_exports"
    DATA_DIR.mkdir(exist_ok=True)
    EXPORT_DIR.mkdir(exist_ok=True)

    CONFIG_FILE = DATA_DIR / "config.json"

    DEFAULTS = {
        "start_capital":1_000_000.0, "lookback":252, "skip":0, "holdings":20,
        "rebalance_days":15, "vol_window":63, "max_weight":0.10,
        "fee_bps":12.0, "slippage_bps":8.0, "participation_rate":0.10,
        "adv_window":20, "min_adv_abs_inr":500_000.0,
        "data_provider":"yfinance", "zerodha_api_key":"", "zerodha_api_secret":"",
        "zerodha_access_token":"", "vantage_api_key":"",
        "backtest_start":"2023-01-01", "data_path":"",

        # ── Dynamic (ATR-adaptive, profit-ratcheting) stop loss ──
        # Stop distance scales with each stock's OWN recent volatility (ATR)
        # instead of one fixed % for every name, and tightens automatically
        # as a position racks up profit (locks in gains). See _compute_atr /
        # the dynamic-stop block inside _compute_weights for the formula.
        "use_dynamic_stop": True,
        "atr_window": 14,
        "stop_atr_mult_base": 3.0,   # trail width = base ATR multiple while gain < mid threshold
        "stop_atr_mult_mid": 2.0,    # tighter multiple once gain >= stop_mid_gain_pct
        "stop_mid_gain_pct": 0.10,
        "stop_atr_mult_high": 1.5,   # tightest multiple once gain >= stop_high_gain_pct
        "stop_high_gain_pct": 0.20,
        "stop_max_loss_pct": 0.08,   # hard floor: never risk more than this from entry

        # yfinance speed/caching controls. These are intentionally conservative
        # to reduce Yahoo throttling while still being much faster than 500
        # one-symbol requests.
        "yf_use_cache": True,
        "yf_chunk_size": 75,
        "yf_threads": 8,
        "yf_timeout": 20,
        "yf_cache_max_age_hours": 18,
    }

    def load_cfg():
        if CONFIG_FILE.exists():
            with open(CONFIG_FILE) as f: saved = json.load(f)
            return {**DEFAULTS, **saved}
        return dict(DEFAULTS)

    def save_cfg(c):
        with open(CONFIG_FILE, "w") as f: json.dump(c, f, indent=2)

    cfg = load_cfg()

    _bt_state = {
        "running": False,
        "run_id":  None,
        "pct":     0,
        "msg":     "",
        "error":   None,
        "done":    False,
    }

    PAPER_INITIAL_CAPITAL = 1_000_000.0
    paper_lock = threading.Lock()

    def _stop_cfg():
        """Pulls the live dynamic-stop parameters from cfg (editable via Settings)."""
        return {
            "atr_window":     int(cfg.get("atr_window", 14)),
            "mult_base":      float(cfg.get("stop_atr_mult_base", 3.0)),
            "mult_mid":       float(cfg.get("stop_atr_mult_mid", 2.0)),
            "mid_gain_pct":   float(cfg.get("stop_mid_gain_pct", 0.10)),
            "mult_high":      float(cfg.get("stop_atr_mult_high", 1.5)),
            "high_gain_pct":  float(cfg.get("stop_high_gain_pct", 0.20)),
            "max_loss_pct":   float(cfg.get("stop_max_loss_pct", 0.08)),
            "enabled":        bool(cfg.get("use_dynamic_stop", True)),
        }

    def _fresh_paper_state():
        return {
            "running": False,
            "capital": PAPER_INITIAL_CAPITAL,
            "positions": {},
            "trades": [],
            "signals": [],
            "signal_date": None,
            "session_count": 0,
            "last_refresh": None,
            "error": None,
        }

    paper_state = _fresh_paper_state()

    def _paper_snapshot(extra=None):
        snap = {
            "running": bool(paper_state["running"]),
            "capital": float(paper_state["capital"]),
            "positions": paper_state["positions"],
            "trades": paper_state["trades"],
            "signals": paper_state["signals"],
            "signal_date": paper_state["signal_date"],
            "session_count": int(paper_state["session_count"]),
            "last_refresh": paper_state["last_refresh"],
            "error": paper_state["error"],
            "initial_capital": PAPER_INITIAL_CAPITAL,
            "stop_config": {**_stop_cfg(), "type": "atr_dynamic"},
        }
        if extra:
            snap.update(extra)
        return snap

    def _paper_invested():
        return sum(float(p["shares"]) * float(p["current_price"]) for p in paper_state["positions"].values())

    def _paper_atr_mult(pos, sc):
        """Profit-ratcheting ATR multiple: the further a position is in profit
        (measured off its high-water mark), the tighter (smaller) the ATR
        multiple, so the trailing stop clamps in to lock in gains."""
        high = float(pos.get("high_price") or pos.get("current_price") or pos.get("avg_price") or 0)
        avg  = float(pos.get("avg_price") or 0)
        gain = (high / avg - 1) if avg > 0 else 0
        if gain >= sc["high_gain_pct"]:
            return sc["mult_high"]
        if gain >= sc["mid_gain_pct"]:
            return sc["mult_mid"]
        return sc["mult_base"]

    def _paper_stop_price(pos):
        """Dynamic stop = max(hard % floor from entry, ATR-trailing stop).
        ATR makes the trail width adapt to THIS stock's own recent volatility;
        the hard floor caps worst-case single-name risk regardless of ATR."""
        sc    = _stop_cfg()
        high  = float(pos.get("high_price") or pos.get("current_price") or pos.get("avg_price") or 0)
        avg   = float(pos.get("avg_price") or 0)
        atr   = float(pos.get("atr") or 0)
        floor_stop = avg * (1 - sc["max_loss_pct"])
        if sc["enabled"] and atr > 0:
            mult = _paper_atr_mult(pos, sc)
            atr_stop = high - mult * atr
        else:
            # Dynamic mode off, or ATR unavailable (e.g. brand-new listing) —
            # fall back to the hard floor only.
            atr_stop = 0
        return max(floor_stop, atr_stop)

    def _paper_refresh_stop(pos, price=None):
        if price and price > 0:
            pos["current_price"] = float(price)
        current = float(pos.get("current_price") or 0)
        avg = float(pos.get("avg_price") or 0)
        pos["high_price"] = max(float(pos.get("high_price") or avg or 0), current)
        pos["stop_price"] = max(float(pos.get("stop_price") or 0), _paper_stop_price(pos))

    def _paper_sell(sym, price, action="SELL"):
        pos = paper_state["positions"].get(sym)
        if not pos or not price or price <= 0:
            return False
        proceeds = float(pos["shares"]) * float(price)
        paper_state["capital"] += proceeds
        paper_state["trades"].insert(0, {
            "time": datetime.now().strftime("%d/%m/%Y, %H:%M:%S"),
            "symbol": sym,
            "action": action,
            "shares": float(pos["shares"]),
            "price": float(price),
            "value": proceeds,
            "cash_after": float(paper_state["capital"]),
        })
        del paper_state["positions"][sym]
        return True

    def _paper_apply_stops():
        stopped = []
        for sym in list(paper_state["positions"].keys()):
            pos = paper_state["positions"][sym]
            _paper_refresh_stop(pos)
            price = float(pos.get("current_price") or 0)
            stop_price = float(pos.get("stop_price") or 0)
            if price > 0 and stop_price > 0 and price <= stop_price:
                if _paper_sell(sym, price, "STOP"):
                    stopped.append(sym)
        return stopped

    def _paper_price_fetch(symbols):
        import yfinance as yf
        prices = {}
        for sym in symbols:
            try:
                ticker = sym if "." in sym else f"{sym}.NS"
                h = yf.Ticker(ticker).history(period="2d", auto_adjust=True)
                if not h.empty:
                    prices[sym] = float(h["Close"].iloc[-1])
            except Exception:
                pass
        return prices

    def _paper_execute_signals(signals, live_prices, atr_map=None):
        atr_map = atr_map or {}
        target_map = {s["symbol"]: s for s in signals}
        for sym, price in live_prices.items():
            if sym in paper_state["positions"] and price and price > 0:
                _paper_refresh_stop(paper_state["positions"][sym], price)

        stopped = set(_paper_apply_stops())

        for sym in list(paper_state["positions"].keys()):
            paper_state["positions"][sym]["signal"] = "HOLD" if sym in target_map else "SELL"

        for sym in list(paper_state["positions"].keys()):
            if sym not in target_map:
                pos = paper_state["positions"][sym]
                price = live_prices.get(sym) or float(pos.get("current_price") or 0)
                _paper_sell(sym, price, "SELL")

        total_value = float(paper_state["capital"]) + _paper_invested()
        for sig in signals:
            sym = sig["symbol"]
            if sym in stopped:
                continue
            price = live_prices.get(sym) or float(paper_state["positions"].get(sym, {}).get("current_price") or 0)
            if not price or price <= 0:
                continue
            target_value = total_value * float(sig.get("target_weight") or 0)
            current_value = float(paper_state["positions"].get(sym, {}).get("shares") or 0) * price
            diff = target_value - current_value
            if diff > 500 and paper_state["capital"] >= diff:
                shares = diff / price
                paper_state["capital"] -= diff
                if sym in paper_state["positions"]:
                    old = paper_state["positions"][sym]
                    new_shares = float(old["shares"]) + shares
                    avg_price = ((float(old["avg_price"]) * float(old["shares"])) + (price * shares)) / new_shares
                    pos = {
                        "shares": new_shares,
                        "avg_price": avg_price,
                        "current_price": float(price),
                        "high_price": max(float(old.get("high_price") or old.get("current_price") or price), float(price)),
                        "stop_price": float(old.get("stop_price") or 0),
                        "atr": float(atr_map.get(sym, old.get("atr") or 0)),
                        "signal": "BUY",
                    }
                else:
                    pos = {
                        "shares": shares,
                        "avg_price": float(price),
                        "current_price": float(price),
                        "high_price": float(price),
                        "stop_price": 0,
                        "atr": float(atr_map.get(sym, 0)),
                        "signal": "BUY",
                    }
                _paper_refresh_stop(pos, price)
                paper_state["positions"][sym] = pos
                paper_state["trades"].insert(0, {
                    "time": datetime.now().strftime("%d/%m/%Y, %H:%M:%S"),
                    "symbol": sym,
                    "action": "BUY",
                    "shares": shares,
                    "price": float(price),
                    "value": diff,
                    "cash_after": float(paper_state["capital"]),
                })
            elif sym in paper_state["positions"]:
                if sym in atr_map:
                    paper_state["positions"][sym]["atr"] = float(atr_map[sym])
                _paper_refresh_stop(paper_state["positions"][sym], price)
                paper_state["positions"][sym]["signal"] = "HOLD"

        if len(paper_state["trades"]) > 500:
            paper_state["trades"] = paper_state["trades"][:500]
        return list(stopped)

    def strip_tz(panels):
        """Remove timezone from index so comparisons with naive Timestamps work."""
        for k in panels:
            if hasattr(panels[k].index, 'tz') and panels[k].index.tz is not None:
                panels[k].index = panels[k].index.tz_localize(None)
        return panels

    @app.route("/")
    def index():
        if HTML_FILE.exists(): return send_file(HTML_FILE)
        return "<h2>Quinforce_v2.html not found. Place it next to quinforce_run_v2.py</h2>", 404

    @app.route("/api/config", methods=["GET"])
    def get_config():
        safe = {k:v for k,v in cfg.items() if "secret" not in k and "token" not in k}
        return jsonify(safe)

    @app.route("/api/config", methods=["POST"])
    def set_config():
        cfg.update(request.json or {})
        save_cfg(cfg)
        return jsonify({"status":"ok","message":"Configuration saved."})

    @app.route("/api/dashboard")
    def dashboard():
        metrics, curve = {}, []
        f = EXPORT_DIR / "equity_ledger.csv"
        if f.exists():
            try:
                ledger = pd.read_csv(f, index_col=0, parse_dates=True)
                r = ledger["daily_return"].dropna()
                if len(r) > 1:
                    eq = (1+r).cumprod()
                    years = max(len(r)/252, 1/252)
                    vol = r.std(ddof=0)
                    metrics = {
                        "total_return_pct": round((eq.iloc[-1]-1)*100, 2),
                        "cagr_pct":         round((eq.iloc[-1]**(1/years)-1)*100, 2),
                        "sharpe":           round(r.mean()/vol*math.sqrt(252), 3) if vol>0 else 0,
                        "max_drawdown_pct": round(float((eq/eq.cummax()-1).min()*100), 2),
                        "win_rate_pct":     round(float((r>0).mean()*100), 2),
                        "final_equity":     round(float(ledger["equity"].iloc[-1]), 2),
                        "start_capital":    float(cfg["start_capital"]),
                    }
                    curve = [{"date":str(d.date()),"equity":float(v)}
                             for d,v in zip(ledger.index[-252:], ledger["equity"].iloc[-252:])]
            except Exception as e:
                print(f"  [Dashboard] Error reading ledger: {e}")
        return jsonify({"strategy_metrics":metrics,"equity_curve":curve,"data_provider":cfg.get("data_provider","yfinance")})

    # ── Backtest ──────────────────────────────────────────────────

    @app.route("/api/backtest/run", methods=["POST"])
    def run_bt():
        if _bt_state["running"]:
            return jsonify({"status":"already_running","message":"Backtest already in progress."})
        params = {**cfg, **(request.json or {})}
        import uuid
        run_id = str(uuid.uuid4())[:8]
        _bt_state["run_id"]  = run_id
        _bt_state["running"] = True
        _bt_state["done"]    = False
        _bt_state["error"]   = None
        _bt_state["pct"]     = 0
        _bt_state["msg"]     = "Starting..."
        threading.Thread(target=_run_backtest, args=(params, run_id), daemon=True).start()
        return jsonify({"status":"started","run_id":run_id})

    @app.route("/api/backtest/status")
    def bt_status():
        return jsonify({
            "running": _bt_state["running"],
            "run_id":  _bt_state["run_id"],
            "pct":     _bt_state["pct"],
            "msg":     _bt_state["msg"],
            "error":   _bt_state["error"],
            "done":    _bt_state["done"],
        })

    @app.route("/api/backtest/results")
    def bt_results():
        f = EXPORT_DIR / "backtest_results.json"
        if not f.exists():
            return jsonify({"available":False})
        try:
            with open(f) as fp:
                return jsonify(json.load(fp))
        except Exception as e:
            return jsonify({"available":False,"error":str(e)})

    def _set_progress(pct, msg):
        _bt_state["pct"] = pct
        _bt_state["msg"] = msg
        print(f"  [Backtest {pct}%] {msg}")

    def _run_backtest(params, run_id):
        try:
            _set_progress(5, "Loading market data from " + params.get("data_provider","yfinance") + "...")

            panels = _fetch_panels(params)

            if panels is None:
                provider  = params.get("data_provider","yfinance")
                data_path = params.get("data_path","")
                if provider == "local":
                    if not data_path:
                        msg = "Local data path is empty. Enter the folder path in the backtest parameters."
                    else:
                        path = Path(data_path)
                        if not path.exists():
                            msg = f"Folder not found: '{data_path}'. Check the path is correct."
                        else:
                            files = list(path.glob("*_5min.parquet"))
                            if not files:
                                msg = f"No *_5min.parquet files found in '{data_path}'."
                            else:
                                msg = f"Found {len(files)} parquet files but failed to load. Check columns: symbol, datetime, open, high, low, close, volume."
                else:
                    msg = "Could not fetch data from yfinance. Check your internet connection."
                _bt_state["error"]   = msg
                _bt_state["running"] = False
                _bt_state["done"]    = False
                print(f"  [Backtest] FAILED: {msg}")
                return

            n_sym  = panels["close"].shape[1]
            n_days = panels["close"].shape[0]
            _set_progress(22, f"Loaded {n_sym} symbols x {n_days} days. Computing momentum scores...")

            weights, avg_elig, min_adv, stop_events = _compute_weights(panels, params)
            _set_progress(50, f"Weights computed. Simulating {params.get('backtest_start','2023-01-01')} to today...")

            ledger = _simulate(panels, weights, params)
            if ledger.empty:
                _bt_state["error"]   = f"No trading days found after {params.get('backtest_start')}. Try an earlier start date."
                _bt_state["running"] = False
                return

            _set_progress(68, f"Simulated {len(ledger)} trading days. Computing metrics...")

            m      = _metrics(ledger, params)
            _set_progress(80, "Computing cost stress scenarios...")

            stress = _cost_stress(panels, weights, params)
            _set_progress(90, "Generating latest signals...")

            sig_date, targets = _latest_targets(weights)

            bt_start = pd.Timestamp(params.get("backtest_start", "2023-01-01"))
            stop_events = [e for e in stop_events if pd.Timestamp(e["exit_date"]) >= bt_start]
            if stop_events:
                pnls = [e["pnl_pct"] for e in stop_events]
                stop_summary = {
                    "count":        len(pnls),
                    "avg_pnl_pct":  round(sum(pnls) / len(pnls), 2),
                    "win_rate_pct": round(100 * sum(1 for x in pnls if x > 0) / len(pnls), 2),
                    "worst_pnl_pct": round(min(pnls), 2),
                    "best_pnl_pct":  round(max(pnls), 2),
                }
            else:
                stop_summary = {"count": 0, "avg_pnl_pct": 0, "win_rate_pct": 0, "worst_pnl_pct": 0, "best_pnl_pct": 0}

            dynamic_stop_block = {
                "enabled": bool(params.get("use_dynamic_stop", True)),
                "summary": stop_summary,
                "events": stop_events[-200:],  # most recent 200, keep the JSON light
                "params": {
                    k: params.get(k) for k in [
                        "atr_window", "stop_atr_mult_base", "stop_atr_mult_mid",
                        "stop_mid_gain_pct", "stop_atr_mult_high", "stop_high_gain_pct",
                        "stop_max_loss_pct",
                    ]
                },
            }

            warmup      = int(params["lookback"]) + int(params["vol_window"])
            post_warmup = avg_elig.iloc[warmup:]
            coverage    = {
                "total_symbols":   n_sym,
                "avg_eligible":    round(float(post_warmup.mean()),1)   if len(post_warmup)>0 else 0,
                "median_eligible": round(float(post_warmup.median()),1) if len(post_warmup)>0 else 0,
                "min_eligible":    int(post_warmup.min())               if len(post_warmup)>0 else 0,
                "max_eligible":    int(post_warmup.max())               if len(post_warmup)>0 else 0,
                "min_adv_lakhs":   round(min_adv/1e5, 1),
            }

            ledger.to_csv(EXPORT_DIR / "equity_ledger.csv")
            pd.DataFrame(targets).to_csv(EXPORT_DIR / "latest_target_weights.csv", index=False)

            step   = max(1, len(ledger)//500)
            eq_cur = [{"date":str(d.date()),"equity":float(v)}
                      for d,v in zip(ledger.index[::step], ledger["equity"].iloc[::step])]
            dd_arr = ledger["equity"] / ledger["equity"].cummax() - 1
            dd_ser = [{"date":str(d.date()),"drawdown":round(float(v)*100,3)}
                      for d,v in zip(dd_arr.index[::step], dd_arr.iloc[::step])]

            results = {
                "available":       True,
                "run_id":          run_id,
                "run_at":          datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                "run_time_sec":    0,
                "metrics":         m,
                "cost_stress":     stress,
                "coverage":        coverage,
                "targets":         targets,
                "signal_date":     sig_date,
                "equity_curve":    eq_cur,
                "drawdown_series": dd_ser,
                "dynamic_stop":    dynamic_stop_block,
                "config": {
                    k: params[k] for k in [
                        "start_capital","lookback","holdings","rebalance_days",
                        "vol_window","fee_bps","slippage_bps","backtest_start","data_provider"
                    ]
                },
            }

            with open(EXPORT_DIR / "backtest_results.json","w") as f:
                json.dump(results, f, indent=2, default=str)

            _set_progress(100, "Backtest complete!")
            _bt_state["done"]    = True
            _bt_state["running"] = False
            print(f"  [Backtest] SUCCESS — Sharpe:{m.get('sharpe')}  CAGR:{m.get('cagr_pct')}%  Symbols:{n_sym}  Days:{len(ledger)}")

        except Exception as e:
            import traceback
            tb = traceback.format_exc()
            print(f"  [Backtest] EXCEPTION:\n{tb}")
            _bt_state["error"]   = f"{type(e).__name__}: {e}"
            _bt_state["running"] = False
            _bt_state["done"]    = False

    # ── Strategy engine ───────────────────────────────────────────

    def _normalize_panel_index(panel):
        """Normalize yfinance/local daily indexes so all comparisons are timezone-safe."""
        panel = panel.copy()
        panel.index = pd.to_datetime(panel.index)
        if hasattr(panel.index, "tz") and panel.index.tz is not None:
            panel.index = panel.index.tz_localize(None)
        panel.index = panel.index.normalize()
        panel = panel.loc[~panel.index.duplicated()].sort_index()
        panel.columns = [str(c).replace(".NS", "").upper() for c in panel.columns]
        return panel

    def _finalize_panels(panels):
        clean = {}
        for field in ["open", "high", "low", "close", "volume"]:
            if field in panels and panels[field] is not None and not panels[field].empty:
                clean[field] = _normalize_panel_index(panels[field])
        if "close" not in clean or clean["close"].empty:
            return None
        return clean

    def _save_yfinance_cache(panels, cache_file):
        """Save open/high/low/close/volume panels as one long parquet file."""
        try:
            frames = []
            for field in ["open", "high", "low", "close", "volume"]:
                if field not in panels:
                    continue
                temp = panels[field].copy()
                temp.index.name = "date"
                temp = temp.reset_index().melt(id_vars="date", var_name="symbol", value_name=field)
                frames.append(temp)

            if not frames:
                return

            merged = frames[0]
            for temp in frames[1:]:
                merged = merged.merge(temp, on=["date", "symbol"], how="outer")

            merged = merged.sort_values(["symbol", "date"])
            merged.to_parquet(cache_file, index=False)
            print(f"  [yfinance] Cached daily data to {cache_file}")
        except Exception as e:
            print(f"  [yfinance] Cache save skipped: {e}")

    def _load_yfinance_cache(cache_file, fetch_start, p):
        """Load cache when it covers the needed start date and is not too stale."""
        try:
            age_hours = (time.time() - cache_file.stat().st_mtime) / 3600
            max_age = float(p.get("yf_cache_max_age_hours", 18))
            if age_hours > max_age:
                print(f"  [yfinance] Cache is {age_hours:.1f}h old; refreshing from Yahoo...")
                return None

            df = pd.read_parquet(cache_file)
            if df.empty or "date" not in df.columns or "symbol" not in df.columns:
                print("  [yfinance] Cache file is empty/invalid; refreshing...")
                return None

            df["date"] = pd.to_datetime(df["date"])
            min_date = df["date"].min().normalize()
            max_date = df["date"].max().normalize()
            needed_start = pd.Timestamp(fetch_start)

            if min_date > needed_start:
                print(f"  [yfinance] Cache starts at {min_date.date()}, but need {needed_start.date()}; refreshing...")
                return None

            panels = {}
            for field in ["open", "high", "low", "close", "volume"]:
                if field in df.columns:
                    panels[field] = df.pivot(index="date", columns="symbol", values=field).sort_index()

            panels = _finalize_panels(panels)
            if panels is None:
                print("  [yfinance] Cache did not contain usable panels; refreshing...")
                return None

            print(f"  [yfinance] Loaded cached data: {panels['close'].shape[1]} symbols x {panels['close'].shape[0]} days "
                  f"({min_date.date()} to {max_date.date()})")
            return panels
        except Exception as e:
            print(f"  [yfinance] Cache load failed; refreshing. Reason: {e}")
            return None

    def _download_yfinance_panels(symbols, fetch_start, p, period=None):
        """Download Yahoo data in batches instead of one ticker at a time."""
        try:
            import yfinance as yf

            def chunks(seq, n):
                for i in range(0, len(seq), n):
                    yield seq[i:i+n]

            chunk_size = int(p.get("yf_chunk_size", 75))
            threads = int(p.get("yf_threads", 8))
            timeout = int(p.get("yf_timeout", 20))
            chunk_size = max(1, min(chunk_size, len(symbols)))
            fields = ["Open", "High", "Low", "Close", "Volume"]
            buckets = {k.lower(): {} for k in fields}
            failed = []
            loaded = 0

            date_msg = f"period={period}" if period else f"start={fetch_start}"
            print(f"  [yfinance] Batch fetching {len(symbols)} symbols with chunk_size={chunk_size}, threads={threads}, {date_msg}")

            for batch_no, batch in enumerate(chunks(symbols, chunk_size), start=1):
                print(f"  [yfinance] Batch {batch_no}: {len(batch)} symbols")
                try:
                    kwargs = dict(
                        tickers=batch,
                        interval="1d",
                        group_by="ticker",
                        auto_adjust=True,
                        actions=False,
                        progress=False,
                        threads=threads,
                        timeout=timeout,
                    )
                    if period:
                        kwargs["period"] = period
                    else:
                        kwargs["start"] = fetch_start

                    data = yf.download(**kwargs)
                    if data is None or data.empty:
                        failed.extend(batch)
                        continue

                    for sym in batch:
                        try:
                            clean_sym = sym.replace(".NS", "").upper()

                            if isinstance(data.columns, pd.MultiIndex):
                                level0 = data.columns.get_level_values(0)
                                level1 = data.columns.get_level_values(1)
                                if sym in level0:
                                    h = data[sym].copy()
                                elif sym in level1:
                                    h = data.xs(sym, axis=1, level=1).copy()
                                else:
                                    failed.append(sym)
                                    continue
                            else:
                                # Happens when a batch has only one ticker.
                                h = data.copy()

                            h = h.dropna(how="all")
                            if h.empty:
                                failed.append(sym)
                                continue

                            # Normalize column names returned by yfinance.
                            h.columns = [str(c).strip().title() for c in h.columns]
                            if not all(c in h.columns for c in fields):
                                failed.append(sym)
                                continue

                            if len(h) < 20:
                                failed.append(sym)
                                continue

                            buckets["open"][clean_sym] = h["Open"].rename(clean_sym)
                            buckets["high"][clean_sym] = h["High"].rename(clean_sym)
                            buckets["low"][clean_sym] = h["Low"].rename(clean_sym)
                            buckets["close"][clean_sym] = h["Close"].rename(clean_sym)
                            buckets["volume"][clean_sym] = h["Volume"].rename(clean_sym)
                            loaded += 1

                        except Exception as e:
                            failed.append(sym)
                            print(f"  [yfinance] Parse failed {sym}: {e}")

                except Exception as e:
                    failed.extend(batch)
                    print(f"  [yfinance] Batch failed: {e}")

            if not buckets["close"]:
                print("  [yfinance] No data loaded at all")
                print("  [yfinance] Failed sample:", list(dict.fromkeys(failed))[:30])
                return None

            panels = {k: pd.concat(list(v.values()), axis=1).sort_index() for k, v in buckets.items() if v}
            panels = _finalize_panels(panels)
            unique_failed = list(dict.fromkeys(failed))
            print(f"  [yfinance] Loaded {loaded}/{len(symbols)} symbols")
            print(f"  [yfinance] Failed {len(unique_failed)} symbols")
            if unique_failed:
                print("  [yfinance] Failed sample:", unique_failed[:30])
            return panels

        except Exception as e:
            import traceback; traceback.print_exc()
            print(f"  [yfinance] Fatal download error: {e}")
            return None

    def _fetch_panels(p):
        provider = p.get("data_provider","yfinance")

        if provider == "local":
            path = Path(p.get("data_path","") or "")
            if not path or not path.exists():
                print(f"  [Local] Path does not exist: {path}")
                return None
            files = sorted(path.glob("*_5min.parquet"))
            if not files:
                print(f"  [Local] No parquet files in {path}")
                return None
            buckets = {k:[] for k in ["open","high","low","close","volume"]}
            loaded = 0
            for fp in files:
                try:
                    df  = pd.read_parquet(fp, columns=["symbol","datetime","open","high","low","close","volume"])
                    sym = str(df["symbol"].iloc[0]).upper()
                    df["date"] = pd.to_datetime(df["datetime"]).dt.normalize()
                    g = df.groupby("date", sort=True)
                    buckets["open"].append(g["open"].first().rename(sym))
                    buckets["high"].append(g["high"].max().rename(sym))
                    buckets["low"].append(g["low"].min().rename(sym))
                    buckets["close"].append(g["close"].last().rename(sym))
                    buckets["volume"].append(g["volume"].sum().rename(sym))
                    loaded += 1
                except Exception as e:
                    print(f"  [Local] Skip {fp.name}: {e}")
            if not buckets["close"]:
                return None
            print(f"  [Local] Loaded {loaded}/{len(files)} files")
            panels = {k: pd.concat(v,axis=1).sort_index() for k,v in buckets.items() if v}
            for k in panels:
                panels[k] = panels[k].loc[~panels[k].index.duplicated()].sort_index()
                panels[k].columns = [str(c).upper() for c in panels[k].columns]
                if hasattr(panels[k].index, 'tz') and panels[k].index.tz is not None:
                    panels[k].index = panels[k].index.tz_localize(None)
            return panels

        # yfinance default — fast batch download with local parquet cache
        try:
            backtest_start = p.get("backtest_start", "2023-01-01")
            fetch_start = str((datetime.strptime(backtest_start, "%Y-%m-%d") - timedelta(days=400)).date())
            cache_file = DATA_DIR / "yfinance_nifty500_daily.parquet"

            if bool(p.get("yf_use_cache", True)) and cache_file.exists():
                cached = _load_yfinance_cache(cache_file, fetch_start, p)
                if cached is not None:
                    return cached

            result = _download_yfinance_panels(NIFTY_SAMPLE, fetch_start, p)
            if result is None:
                return None

            if bool(p.get("yf_use_cache", True)):
                _save_yfinance_cache(result, cache_file)

            return result

        except Exception as e:
            import traceback; traceback.print_exc()
            print(f"  [yfinance] Fatal: {e}")
            return None

    def _compute_atr(panels, window=14):
        """Average True Range per symbol — the standard volatility-of-the-day
        gauge. Wider ATR ⇒ this stock naturally swings more ⇒ its stop needs
        more room; narrower ATR ⇒ tighter stop. This is what makes the stop
        'dynamic' per-symbol instead of one flat % for every name."""
        high, low, close = panels.get("high"), panels.get("low"), panels.get("close")
        if high is None or low is None or close is None or high.empty:
            return None
        prev_close = close.shift(1)
        tr = np.maximum(high - low, np.maximum((high - prev_close).abs(), (low - prev_close).abs()))
        return tr.rolling(window, min_periods=max(1, window // 2)).mean()

    def _dynamic_stop_level(entry_price, high_water, atr_val, p):
        """Core formula, shared by backtest + live: max(hard %-floor, ATR trail)
        with the ATR multiple ratcheting tighter as profit grows."""
        max_loss  = float(p.get("stop_max_loss_pct", 0.08))
        floor_stop = entry_price * (1 - max_loss)
        if atr_val is None or pd.isna(atr_val) or atr_val <= 0:
            return floor_stop
        mid_gain  = float(p.get("stop_mid_gain_pct", 0.10))
        high_gain = float(p.get("stop_high_gain_pct", 0.20))
        mult_base = float(p.get("stop_atr_mult_base", 3.0))
        mult_mid  = float(p.get("stop_atr_mult_mid", 2.0))
        mult_high = float(p.get("stop_atr_mult_high", 1.5))
        gain = (high_water / entry_price - 1) if entry_price > 0 else 0
        mult = mult_high if gain >= high_gain else (mult_mid if gain >= mid_gain else mult_base)
        return max(floor_stop, high_water - mult * atr_val)

    def _compute_weights(panels, p):
        close   = panels["close"]
        volume  = panels["volume"]
        returns = close.pct_change(fill_method=None)
        lk   = int(p["lookback"]);        sk   = int(p.get("skip",0))
        vw   = int(p["vol_window"]);      hold = int(p["holdings"])
        rb   = int(p["rebalance_days"]);  mw   = float(p["max_weight"])
        adv_w     = int(p["adv_window"])
        start_cap = float(p["start_capital"])
        part      = float(p["participation_rate"])
        min_abs   = float(p["min_adv_abs_inr"])

        tv      = close * volume
        adv     = tv.rolling(adv_w, min_periods=max(1,adv_w//2)).median()
        pos_inr = start_cap / hold
        req_adv = pos_inr / part
        min_adv = max(min_abs, req_adv)
        liquid  = adv >= min_adv
        listed  = close.notna()

        sc    = close.shift(sk) if sk else close
        slope = np.log(sc / close.shift(lk+sk)) / lk
        vol_s = returns.rolling(vw, min_periods=21).std()
        score = slope / vol_s.replace(0, np.nan)
        score = score.replace([np.inf,-np.inf], np.nan)

        eligible = listed & liquid & score.notna()
        avg_elig = eligible.sum(axis=1)
        weights  = pd.DataFrame(0.0, index=close.index, columns=close.columns)
        held     = []

        use_stop = bool(p.get("use_dynamic_stop", True))
        atr      = _compute_atr(panels, int(p.get("atr_window", 14))) if use_stop else None

        entry_px    = {}   # symbol -> entry close price (set on selection)
        high_wm     = {}   # symbol -> high-water-mark close since entry
        stop_events = []   # log of every dynamic-stop exit, for reporting

        for i, date in enumerate(close.index):
            vt       = eligible.iloc[i]
            px_today = close.iloc[i]
            atr_today = atr.iloc[i] if atr is not None else None

            survivors = []
            for s in held:
                if not bool(vt.get(s, False)):
                    continue  # dropped on listing/liquidity grounds, as before
                p_now = px_today.get(s)
                if p_now is None or pd.isna(p_now):
                    survivors.append(s); continue
                high_wm[s] = max(high_wm.get(s, p_now), p_now)
                if use_stop and s in entry_px:
                    a = atr_today.get(s) if atr_today is not None else None
                    stop_level = _dynamic_stop_level(entry_px[s], high_wm[s], a, p)
                    if p_now <= stop_level:
                        stop_events.append({
                            "symbol": s, "exit_date": str(date.date()),
                            "entry_price": round(float(entry_px[s]), 2),
                            "exit_price": round(float(p_now), 2),
                            "pnl_pct": round(float(p_now / entry_px[s] - 1) * 100, 2),
                            "reason": "dynamic_stop",
                        })
                        entry_px.pop(s, None); high_wm.pop(s, None)
                        continue  # stopped out — does not survive into `held`
                survivors.append(s)
            held = survivors

            if i % rb == 0:
                ranks = score.iloc[i].where(vt).dropna().sort_values(ascending=False)
                new_held = ranks.head(hold).index.tolist()
                for s in new_held:
                    if s not in held:  # freshly added — start a new entry/high-water mark
                        entry_px[s] = px_today.get(s)
                        high_wm[s]  = px_today.get(s)
                held = new_held
                for s in list(entry_px.keys()):
                    if s not in held:
                        entry_px.pop(s, None); high_wm.pop(s, None)

            if held:
                raw = pd.Series(1.0, index=held)
                rw  = raw / raw.sum()
                rw  = rw.clip(upper=mw)
                if rw.sum() > 1: rw /= rw.sum()
                weights.loc[date, rw.index] = rw.values

        return weights, avg_elig, min_adv, stop_events

    def _simulate(panels, weights, p):
        open_px  = panels["open"].reindex_like(weights)
        open_ret = open_px.shift(-1) / open_px - 1
        ew       = weights.shift(1).fillna(0)
        turn     = ew.sub(ew.shift(1).fillna(0)).abs().sum(axis=1)
        gross    = ew.abs().sum(axis=1).clip(upper=1)
        gr       = (ew * open_ret.replace([np.inf,-np.inf],np.nan)).sum(axis=1)
        cost     = turn * ((float(p["fee_bps"]) + float(p["slippage_bps"])) / 10000)
        daily    = (gr - cost).fillna(0)
        start    = pd.Timestamp(p.get("backtest_start","2023-01-01"))
        end      = daily.index.max()
        mask     = (daily.index >= start) & (daily.index <= end)
        led      = pd.DataFrame({
            "daily_return": daily.loc[mask], "turnover": turn.loc[mask],
            "gross": gross.loc[mask],        "cost_return": cost.loc[mask],
        })
        led["equity"] = float(p["start_capital"]) * (1 + led["daily_return"]).cumprod()
        return led

    def _metrics(led, p):
        r = led["daily_return"].dropna()
        if r.empty: return {}
        eq    = (1+r).cumprod()
        years = max(len(r)/252, 1/252)
        vol   = r.std(ddof=0)
        gains  = r[r>0].sum()
        losses = -r[r<0].sum()
        return {
            "total_return_pct": round((eq.iloc[-1]-1)*100, 4),
            "cagr_pct":         round((eq.iloc[-1]**(1/years)-1)*100, 4),
            "sharpe":           round(r.mean()/vol*math.sqrt(252), 4) if vol>0 else 0,
            "max_drawdown_pct": round(float((eq/eq.cummax()-1).min()*100), 4),
            "profit_factor":    round(gains/losses, 4) if losses>0 else 999,
            "win_rate_pct":     round(float((r>0).mean()*100), 4),
            "final_equity":     round(float(led["equity"].iloc[-1]), 2),
            "start_capital":    float(p["start_capital"]),
            "num_trading_days": len(r),
        }

    def _cost_stress(panels, weights, p):
        cases = {
            "base_case":       (float(p["fee_bps"]),     float(p["slippage_bps"])),
            "fees_2x_slip_3x": (float(p["fee_bps"])*2,  float(p["slippage_bps"])*3),
            "fees_3x_slip_5x": (float(p["fee_bps"])*3,  float(p["slippage_bps"])*5),
        }
        return {k: _metrics(_simulate(panels,weights,{**p,"fee_bps":f,"slippage_bps":s}),p) for k,(f,s) in cases.items()}

    def _latest_targets(weights):
        ld  = weights.index.max()
        lat = weights.loc[ld]
        lat = lat[lat>0].sort_values(ascending=False)
        return str(ld.date()), [
            {"symbol":sym,"target_weight":round(float(w),6),"target_pct":round(float(w)*100,2)}
            for sym,w in lat.items()
        ]

    def _get_signals(panels, p):
        close   = panels["close"]
        volume  = panels["volume"]
        returns = close.pct_change(fill_method=None)
        lk   = int(p["lookback"]);   sk   = int(p.get("skip",0))
        vw   = int(p["vol_window"]); hold = int(p["holdings"]); mw = float(p["max_weight"])
        tv      = close * volume
        adv     = tv.rolling(int(p["adv_window"]), min_periods=5).median()
        pos_inr = float(p["start_capital"]) / hold
        req_adv = pos_inr / float(p["participation_rate"])
        min_adv = max(float(p["min_adv_abs_inr"]), req_adv)
        liquid  = adv >= min_adv
        listed  = close.notna()
        sc      = close.shift(sk) if sk else close
        slope   = np.log(sc / close.shift(lk+sk)) / lk
        vol_s   = returns.rolling(vw, min_periods=21).std()
        score   = slope / vol_s.replace(0, np.nan)
        score   = score.replace([np.inf,-np.inf], np.nan)
        eligible = listed & liquid & score.notna()
        if close.empty: return {"signals":[],"signal_date":None}
        ld  = close.index[-1]
        vt  = eligible.iloc[-1]
        top = score.iloc[-1].where(vt).dropna().sort_values(ascending=False).head(hold)
        if top.empty: return {"signals":[],"signal_date":str(ld.date())}
        raw = pd.Series(1.0, index=top.index)
        rw  = raw / raw.sum()
        rw  = rw.clip(upper=mw)
        if rw.sum() > 1: rw /= rw.sum()
        signals = [
            {"symbol":sym,"score":round(float(top[sym]),6),
             "target_weight":round(float(rw[sym]),6),
             "target_pct":round(float(rw[sym])*100,2),
             "signal_date":str(ld.date())}
            for sym in top.index
        ]
        return {"signals":signals,"signal_date":str(ld.date())}

    # ── Paper trading ─────────────────────────────────────────────

    @app.route("/api/paper/start", methods=["POST"])
    def paper_start():
        with paper_lock:
            paper_state["running"] = True
            paper_state["error"] = None
            return jsonify(_paper_snapshot({"status":"started","message":"Paper trader ready."}))

    @app.route("/api/paper/stop", methods=["POST"])
    def paper_stop():
        with paper_lock:
            paper_state["running"] = False
            return jsonify(_paper_snapshot({"status":"stopped"}))

    @app.route("/api/paper/reset", methods=["POST"])
    def paper_reset():
        with paper_lock:
            paper_state.clear()
            paper_state.update(_fresh_paper_state())
            return jsonify(_paper_snapshot({"status":"reset"}))

    @app.route("/api/paper/state")
    def paper_state_route():
        with paper_lock:
            return jsonify(_paper_snapshot({"status":"ok"}))

    @app.route("/api/paper/signals")
    def paper_signals():
        try:
            print("  [Paper] Fetching live signals from yfinance in batches...")
            panels = _download_yfinance_panels(NIFTY_SAMPLE, fetch_start=None, p=cfg, period="2y")
            if panels is None or "close" not in panels or panels["close"].empty:
                return jsonify({"error":"Could not fetch any data from yfinance. Check internet connection or reduce yf_chunk_size/yf_threads."})

            close  = panels["close"]
            latest_prices = {
                sym: float(close[sym].dropna().iloc[-1])
                for sym in close.columns if not close[sym].dropna().empty
            }
            atr_panel = _compute_atr(panels, int(cfg.get("atr_window", 14)))
            atr_latest = {}
            if atr_panel is not None and not atr_panel.empty:
                last_atr = atr_panel.iloc[-1]
                atr_latest = {sym: float(v) for sym, v in last_atr.items() if pd.notna(v) and v > 0}
            result = _get_signals(panels, cfg)
            result["prices"] = latest_prices
            result["atr"] = atr_latest
            result["loaded_symbols"] = int(close.shape[1])
            with paper_lock:
                paper_state["signals"] = result.get("signals", [])
                paper_state["signal_date"] = result.get("signal_date")
                paper_state["session_count"] += 1
                paper_state["last_refresh"] = datetime.now().strftime("%H:%M:%S")
                paper_state["error"] = None
                stopped = _paper_execute_signals(paper_state["signals"], latest_prices, atr_latest) if paper_state["running"] else []
                result.update(_paper_snapshot({
                    "status": "ok",
                    "stopped": stopped,
                }))
            print(f"  [Paper] {len(result.get('signals',[]))} signals, {close.shape[1]} loaded symbols")
            return jsonify(result)
        except Exception as e:
            import traceback; traceback.print_exc()
            with paper_lock:
                paper_state["error"] = str(e)
                return jsonify(_paper_snapshot({"status":"error","error": str(e)}))

    @app.route("/api/paper/prices", methods=["POST"])
    def paper_prices():
        try:
            data = request.json or {}
            symbols = data.get("symbols") or list(paper_state["positions"].keys())
            if not symbols:
                with paper_lock:
                    return jsonify(_paper_snapshot({"status":"ok","prices":{}}))
            prices = _paper_price_fetch(symbols)
            with paper_lock:
                for sym, price in prices.items():
                    if sym in paper_state["positions"] and price > 0:
                        _paper_refresh_stop(paper_state["positions"][sym], price)
                stopped = _paper_apply_stops() if paper_state["running"] else []
                return jsonify(_paper_snapshot({"status":"ok","prices":prices,"stopped":stopped}))
        except Exception as e:
            with paper_lock:
                paper_state["error"] = str(e)
                return jsonify(_paper_snapshot({"status":"error","error":str(e),"prices":{}}))

    # ── Provider test ─────────────────────────────────────────────

    @app.route("/api/provider/test", methods=["POST"])
    def test_provider():
        data     = request.json or {}
        provider = data.get("provider","yfinance")
        if provider == "yfinance":
            try:
                import yfinance as yf
                h = yf.Ticker("RELIANCE.NS").history(period="3d")
                if h.empty:
                    return jsonify({"success":False,"message":"yfinance returned no data. Check internet."})
                return jsonify({"success":True,"message":f"yfinance connected. RELIANCE close: Rs.{h['Close'].iloc[-1]:.2f}"})
            except Exception as e:
                return jsonify({"success":False,"message":str(e)})
        elif provider == "local":
            path = Path(data.get("data_path","") or "")
            if not path or not path.exists():
                return jsonify({"success":False,"message":f"Path not found: '{path}'."})
            files = list(path.glob("*_5min.parquet"))
            if not files:
                return jsonify({"success":False,"message":f"No *_5min.parquet files found in '{path}'."})
            return jsonify({"success":True,"message":f"Found {len(files)} parquet files."})
        elif provider in ("zerodha","vantage"):
            return jsonify({"success":False,"message":f"{provider.title()} integration pending."})
        return jsonify({"success":False,"message":f"Unknown provider: {provider}"})

    @app.route("/api/live/status")
    def live_status():
        return jsonify({"maintenance":True,"message":"Live trading is under maintenance."})

    @socketio.on("connect")
    def on_connect():
        emit("server_status", {"connected":True,"version":"2.1.0"})

    return app, socketio


if __name__ == "__main__":
    print("=" * 55)
    print("  Quinforce v2  |  Quinfosys")
    print("  Nifty 500 Cross-Sectional Momentum Platform")
    print("=" * 55)
    print(f"\n  Checking packages...")
    ensure_packages()
    print(f"  Starting on http://localhost:{PORT} ...")
    print(f"  Press Ctrl+C to stop.")
    print(f"  TIP: Watch this terminal for backtest progress and errors.\n")

    if not (HERE / "Quinforce_v2.html").exists():
        print(f"  WARNING: Quinforce_v2.html not found in {HERE}")
        print(f"  Place the HTML file next to this script.\n")

    app, socketio = create_backend()
    threading.Timer(2.0, lambda: webbrowser.open(f"http://localhost:{PORT}")).start()
    socketio.run(app, host="0.0.0.0", port=PORT, debug=False, allow_unsafe_werkzeug=True)