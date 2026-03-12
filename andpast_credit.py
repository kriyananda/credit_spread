import streamlit as st
import yfinance as yf
import pandas as pd
import numpy as np
from scipy.stats import norm
from datetime import datetime
import plotly.graph_objects as go
import json, os, time

# ── CONFIG ───────────────────────────────────────────────────────
st.set_page_config(
    page_title="andpast · Credit",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# ── CSS ──────────────────────────────────────────────────────────
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap');
    html, body, [class*="css"] { font-family: 'Inter', sans-serif; }

    :root {
        --bg:      #111214;
        --card:    #1c1e21;
        --hover:   #26282c;
        --bdr:     #2e3035;
        --txt:     #e0e2e5;
        --muted:   #7a7e87;
        --pos:     #4caf82;
        --neg:     #c05f5f;
        --hi:      #9aa3b0;
        --gold:    #d4a843;
    }

    .main { background: var(--bg); }

    .app-header {
        background: var(--card);
        border-bottom: 1px solid var(--bdr);
        padding: 1rem 1.5rem;
        margin: -1rem -1rem 1.5rem -1rem;
    }
    .app-title   { font-size:1.8rem; font-weight:700; color:var(--txt); }
    .app-sub     { color:var(--muted); font-size:0.85rem; margin-top:0.2rem; }
    .app-badge   { display:inline-block; background:rgba(212,168,67,.15); border:1px solid var(--gold);
                   border-radius:6px; padding:.15rem .6rem; font-size:.75rem; color:var(--gold);
                   margin-left:.7rem; vertical-align:middle; font-weight:600; }

    .kv-box {
        background: var(--card);
        border: 1px solid var(--bdr);
        border-radius: 10px;
        padding: 1rem 1.2rem;
        margin-bottom: 0.7rem;
    }
    .kv-box table { width:100%; border-collapse:collapse; font-size:0.88rem; }
    .kv-box td    { padding:0.28rem 0; }
    .kv-box tr    { border-top: 1px solid var(--bdr); }
    .kv-box tr:first-child { border-top: none; }
    .kv-label { color:var(--muted); }
    .kv-val   { color:var(--txt); font-weight:600; text-align:right; }
    .kv-pos   { color:var(--pos); font-weight:700; text-align:right; }
    .kv-neg   { color:var(--neg); font-weight:700; text-align:right; }
    .kv-gold  { color:var(--gold); font-weight:700; text-align:right; }

    .order-sell-open { background:rgba(212,168,67,.08); border-left:3px solid var(--gold);
                  border-radius:0 8px 8px 0; padding:.55rem 1rem; margin:.35rem 0;
                  color:var(--gold); font-weight:600; font-size:.9rem; }
    .order-buy-prot  { background:rgba(192,95,95,.08); border-left:3px solid var(--neg);
                  border-radius:0 8px 8px 0; padding:.55rem 1rem; margin:.35rem 0;
                  color:var(--neg); font-weight:600; font-size:.9rem; }

    .tp-box {
        background: rgba(212,168,67,.06);
        border: 1px solid var(--gold);
        border-radius:10px; padding:.8rem 1.2rem; margin:.7rem 0;
    }
    .tp-label { color:var(--muted); font-size:.72rem; text-transform:uppercase; letter-spacing:1px; }
    .tp-val   { color:var(--gold); font-size:1.3rem; font-weight:700; margin-top:.15rem; }
    .tp-sub   { color:var(--muted); font-size:.78rem; margin-top:.1rem; }

    .r-badge {
        display:inline-block; background:var(--hover);
        border:1px solid var(--bdr); border-radius:6px;
        padding:.2rem .6rem; font-size:.78rem; color:var(--hi);
        margin-left:.4rem; vertical-align:middle;
    }

    .greek-box {
        background: var(--card); border:1px solid var(--bdr);
        border-radius:10px; padding:.8rem 1rem; margin:.7rem 0;
    }
    .greek-title { color:var(--muted); font-size:.72rem; text-transform:uppercase; letter-spacing:1px; margin-bottom:.5rem; }
    .greek-grid  { display:flex; gap:0; }
    .greek-item  { flex:1; text-align:center; }
    .greek-item + .greek-item { border-left:1px solid var(--bdr); }
    .greek-lbl   { color:var(--muted); font-size:.72rem; }
    .greek-num   { color:var(--txt); font-size:1rem; font-weight:700; }
    .greek-pos   { color:var(--pos); font-size:1rem; font-weight:700; }

    .iv-badge {
        display:inline-block; padding:.15rem .55rem; border-radius:5px;
        font-size:.78rem; font-weight:700; margin-left:.4rem;
    }
    .iv-high { background:rgba(212,168,67,.15); color:var(--gold); border:1px solid var(--gold); }
    .iv-low  { background:rgba(192,95,95,.10); color:var(--neg);  border:1px solid var(--neg); }
    .iv-norm { background:var(--hover); color:var(--hi); border:1px solid var(--bdr); }

    .metric-card {
        background:var(--card); border:1px solid var(--bdr);
        border-radius:10px; padding:.7rem 1rem; margin:.3rem 0;
    }
    .metric-label { color:var(--muted); font-size:.75rem; text-transform:uppercase; letter-spacing:.8px; }
    .metric-value { color:var(--txt); font-size:1.3rem; font-weight:700; margin-top:.2rem; }
    .metric-value.green { color:var(--pos); }
    .metric-value.red   { color:var(--neg); }
    .metric-value.yellow{ color:var(--gold);}

    /* Sidebar */
    [data-testid="stSidebar"] { background:#18191c; border-right:1px solid #3a3d44; }
    [data-testid="stSidebar"] label,
    [data-testid="stSidebar"] p,
    [data-testid="stSidebar"] .stRadio label { color:#d0d3d8 !important; font-size:.88rem !important; font-weight:500 !important; }
    [data-testid="stSidebar"] h3 { color:#fff !important; font-size:.95rem !important; font-weight:700 !important; }
    [data-testid="stSidebar"] input, [data-testid="stSidebar"] textarea {
        background:#26282c !important; color:#e8eaed !important;
        border:1px solid #44474e !important; border-radius:6px !important; }
    [data-testid="stSidebar"] hr { border-color:#3a3d44 !important; }
    [data-testid="stSidebar"] small { color:#7a7e87 !important; }

    /* Tabs */
    .stTabs [data-baseweb="tab-list"]  { background:var(--card); border-radius:10px; padding:4px; }
    .stTabs [data-baseweb="tab"]       { color:var(--muted); border-radius:8px; }
    .stTabs [aria-selected="true"]     { background:var(--hover) !important; color:var(--txt) !important; }

    /* Buttons */
    .stButton > button {
        background:var(--hover); color:var(--txt);
        border:1px solid var(--bdr); border-radius:8px; font-weight:600; transition:all .2s; }
    .stButton > button:hover { border-color:var(--hi); background:#2e3035; }

    /* Expander */
    .streamlit-expanderHeader {
        background:var(--card) !important; border:1px solid var(--bdr) !important;
        border-radius:10px !important; color:var(--txt) !important; }

    /* Mobile */
    @media (max-width:768px) {
        .app-title  { font-size:1.3rem !important; }
        .kv-box table { font-size:.80rem !important; }
        .order-sell-open, .order-buy-prot { font-size:.80rem !important; }
        .tp-val     { font-size:1.1rem !important; }
    }
</style>
""", unsafe_allow_html=True)

# ── STORAGE ──────────────────────────────────────────────────────
HISTORY_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "trade_history_credit.json")

def load_history():
    if os.path.exists(HISTORY_FILE):
        with open(HISTORY_FILE, 'r') as f:
            return json.load(f)
    return []

def save_history(h):
    with open(HISTORY_FILE, 'w') as f:
        json.dump(h, f, indent=2)

def add_trade(trade):
    h = load_history()
    trade['id']            = int(time.time())
    trade['data_apertura'] = datetime.now().strftime("%d/%m/%Y %H:%M")
    trade['stato']         = 'Aperto'
    h.insert(0, trade)
    save_history(h)

# ── BLACK-SCHOLES + GREEKS ───────────────────────────────────────
def bs(S, K, T, r, σ, typ):
    if T <= 0:
        return max(S-K,0) if typ=='call' else max(K-S,0)
    d1 = (np.log(S/K) + (r + .5*σ**2)*T) / (σ*np.sqrt(T))
    d2 = d1 - σ*np.sqrt(T)
    if typ == 'call': return float(S*norm.cdf(d1)  - K*np.exp(-r*T)*norm.cdf(d2))
    else:             return float(K*np.exp(-r*T)*norm.cdf(-d2) - S*norm.cdf(-d1))

def calc_greeks(S, K, T, r, σ, typ):
    if T <= 0: return dict(delta=0, gamma=0, theta=0, vega=0)
    d1 = (np.log(S/K) + (r + .5*σ**2)*T) / (σ*np.sqrt(T))
    d2 = d1 - σ*np.sqrt(T)
    delta = norm.cdf(d1) if typ=='call' else -norm.cdf(-d1)
    gamma = norm.pdf(d1) / (S*σ*np.sqrt(T))
    theta = (-(S*norm.pdf(d1)*σ)/(2*np.sqrt(T))
             - r*K*np.exp(-r*T)*(norm.cdf(d2) if typ=='call' else norm.cdf(-d2)))/365
    vega  = S*norm.pdf(d1)*np.sqrt(T)/100
    return dict(delta=round(delta,3), gamma=round(gamma,4), theta=round(theta,4), vega=round(vega,4))

def get_hv(ticker):
    data = yf.download(ticker, period='3mo', progress=False, auto_adjust=True)
    if data.empty: return None
    ret = np.log(data['Close']/data['Close'].shift(1)).dropna()
    v   = ret.std()
    return float(v.iloc[0] if hasattr(v,'iloc') else v) * np.sqrt(252)

# ── SCAN (ottimizzato per credit spread: cerca IV alta) ───────────
@st.cache_data(ttl=300)
def scan_candidates(tickers):
    out = []
    for t in tickers:
        try:
            price = yf.Ticker(t).fast_info.last_price
            if not price or price < 5: continue
            hv = get_hv(t)
            if not hv or not (0.10 <= hv <= 0.95): continue

            hist  = yf.download(t, period='3mo', progress=False, auto_adjust=True)
            if hist.empty or len(hist) < 22: continue
            close = hist['Close'].squeeze()

            ret_1m = float((close.iloc[-1]-close.iloc[-21])/close.iloc[-21])
            ret_1w = float((close.iloc[-1]-close.iloc[-5]) /close.iloc[-5])

            # RSI
            d = close.diff()
            gain = d.where(d>0,0).rolling(14).mean()
            loss = (-d.where(d<0,0)).rolling(14).mean()
            rsi  = float(100 - 100/(1 + gain.iloc[-1]/loss.iloc[-1]))

            # MA
            ma20 = float(close.rolling(20).mean().iloc[-1])
            ma50 = float(close.rolling(50).mean().iloc[-1])
            c    = float(close.iloc[-1])

            # IV dalla catena opzioni (ATM call più vicina a DTE=30)
            iv_raw = None
            try:
                tk_obj = yf.Ticker(t)
                exps   = tk_obj.options
                if exps:
                    from datetime import date
                    today = date.today()
                    best_exp = min(exps, key=lambda e: abs((datetime.strptime(e, '%Y-%m-%d').date() - today).days - 30))
                    chain = tk_obj.option_chain(best_exp)
                    calls = chain.calls
                    atm   = calls.iloc[(calls['strike'] - float(price)).abs().argsort()[:1]]
                    iv_raw = float(atm['impliedVolatility'].values[0])
            except Exception:
                iv_raw = hv

            iv_hv = round(iv_raw / hv, 2) if (hv and hv > 0 and iv_raw) else None

            # ── Score per CREDIT SPREAD ──────────────────────────────
            # Per un credit spread vogliamo:
            # 1. IV/HV alto (volatilità implicita cara rispetto a quella storica)
            # 2. Mercato laterale o in trend chiaro (non in movimento violento)
            # 3. RSI né ipercomprato né ipervenduto (bassa direzionalità)
            # 4. Identifica direzione "sicura" = opposta al trend debole

            credit_score = 0

            # IV/HV: più alto è meglio (vendo volatilità cara)
            if iv_hv:
                if iv_hv >= 1.5:   credit_score += 3   # IV molto alta vs HV → ottimo
                elif iv_hv >= 1.2: credit_score += 2
                elif iv_hv >= 1.0: credit_score += 1
                else:              credit_score -= 1   # IV bassa → non conveniente vendere

            # Movimento recente contenuto → mercato laterale, meglio per credit
            abs_1m = abs(ret_1m)
            if abs_1m < 0.03:   credit_score += 2
            elif abs_1m < 0.07: credit_score += 1
            else:               credit_score -= 1   # movimento forte = rischio gap

            # RSI vicino al centro = laterale = meglio
            rsi_dist = abs(rsi - 50)
            if rsi_dist < 10:   credit_score += 2
            elif rsi_dist < 20: credit_score += 1
            else:               credit_score -= 1

            # Direzione dello spread: vendiamo dalla parte opposta al trend debole
            # Se trend rialzista → vendiamo put spread (Bull Put Spread)
            # Se trend ribassista → vendiamo call spread (Bear Call Spread)
            bullish_signals = 0
            bearish_signals = 0
            if ret_1m >  0.02: bullish_signals += 2
            if ret_1m < -0.02: bearish_signals += 2
            if ret_1w >  0.01: bullish_signals += 1
            if ret_1w < -0.01: bearish_signals += 1
            if c > ma20: bullish_signals += 1
            else:        bearish_signals += 1
            if c > ma50: bullish_signals += 1
            else:        bearish_signals += 1

            # Bull put spread: guadagna se il mercato non SCENDE sotto lo strike
            # Bear call spread: guadagna se il mercato non SALE sopra lo strike
            if bullish_signals >= bearish_signals:
                direzione = 'bull_put'   # vendiamo put OTM (scommessa rialzista/laterale)
            else:
                direzione = 'bear_call'  # vendiamo call OTM (scommessa ribassista/laterale)

            out.append({
                'Ticker':        t,
                'Prezzo':        round(float(price), 2),
                'HV (%)':        round(hv*100, 1),
                'IV (%)':        round(iv_raw*100, 1) if iv_raw else None,
                'IV/HV':         iv_hv,
                'RSI':           round(rsi, 1),
                'Trend 1M (%)':  round(ret_1m*100, 2),
                'Trend 1W (%)':  round(ret_1w*100, 2),
                'Credit Score':  credit_score,
                'direzione':     direzione,
                'hv_raw':        hv,
                'iv_raw':        iv_raw if iv_raw else hv,
                'price_raw':     float(price),
            })
        except Exception:
            continue
    # Ordina per credit score decrescente (i migliori candidati per vendere volatilità)
    return sorted(out, key=lambda x: x['Credit Score'], reverse=True)

# ── BUILD CREDIT SPREAD ──────────────────────────────────────────
def build_credit_spread(ticker, price, hv, iv, direction, max_loss, tp_pct, dte, r=0.05, width_pct=0.05):
    """
    Credit spread: VENDIAMO l'opzione vicina (ATM/OTM) e COMPRIAMO quella più lontana come protezione.
    
    Bull Put Spread  → VENDI put strike alto (ATM), COMPRA put strike basso (OTM)
    Bear Call Spread → VENDI call strike basso (ATM), COMPRA call strike alto (OTM)

    max_loss  = massima perdita tollerata = larghezza spread - credito incassato
    tp_pct    = % del credito massimo da incassare come take profit (es 50% = chiudi a metà strada)
    """
    T    = dte / 365
    sigma = iv if iv and iv > 0 else hv  # usa IV per prezzare (più accurata del HV)
    step = 1 if price < 50 else (2.5 if price < 100 else 5)

    if direction == 'bull_put':
        # VENDI put ATM (K_short = strike venduto, più alto)
        # COMPRA put OTM (K_long  = strike comprato, più basso = protezione)
        K_short = round(price / step) * step                        # put ATM → vendiamo
        K_long  = round((price * (1 - width_pct)) / step) * step   # put OTM → compriamo
        if K_long >= K_short: K_long = K_short - step

        ps = bs(price, K_short, T, r, sigma, 'put')   # prezzo put venduta
        pl = bs(price, K_long,  T, r, sigma, 'put')   # prezzo put comprata
        gs = calc_greeks(price, K_short, T, r, sigma, 'put')
        gl = calc_greeks(price, K_long,  T, r, sigma, 'put')

        net_credit_1c   = (ps - pl) * 100              # credito incassato per 1 contratto
        max_loss_1c     = (K_short - K_long) * 100 - net_credit_1c  # perdita max 1 contratto
        strat_name      = 'Bull Put Spread'
        sell_label      = f"PUT {K_short}"
        buy_label       = f"PUT {K_long}"
        breakeven       = K_short - net_credit_1c / 100

    else:  # bear_call
        # VENDI call ATM (K_short = strike venduto, più basso)
        # COMPRA call OTM (K_long  = strike comprato, più alto = protezione)
        K_short = round(price / step) * step                        # call ATM → vendiamo
        K_long  = round((price * (1 + width_pct)) / step) * step   # call OTM → compriamo
        if K_long <= K_short: K_long = K_short + step

        ps = bs(price, K_short, T, r, sigma, 'call')  # prezzo call venduta
        pl = bs(price, K_long,  T, r, sigma, 'call')  # prezzo call comprata
        gs = calc_greeks(price, K_short, T, r, sigma, 'call')
        gl = calc_greeks(price, K_long,  T, r, sigma, 'call')

        net_credit_1c   = (ps - pl) * 100
        max_loss_1c     = (K_long - K_short) * 100 - net_credit_1c
        strat_name      = 'Bear Call Spread'
        sell_label      = f"CALL {K_short}"
        buy_label       = f"CALL {K_long}"
        breakeven       = K_short + net_credit_1c / 100

    if net_credit_1c <= 0: net_credit_1c = 0.01
    if max_loss_1c   <= 0: max_loss_1c   = 0.01

    # Numero contratti: max_loss totale / max_loss per contratto
    contracts        = max(1, int(max_loss / max_loss_1c))
    net_credit_tot   = round(net_credit_1c * contracts, 2)   # credito totale incassato
    max_loss_tot     = round(max_loss_1c   * contracts, 2)   # perdita massima reale

    # Take profit: chiudi quando hai incassato tp_pct del credito massimo
    tp_dollar        = round(net_credit_tot * tp_pct, 2)

    # Greeks netti (dal punto di vista del VENDITORE: invertiamo i segni)
    # Theta positivo per noi (il tempo lavora a favore)
    # Vega  negativo (la caduta di IV ci avvantaggia)
    net_theta = (gs['theta'] - gl['theta']) * contracts * 100   # positivo = bene
    net_vega  = (gs['vega']  - gl['vega'])  * contracts * 100   # negativo = guadagno da calo IV
    net_delta = (gs['delta'] - gl['delta']) * contracts * 100

    # Premio per azione (netto)
    net_credit_per_sh = round(net_credit_1c / 100, 2)

    # R/R: credito incassato / rischio massimo
    rr_ratio = round(net_credit_tot / max_loss_tot, 2) if max_loss_tot > 0 else 0

    return {
        'ticker':             ticker,
        'strategia':          strat_name,
        'direzione':          direction,
        'buy_label':          buy_label,
        'sell_label':         sell_label,
        'K_long':             K_long,
        'K_short':            K_short,
        'premio_sell':        round(ps, 2),
        'premio_buy':         round(pl, 2),
        'net_credit':         round(net_credit_1c, 2),
        'net_credit_per_sh':  net_credit_per_sh,
        'contratti':          contracts,
        'credito_totale':     net_credit_tot,
        'max_loss':           max_loss_tot,
        'max_loss_input':     round(max_loss, 2),
        'tp_pct':             tp_pct,
        'tp_dollar':          tp_dollar,
        'breakeven':          round(breakeven, 2),
        'dte':                dte,
        'price':              round(price, 2),
        'hv':                 hv,
        'iv':                 iv,
        'T':                  T,
        'delta':              round(net_delta, 2),
        'theta':              round(net_theta, 4),   # positivo = il tempo lavora per noi
        'vega':               round(net_vega, 4),    # negativo = calo IV ci avvantaggia
        'rr_ratio':           rr_ratio,
        'width':              abs(K_long - K_short),
    }

# ── GRAFICO P&L CREDIT SPREAD ────────────────────────────────────
def plot_pnl_credit(s):
    prices = np.linspace(s['price']*0.78, s['price']*1.22, 500)
    Kl, Ks = s['K_long'], s['K_short']
    credit  = s['net_credit'] / 100   # credito per azione
    c       = s['contratti']

    if s['direzione'] == 'bull_put':
        # Guadagno massimo (credito) se il prezzo è sopra K_short
        # Perdita massima se il prezzo è sotto K_long
        pnl = np.where(prices >= Ks,  credit,
              np.where(prices <= Kl,  credit - (Ks - Kl),
                       credit - (Ks - prices))) * c * 100
    else:  # bear_call
        # Guadagno massimo se il prezzo è sotto K_short
        # Perdita massima se il prezzo è sopra K_long
        pnl = np.where(prices <= Ks,  credit,
              np.where(prices >= Kl,  credit - (Kl - Ks),
                       credit - (prices - Ks))) * c * 100

    fig = go.Figure()

    fig.add_trace(go.Scatter(
        x=np.concatenate([prices, prices[::-1]]),
        y=np.concatenate([np.where(pnl>0,pnl,0), np.zeros(len(prices))]),
        fill='toself', fillcolor='rgba(76,175,130,0.10)',
        line=dict(width=0), showlegend=False, hoverinfo='skip'))
    fig.add_trace(go.Scatter(
        x=np.concatenate([prices, prices[::-1]]),
        y=np.concatenate([np.where(pnl<0,pnl,0), np.zeros(len(prices))]),
        fill='toself', fillcolor='rgba(192,95,95,0.10)',
        line=dict(width=0), showlegend=False, hoverinfo='skip'))

    fig.add_trace(go.Scatter(
        x=prices, y=pnl, mode='lines',
        line=dict(color='#d4a843', width=2.5),
        name='P&L',
        hovertemplate='<b>$%{x:.2f}</b><br>P&L: <b>$%{y:.0f}</b><extra></extra>'))

    fig.add_vline(x=s['price'],    line_dash='dash', line_color='#9aa3b0', line_width=1.5,
                  annotation=dict(text=f"<b>${s['price']}</b>", font=dict(color='#d0d3d8', size=11), bgcolor='#1c1e21', borderpad=3))
    fig.add_vline(x=s['breakeven'], line_dash='dot', line_color='#5a6272', line_width=1,
                  annotation=dict(text=f"BE ${s['breakeven']}", font=dict(color='#9aa3b0', size=10), bgcolor='#1c1e21', borderpad=3))
    fig.add_hline(y=0, line_color='rgba(255,255,255,0.15)', line_width=1)
    fig.add_hline(y=s['tp_dollar'],
                  line_dash='dash', line_color='#d4a843', line_width=1.2,
                  annotation=dict(text=f"TP {int(s['tp_pct']*100)}% = ${s['tp_dollar']:.0f}",
                                  font=dict(color='#d4a843', size=10), bgcolor='#1c1e21', borderpad=3))
    fig.add_hline(y=-s['max_loss'],
                  line_dash='dash', line_color='#c05f5f', line_width=1.2,
                  annotation=dict(text=f"Max Loss = ${s['max_loss']:.0f}",
                                  font=dict(color='#c05f5f', size=10), bgcolor='#1c1e21', borderpad=3))
    fig.add_hline(y=s['credito_totale'],
                  line_dash='dot', line_color='#4caf82', line_width=1,
                  annotation=dict(text=f"Credito max ${s['credito_totale']:.0f}",
                                  font=dict(color='#4caf82', size=10), bgcolor='#1c1e21', borderpad=3))

    fig.update_layout(
        height=420,
        paper_bgcolor='#111214', plot_bgcolor='#111214',
        font=dict(family='Inter', color='#d0d3d8', size=11),
        xaxis=dict(
            title='Prezzo ($)', gridcolor='#2e3035',
            showgrid=True, zeroline=False,
            tickfont=dict(size=10), tickformat='$.0f',
            fixedrange=False,
        ),
        yaxis=dict(
            title='P&L ($)', gridcolor='#2e3035',
            showgrid=True, zeroline=False,
            tickfont=dict(size=10), tickformat='$.0f',
            fixedrange=False,
        ),
        legend=dict(bgcolor='rgba(0,0,0,0)', font=dict(size=10),
                    orientation='h', yanchor='bottom', y=1.02, xanchor='left', x=0),
        margin=dict(l=55, r=20, t=45, b=50),
        autosize=True,
        dragmode='pan',
        modebar=dict(bgcolor='rgba(0,0,0,0)', color='#7a7e87', activecolor='#e0e2e5'),
    )
    return fig

# ── GRAFICO STORICO ──────────────────────────────────────────────
@st.cache_data(ttl=300)
def plot_price_history(ticker):
    hist = yf.download(ticker, period='3mo', progress=False, auto_adjust=True)
    if hist.empty: return None
    close = hist['Close'].squeeze()
    ma20  = close.rolling(20).mean()
    ma50  = close.rolling(50).mean()
    fig = go.Figure()
    fig.add_trace(go.Scatter(x=hist.index, y=close, mode='lines',
                             line=dict(color='#d4a843', width=2), name='Prezzo'))
    fig.add_trace(go.Scatter(x=hist.index, y=ma20, mode='lines',
                             line=dict(color='#9aa3b0', width=1.2, dash='dash'), name='MA20'))
    fig.add_trace(go.Scatter(x=hist.index, y=ma50, mode='lines',
                             line=dict(color='#c05f5f', width=1.2, dash='dot'), name='MA50'))
    fig.update_layout(
        height=210,
        paper_bgcolor='#111214', plot_bgcolor='#111214',
        font=dict(family='Inter', color='#d0d3d8', size=10),
        xaxis=dict(gridcolor='#2e3035', showgrid=True, tickfont=dict(size=9), fixedrange=False),
        yaxis=dict(gridcolor='#2e3035', showgrid=True, tickfont=dict(size=9), tickformat='$.0f', fixedrange=False),
        legend=dict(bgcolor='rgba(0,0,0,0)', font=dict(size=9),
                    orientation='h', yanchor='bottom', y=1.02, xanchor='left', x=0),
        margin=dict(l=50, r=10, t=35, b=30),
        autosize=True,
        dragmode='pan',
    )
    return fig

# ── SESSION STATE ────────────────────────────────────────────────
for k, v in [('scan_results',[]),('strategies',{})]:
    if k not in st.session_state: st.session_state[k] = v

# ── HEADER ───────────────────────────────────────────────────────
st.markdown("""
<div class="app-header">
  <div class="app-title">andpast <span class="app-badge">CREDIT</span></div>
  <div class="app-sub">Credit Spread Advisor · Opzioni Europee · Guadagna da Theta e Calo di Volatilità · Yahoo Finance</div>
</div>
""", unsafe_allow_html=True)

# ════════════════════════════════════════════════════════════════
# SIDEBAR
# ════════════════════════════════════════════════════════════════
with st.sidebar:
    st.markdown("### ⚙️ Risk Management")

    max_loss_input = st.number_input(
        "Max Loss ($) — Perdita massima tollerata",
        min_value=10.0, max_value=10000.0, value=200.0, step=10.0,
        help="Il numero di contratti viene calcolato in modo che la perdita massima non superi questo valore."
    )

    tp_pct_val = st.slider(
        "Take Profit (% del credito massimo)",
        min_value=25, max_value=90, value=50, step=5,
        help="Chiudi il trade quando hai incassato questa % del credito totale. 50% è il riferimento classico."
    ) / 100

    st.markdown(f"""
<div style="background:#1c1e21;border:1px solid #2e3035;border-radius:8px;padding:.7rem 1rem;margin-top:.5rem;font-size:.85rem;">
  <div style="color:#7a7e87;">Max Loss &nbsp;<b style="color:#c05f5f;">${max_loss_input:.0f}</b></div>
  <div style="color:#7a7e87;margin-top:.3rem;">Take Profit &nbsp;<b style="color:#d4a843;">{int(tp_pct_val*100)}% del credito incassato</b></div>
  <div style="color:#7a7e87;margin-top:.3rem;font-size:.78rem;">
    ✅ Theta lavora <b style="color:#4caf82;">per te</b> ogni giorno<br>
    ✅ Calo di IV = <b style="color:#4caf82;">profitto</b>
  </div>
</div>
""", unsafe_allow_html=True)

    st.markdown("---")
    st.markdown("### 📐 Parametri Strategia")
    dte       = st.slider("DTE (giorni a scadenza)", 7, 60, 30)
    width_pct = st.slider("Ampiezza spread (%)", 3, 15, 5,
                           help="Distanza % tra lo strike venduto e quello comprato") / 100
    direction = st.radio("Tipo spread",
                         ['Auto (basata su trend)',
                          'Solo Bull Put Spread',
                          'Solo Bear Call Spread'],
                         help="Bull Put: vendi put, guadagni se il mercato non scende.\nBear Call: vendi call, guadagni se il mercato non sale.")

    st.markdown("---")
    st.markdown("### 🔥 Filtro IV/HV")
    min_iv_hv = st.slider(
        "IV/HV minimo",
        min_value=0.8, max_value=2.0, value=1.0, step=0.1,
        help="Mostra solo titoli dove la volatilità implicita è almeno X volte quella storica. "
             "IV/HV > 1.2 = stai vendendo volatilità cara → edge statistico."
    )
    st.markdown(f"""
<div style="background:#1c1e21;border:1px solid #2e3035;border-radius:8px;padding:.6rem 1rem;margin-top:.3rem;font-size:.82rem;">
  <div style="color:#7a7e87;">Verranno mostrati solo titoli con</div>
  <div style="color:#e0e2e5;font-weight:600;margin-top:.2rem;">
    IV/HV &nbsp;&#8805;&nbsp;
    <span style="color:#d4a843;">{min_iv_hv:.1f}x</span>
  </div>
  <div style="color:#7a7e87;font-size:.76rem;margin-top:.3rem;">IV/HV ≥ 1.2 → volatilità cara → edge positivo</div>
</div>
""", unsafe_allow_html=True)

    st.markdown("---")
    st.markdown("### 📋 Lista Titoli")
    st.markdown("""
<div style="background:rgba(212,168,67,.08);border:1px solid rgba(212,168,67,.3);border-radius:8px;
padding:.6rem .9rem;margin-bottom:.7rem;font-size:.80rem;color:#d4a843;">
  ⚡ Default: opzioni <b>europee</b><br>
  SPX/NDX/RUT = stile europeo puro<br>
  (nessun esercizio anticipato)
</div>
""", unsafe_allow_html=True)

    # Default: indici con opzioni europee
    default_tickers = "SPX,NDX,RUT,XSP,SPXW,^SPX,^NDX,^RUT,SPY,QQQ,IWM,GLD,SLV,TLT,EEM,GDX"
    custom    = st.text_area("Ticker (separati da virgola)", default_tickers, height=100)
    scan_btn  = st.button("🔍 Scansiona Mercato", use_container_width=True)

    st.markdown("""
<div style="font-size:.76rem;color:#7a7e87;margin-top:.5rem;line-height:1.5;">
  <b style="color:#d0d3d8;">Nota:</b> SPX, NDX, RUT hanno opzioni europee native.
  SPY/QQQ/IWM sono ETF (opzioni americane) ma inclusi per confronto.
</div>
""", unsafe_allow_html=True)

# ════════════════════════════════════════════════════════════════
# TABS
# ════════════════════════════════════════════════════════════════
tab1, tab2, tab3, tab4 = st.tabs(["📊 Scanner & Strategie", "📈 Dashboard", "📋 Storico", "📊 Statistiche"])

# ── TAB 1: SCANNER ───────────────────────────────────────────────
with tab1:
    if scan_btn:
        tickers_list = [t.strip().upper().replace('^','') for t in custom.split(',') if t.strip()]
        # Normalizza: SPX → ^GSPC, NDX → ^NDX, RUT → ^RUT per yfinance
        ticker_map = {
            'SPX': '^GSPC', 'SPXW': '^GSPC',
            'NDX': '^NDX',
            'RUT': '^RUT',
            'XSP': '^GSPC',   # mini-SPX segue SPX
        }
        tickers_yfin = [ticker_map.get(t, t) for t in tickers_list]
        # Usa i ticker originali come label, yfinance ticker per i dati
        ticker_pairs = list(zip(tickers_list, tickers_yfin))

        with st.spinner(f"Analisi di {len(tickers_list)} titoli..."):
            # Scansiona con i ticker yfinance
            results_raw = scan_candidates(tuple(tickers_yfin))
            # Rimappa i ticker display
            reverse_map = {v: k for k, v in ticker_map.items()}
            for r in results_raw:
                display = reverse_map.get(r['Ticker'], r['Ticker'])
                r['Ticker_display'] = display

            st.session_state['scan_results'] = results_raw
            st.session_state['strategies']   = {}

            for r in results_raw:
                iv_hv = r.get('IV/HV')
                if iv_hv is not None and iv_hv < min_iv_hv:
                    continue

                dir_code = r.get('direzione', 'bull_put')
                if direction == 'Solo Bull Put Spread':  dir_code = 'bull_put'
                if direction == 'Solo Bear Call Spread': dir_code = 'bear_call'

                tk = r.get('Ticker','')
                if not tk: continue
                try:
                    s = build_credit_spread(
                        r.get('Ticker_display', tk),
                        r['price_raw'], r['hv_raw'], r['iv_raw'],
                        dir_code, max_loss_input, tp_pct_val, dte, width_pct=width_pct
                    )
                    st.session_state['strategies'][tk] = s
                except Exception as e:
                    st.warning(f"Errore su {tk}: {e}")

    results    = st.session_state['scan_results']
    strategies = st.session_state['strategies']

    if not results:
        st.markdown("""
<div style="text-align:center;padding:4rem;color:#7a7e87;">
  <div style="font-size:2.5rem;">🔍</div>
  <div style="margin-top:1rem;font-size:1rem;">Imposta i parametri e clicca <b>Scansiona Mercato</b></div>
  <div style="margin-top:.5rem;font-size:.85rem;">
    L'app cerca titoli con <b>IV alta rispetto alla HV</b>:<br>
    più IV/HV è alto, più stai vendendo volatilità cara → edge statistico a tuo favore.
  </div>
</div>""", unsafe_allow_html=True)
    else:
        n_excluded = len(results) - len(strategies)
        if n_excluded > 0:
            st.info(f"🔎 {n_excluded} titol{'o' if n_excluded==1 else 'i'} esclus{'o' if n_excluded==1 else 'i'} "
                    f"perché IV/HV < {min_iv_hv:.1f}x — mostro {len(strategies)} su {len(results)} candidati.")

        # Summary strip
        n_bp  = sum(1 for s in strategies.values() if s.get('direzione')=='bull_put')
        n_bc  = len(strategies) - n_bp
        avg_ivratio = np.mean([r['IV/HV'] for r in results if r.get('IV/HV')]) if results else 0

        c1,c2,c3,c4 = st.columns(4)
        def mcard(col, label, val, cls=''):
            col.markdown(f'<div class="metric-card"><div class="metric-label">{label}</div>'
                         f'<div class="metric-value {cls}">{val}</div></div>', unsafe_allow_html=True)
        mcard(c1, 'Candidati',      len(strategies))
        mcard(c2, '🐂 / 🐻',        f'{n_bp} / {n_bc}', 'yellow')
        mcard(c3, 'IV/HV media',    f'{avg_ivratio:.2f}x')
        mcard(c4, 'Max Loss / trade', f'${max_loss_input:.0f}', 'red')

        st.markdown("<br>", unsafe_allow_html=True)

        for r in results:
            tk = r['Ticker']
            s  = strategies.get(tk)
            if not s: continue

            iv_hv    = r.get('IV/HV', 0) or 0
            iv_class = 'iv-high' if iv_hv >= 1.2 else ('iv-norm' if iv_hv >= 1.0 else 'iv-low')
            iv_label = '🔥 IV ALTA' if iv_hv >= 1.5 else ('✅ IV OK' if iv_hv >= 1.0 else '⚠️ IV BASSA')

            dir_emoji = "🐂" if s['direzione']=='bull_put' else "🐻"
            cs = r.get('Credit Score', 0)

            with st.expander(
                f"{dir_emoji} **{s['ticker']}** — {s['strategia']} | "
                f"Credito ${s['credito_totale']:.2f} | Max Loss ${s['max_loss']:.2f} | "
                f"IV/HV {iv_hv:.2f}x | Score {cs}",
                expanded=False
            ):
                col_l, col_r = st.columns([1, 1.6])

                # ── COLONNA SINISTRA ──────────────────────────────
                with col_l:
                    st.markdown(f"""
<div class="kv-box" style="margin-bottom:.5rem;">
  <div style="font-size:1.15rem;font-weight:700;color:var(--txt);">{s['ticker']}
    <span style="font-size:.82rem;color:var(--muted);font-weight:400;">{s['strategia']}</span>
    <span class="iv-badge {iv_class}">{iv_label}</span>
  </div>
  <div style="margin-top:.4rem;font-size:.82rem;color:var(--muted);">
    Prezzo <b style="color:var(--txt)">${s['price']:.2f}</b> &nbsp;·&nbsp;
    HV <b style="color:var(--txt)">{r['HV (%)']}%</b> &nbsp;·&nbsp;
    IV <b style="color:var(--txt)">{r.get('IV (%)', '—')}%</b> &nbsp;·&nbsp;
    IV/HV <b style="color:var(--gold)">{iv_hv:.2f}x</b> &nbsp;·&nbsp;
    RSI <b style="color:var(--txt)">{r['RSI']}</b>
  </div>
  <div style="margin-top:.3rem;font-size:.78rem;color:var(--muted);">
    Credit Score: <b style="color:{'var(--pos)' if cs >= 3 else 'var(--hi)'}">{cs}</b> &nbsp;·&nbsp;
    Trend 1M: <b style="color:var(--txt)">{r['Trend 1M (%)']:+.1f}%</b> &nbsp;·&nbsp;
    Trend 1W: <b style="color:var(--txt)">{r['Trend 1W (%)']:+.1f}%</b>
  </div>
</div>
""", unsafe_allow_html=True)

                    # Ordini — credit spread: prima VENDI, poi COMPRA protezione
                    st.markdown(f'<div class="order-sell-open">▼ VENDI {s["sell_label"]} @ ${s["premio_sell"]:.2f} &nbsp;(incassi)</div>', unsafe_allow_html=True)
                    st.markdown(f'<div class="order-buy-prot">▲ COMPRA {s["buy_label"]} @ ${s["premio_buy"]:.2f} &nbsp;(protezione)</div>', unsafe_allow_html=True)

                    st.markdown(f"""
<div class="kv-box">
<table>
  <tr><td class="kv-label">Contratti</td>         <td class="kv-val">{s['contratti']}</td></tr>
  <tr><td class="kv-label">Credito per azione</td><td class="kv-gold">${s['net_credit_per_sh']:.2f} / az.</td></tr>
  <tr><td class="kv-label">Credito totale</td>    <td class="kv-gold">+${s['credito_totale']:.2f}</td></tr>
  <tr><td class="kv-label">Max Loss</td>          <td class="kv-neg">−${s['max_loss']:.2f}</td></tr>
  <tr><td class="kv-label">Take Profit ({int(s['tp_pct']*100)}%)</td><td class="kv-pos">+${s['tp_dollar']:.2f}</td></tr>
  <tr><td class="kv-label">Breakeven</td>         <td class="kv-val">${s['breakeven']:.2f}</td></tr>
  <tr><td class="kv-label">Larghezza spread</td>  <td class="kv-val">${s['width']:.0f}</td></tr>
  <tr><td class="kv-label">Credito/Rischio</td>   <td class="kv-val">{s['rr_ratio']:.2f}x</td></tr>
  <tr><td class="kv-label">Scadenza</td>          <td class="kv-val">{s['dte']} giorni</td></tr>
</table>
</div>
""", unsafe_allow_html=True)

                    # Box ordini gestione
                    st.markdown(f"""
<div class="tp-box">
  <div class="tp-label">📤 Gestione trade</div>
  <div style="margin-top:.6rem;">
    <div style="font-size:.78rem;color:var(--muted);text-transform:uppercase;letter-spacing:1px;">Take Profit — {int(s['tp_pct']*100)}% del credito</div>
    <div style="color:var(--gold);font-size:1.2rem;font-weight:700;margin-top:.2rem;">
      Ricompra a <b>${s['credito_totale'] - s['tp_dollar']:.2f}</b>
      <span class="r-badge">+${s['tp_dollar']:.2f}</span>
    </div>
    <div style="font-size:.8rem;color:var(--muted);margin-top:.2rem;">
      Incassi ${s['credito_totale']:.2f} → ricompri quando vale ${s['credito_totale'] - s['tp_dollar']:.2f}
    </div>
  </div>
  <div style="border-top:1px solid var(--bdr);margin:.7rem 0;"></div>
  <div>
    <div style="font-size:.78rem;color:var(--muted);text-transform:uppercase;letter-spacing:1px;">Stop Loss</div>
    <div style="color:var(--neg);font-size:1.2rem;font-weight:700;margin-top:.2rem;">
      Ricompra a <b>${s['credito_totale'] + s['max_loss']:.2f}</b>
      <span class="r-badge" style="background:rgba(192,95,95,.12);border-color:#c05f5f;color:#c05f5f;">−${s['max_loss']:.2f}</span>
    </div>
    <div style="font-size:.8rem;color:var(--muted);margin-top:.2rem;">
      Spread vale ${s['credito_totale'] + s['max_loss']:.2f} → perdita = ${s['max_loss']:.2f}
    </div>
  </div>
</div>
""", unsafe_allow_html=True)

                    # Greeks — per credit spread i segni hanno significato opposto
                    theta_col = 'var(--pos)' if s['theta'] > 0 else 'var(--neg)'
                    vega_col  = 'var(--pos)' if s['vega']  < 0 else 'var(--neg)'
                    st.markdown(f"""
<div class="greek-box">
  <div class="greek-title">Greeks netti (venditore) · Theta e Vega POSITIVI = a tuo favore</div>
  <div class="greek-grid">
    <div class="greek-item">
      <div class="greek-lbl">Delta</div>
      <div class="greek-num">{s['delta']}</div>
    </div>
    <div class="greek-item">
      <div class="greek-lbl">Theta/gg ✅</div>
      <div style="color:{theta_col};font-size:1rem;font-weight:700;">{s['theta']:+.4f}</div>
    </div>
    <div class="greek-item">
      <div class="greek-lbl">Vega (IV↓=✅)</div>
      <div style="color:{vega_col};font-size:1rem;font-weight:700;">{s['vega']:+.4f}</div>
    </div>
  </div>
  <div style="font-size:.74rem;color:#7a7e87;margin-top:.5rem;text-align:center;">
    Theta positivo = guadagni ${abs(s['theta']):.2f}/gg · Vega negativo = calo IV = profitto
  </div>
</div>
""", unsafe_allow_html=True)

                    note_input = st.text_area("📝 Note entrata", placeholder="Setup, contesto IV, motivo della direzione...", key=f"note_{tk}", height=80)
                    if st.button("➕ Aggiungi a storico", key=f"add_{tk}"):
                        add_trade({
                            'ticker':        s['ticker'],
                            'strategia':     s['strategia'],
                            'buy':           s['buy_label'],
                            'sell':          s['sell_label'],
                            'contratti':     s['contratti'],
                            'ingresso':      s['credito_totale'],
                            'credito_totale':s['credito_totale'],
                            'max_loss':      s['max_loss'],
                            'R_dollar':      s['max_loss'],
                            'tp_pct':        s['tp_pct'],
                            'tp_dollar':     s['tp_dollar'],
                            'breakeven':     s['breakeven'],
                            'dte':           s['dte'],
                            'iv_hv':         iv_hv,
                            'note_entrata':  note_input,
                        })
                        st.success("Trade aggiunto!")

                # ── COLONNA DESTRA ────────────────────────────────
                with col_r:
                    pnl_fig = plot_pnl_credit(s)
                    st.plotly_chart(pnl_fig, use_container_width=True,
                                   config={'scrollZoom':True,'displayModeBar':True,
                                           'modeBarButtonsToRemove':['select2d','lasso2d','autoScale2d','toImage'],
                                           'displaylogo':False})
                    hist_fig = plot_price_history(r['Ticker'])
                    if hist_fig:
                        st.plotly_chart(hist_fig, use_container_width=True,
                                       config={'scrollZoom':True,'displayModeBar':True,
                                               'modeBarButtonsToRemove':['select2d','lasso2d','toImage'],
                                               'displaylogo':False})

# ── TAB 2: DASHBOARD ─────────────────────────────────────────────
with tab2:
    history      = load_history()
    open_trades  = [h for h in history if h.get('stato')=='Aperto']
    closed_trades= [h for h in history if h.get('stato')=='Chiuso']

    st.markdown("### 📈 Dashboard Portfolio")

    if not history:
        st.info("Nessun trade registrato. Usa lo Scanner e clicca ➕ Aggiungi a storico.")
    else:
        tot_rischio   = sum(t.get('max_loss', t.get('R_dollar',0)) for t in open_trades)
        tot_tp        = sum(t.get('tp_dollar', 0) for t in open_trades)
        tot_credito   = sum(t.get('credito_totale', t.get('ingresso',0)) for t in open_trades)
        tot_pnl       = sum(t.get('pnl_finale',0) for t in closed_trades)

        d1,d2,d3,d4 = st.columns(4)
        def mcard(col, label, val, cls=''):
            col.markdown(f'<div class="metric-card"><div class="metric-label">{label}</div>'
                         f'<div class="metric-value {cls}">{val}</div></div>', unsafe_allow_html=True)

        mcard(d1, 'Trade aperti',     len(open_trades))
        mcard(d2, 'Rischio totale',   f'${tot_rischio:.0f}', 'red')
        mcard(d3, 'Credito incassato',f'${tot_credito:.0f}', 'yellow')
        pnl_cls = 'green' if tot_pnl >= 0 else 'red'
        mcard(d4, 'P&L realizzato',   f'${tot_pnl:.0f}', pnl_cls)

        st.markdown("<br>", unsafe_allow_html=True)

        if open_trades:
            st.markdown("### 🔔 Monitoraggio trade aperti")
            for trade in open_trades:
                tk2 = trade.get('ticker','')
                try:
                    cur    = yf.Ticker(tk2).fast_info.last_price
                    be     = trade.get('breakeven', 0)
                    tp_d   = trade.get('tp_dollar', 0)
                    ml     = trade.get('max_loss', trade.get('R_dollar',1))
                    cred   = trade.get('credito_totale', trade.get('ingresso',0))
                    strat  = trade.get('strategia','')

                    if 'Put' in strat:
                        # Bull Put: guadagno se prezzo > breakeven
                        prog = max(0, min(1, (cur - be) / max(abs(cur - be) + 1, 1)))
                        prog = 1.0 if cur > be else max(0, (cur - (be - cred)) / max(cred, 1))
                    else:
                        # Bear Call: guadagno se prezzo < breakeven
                        prog = max(0, min(1, (be - cur) / max(abs(be - cur) + 1, 1)))
                        prog = 1.0 if cur < be else max(0, ((be + cred) - cur) / max(cred, 1))

                    prog  = min(max(prog, 0), 1.0)
                    col_v = '#4caf82' if prog>=0.8 else ('#d4a843' if prog>=0.4 else '#c05f5f')
                    icon  = '🚨' if prog>=0.9 else ('⚡' if prog>=0.5 else '·')

                    st.markdown(f"""
<div style="background:#1c1e21;border:1px solid #2e3035;border-radius:10px;padding:1rem;margin:.4rem 0;">
  <div style="display:flex;justify-content:space-between;margin-bottom:.5rem;">
    <span style="color:#e0e2e5;font-weight:600;">{icon} {tk2} — {strat}</span>
    <span style="color:{col_v};font-weight:700;">{prog*100:.0f}% verso TP</span>
  </div>
  <div style="background:#111214;border-radius:4px;height:7px;">
    <div style="background:{col_v};width:{prog*100:.0f}%;height:7px;border-radius:4px;"></div>
  </div>
  <div style="color:#7a7e87;font-size:.8rem;margin-top:.35rem;">
    Prezzo: ${cur:.2f} · Breakeven: ${be:.2f} · Credito: ${cred:.2f} · TP: +${tp_d:.0f} · Max Loss: −${ml:.0f}
  </div>
</div>
""", unsafe_allow_html=True)
                except Exception:
                    st.caption(f"· {tk2} — dati non disponibili")

# ── TAB 3: STORICO ───────────────────────────────────────────────
with tab3:
    st.markdown("### 📋 Storico Operazioni")
    history = load_history()

    if not history:
        st.info("Nessuna operazione registrata.")
    else:
        cf1, cf2 = st.columns([2,1])
        with cf1:
            filtro = st.selectbox("Filtra", ["Tutti","Aperto","Chiuso"])
        with cf2:
            if st.button("🗑️ Cancella tutto"):
                save_history([]); st.rerun()

        filtered = history if filtro=='Tutti' else [h for h in history if h.get('stato')==filtro]

        for trade in filtered:
            with st.expander(
                f"**{trade.get('ticker','')}** — {trade.get('strategia','')} | "
                f"{trade.get('data_apertura','')} | {trade.get('stato','')}",
                expanded=False
            ):
                e1, e2 = st.columns(2)
                with e1:
                    st.markdown(f"🟡 **VENDI:** {trade.get('sell','')}")
                    st.markdown(f"🔴 **COMPRA (prot):** {trade.get('buy','')}")
                    st.markdown(f"**Contratti:** {trade.get('contratti','')}")
                    st.markdown(f"**Credito incassato:** ${trade.get('credito_totale', trade.get('ingresso',''))}")
                with e2:
                    st.markdown(f"**Max Loss:** ${trade.get('max_loss', trade.get('R_dollar',''))}")
                    st.markdown(f"**Take Profit ({int(trade.get('tp_pct',0.5)*100)}%):** ${trade.get('tp_dollar','')}")
                    st.markdown(f"**Breakeven:** ${trade.get('breakeven','')}")
                    iv_hv_t = trade.get('iv_hv','—')
                    st.markdown(f"**IV/HV al setup:** {iv_hv_t}x")

                ne = trade.get('note_entrata','')
                nu = trade.get('note_uscita','')
                if ne: st.markdown(f"📝 **Note entrata:** {ne}")
                if nu: st.markdown(f"📤 **Note uscita:** {nu}")

                st.markdown("---")
                if trade.get('stato') == 'Aperto':
                    note_u = st.text_area("📤 Note uscita", placeholder="TP raggiunto / SL / IV spike / altro...", key=f"noteu_{trade['id']}", height=70)
                    ca, cb, cc = st.columns(3)
                    with ca:
                        pnl_in = st.number_input("P&L finale ($)", value=0.0, key=f"pnl_{trade['id']}")
                    motivo_options = ["Take Profit ✅", "Stop Loss ❌", "IV spike ⚡", "Regola tempo ⏱️", "Manuale 🖐️"]
                    with cb:
                        motivo = st.selectbox("Motivo chiusura", motivo_options, key=f"mot_{trade['id']}")
                    with cc:
                        st.markdown("<br>", unsafe_allow_html=True)
                        if st.button("✅ Chiudi", key=f"close_{trade['id']}"):
                            for h in history:
                                if h['id']==trade['id']:
                                    h['stato']='Chiuso'
                                    h['data_chiusura']=datetime.now().strftime("%d/%m/%Y %H:%M")
                                    h['pnl_finale']=pnl_in
                                    h['motivo_chiusura']=motivo
                                    h['note_uscita']=note_u
                            save_history(history); st.rerun()
                else:
                    pnl_f  = trade.get('pnl_finale', 0)
                    mot_f  = trade.get('motivo_chiusura','—')
                    data_c = trade.get('data_chiusura','—')
                    pnl_col = '#4caf82' if pnl_f >= 0 else '#c05f5f'
                    st.markdown(f"""
<div style="background:#1c1e21;border:1px solid #2e3035;border-radius:8px;padding:.7rem 1rem;font-size:.88rem;">
  <span style="color:#7a7e87;">Chiuso il</span> <b style="color:#e0e2e5;">{data_c}</b> &nbsp;·&nbsp;
  <span style="color:#7a7e87;">Motivo:</span> <b style="color:#e0e2e5;">{mot_f}</b> &nbsp;·&nbsp;
  <span style="color:#7a7e87;">P&L:</span> <b style="color:{pnl_col};">${pnl_f:.0f}</b>
</div>""", unsafe_allow_html=True)

                if st.button("🗑️ Elimina", key=f"del_{trade['id']}"):
                    save_history([h for h in history if h['id']!=trade['id']]); st.rerun()

# ── TAB 4: STATISTICHE ──────────────────────────────────────────
with tab4:
    st.markdown("### 📊 Statistiche & Edge Analysis")
    history_s = load_history()
    closed_s  = [h for h in history_s if h.get('stato')=='Chiuso' and 'pnl_finale' in h]

    if len(closed_s) < 2:
        st.info("Servono almeno 2 trade chiusi per calcolare le statistiche.")
    else:
        pnls      = [h['pnl_finale'] for h in closed_s]
        wins      = [p for p in pnls if p > 0]
        losses    = [p for p in pnls if p <= 0]
        n         = len(pnls)
        n_win     = len(wins)
        win_rate  = n_win / n * 100
        avg_win   = np.mean(wins)   if wins   else 0
        avg_loss  = abs(np.mean(losses)) if losses else 0
        expectancy= np.mean(pnls)
        pf        = (sum(wins) / abs(sum(losses))) if losses and sum(losses) != 0 else float('inf')

        # Streak
        best_streak = worst_streak = cur_streak = 0
        cur_type = None
        for p in pnls:
            t = 'w' if p > 0 else 'l'
            if t == cur_type:
                cur_streak += 1
            else:
                cur_type   = t
                cur_streak = 1
            if t == 'w': best_streak  = max(best_streak,  cur_streak)
            else:        worst_streak = max(worst_streak, cur_streak)

        # Analisi per motivo di chiusura (IV spike è nuovo)
        s1,s2,s3,s4 = st.columns(4)
        def scard(col, label, val, cls=''):
            col.markdown(f'<div class="metric-card"><div class="metric-label">{label}</div>'
                         f'<div class="metric-value {cls}">{val}</div></div>', unsafe_allow_html=True)

        scard(s1, 'Trade totali',  n)
        wr_cls = 'green' if win_rate >= 50 else 'red'
        scard(s2, 'Win Rate',      f'{win_rate:.1f}%', wr_cls)
        exp_cls = 'green' if expectancy >= 0 else 'red'
        scard(s3, 'Expectancy',    f'${expectancy:.1f}', exp_cls)
        pf_cls = 'green' if pf >= 1 else 'red'
        scard(s4, 'Profit Factor', f'{pf:.2f}', pf_cls)

        st.markdown("<br>", unsafe_allow_html=True)

        s5,s6,s7,s8 = st.columns(4)
        scard(s5, 'Avg Win',      f'${avg_win:.1f}',  'green')
        scard(s6, 'Avg Loss',     f'${avg_loss:.1f}', 'red')
        scard(s7, 'Best streak',  f'{best_streak} ✅')
        scard(s8, 'Worst streak', f'{worst_streak} ❌')

        st.markdown("<br>", unsafe_allow_html=True)

        edge_color = '#4caf82' if expectancy > 0 else '#c05f5f'
        edge_label = 'EDGE POSITIVO ✅' if expectancy > 0 else 'EDGE NEGATIVO ❌'
        edge_msg   = (f"Su {n} trade, guadagni mediamente ${expectancy:.1f} per operazione. "
                      f"Profit Factor {pf:.2f}. Con credit spread un Win Rate >60% è normale.") if expectancy > 0 else \
                     (f"Su {n} trade, perdi mediamente ${abs(expectancy):.1f} per operazione. "
                      f"Verifica se stai entrando con IV/HV sufficientemente alta e gestendo bene gli IV spike.")
        st.markdown(f"""
<div style="background:#1c1e21;border:1px solid {edge_color};border-radius:12px;padding:1.2rem 1.5rem;margin-bottom:1.2rem;">
  <div style="color:{edge_color};font-size:1rem;font-weight:700;margin-bottom:.4rem;">{edge_label}</div>
  <div style="color:#d0d3d8;font-size:.88rem;">{edge_msg}</div>
</div>
""", unsafe_allow_html=True)

        # Equity Curve
        st.markdown("#### Equity Curve")
        cumulative = np.cumsum([0] + pnls).tolist()
        trade_nums = list(range(len(cumulative)))
        dates_lbl  = ['Start'] + [h.get('data_chiusura', f'T{i+1}') for i,h in enumerate(closed_s)]

        fig_eq = go.Figure()
        fig_eq.add_trace(go.Scatter(
            x=trade_nums, y=cumulative,
            fill='tozeroy',
            fillcolor='rgba(212,168,67,0.07)' if cumulative[-1] >= 0 else 'rgba(192,95,95,0.08)',
            line=dict(color='#d4a843' if cumulative[-1] >= 0 else '#c05f5f', width=2.5),
            mode='lines+markers',
            marker=dict(size=7,
                color=['#4caf82' if (cumulative[i]-cumulative[i-1])>=0 else '#c05f5f'
                       for i in range(len(cumulative))],
                line=dict(width=1, color='#111214')),
            text=dates_lbl,
            hovertemplate='<b>%{text}</b><br>Equity: $%{y:.0f}<extra></extra>',
            name='Equity'
        ))
        fig_eq.add_hline(y=0, line_color='rgba(255,255,255,0.15)', line_width=1)

        peak = max(cumulative)
        trough_after_peak = min(cumulative[cumulative.index(peak):]) if peak > 0 else 0
        max_dd = peak - trough_after_peak
        if max_dd > 0:
            fig_eq.add_annotation(
                text=f"Max DD: −${max_dd:.0f}",
                xref="paper", yref="paper", x=0.98, y=0.02,
                showarrow=False, font=dict(color='#c05f5f', size=10),
                bgcolor='#1c1e21', borderpad=4
            )

        fig_eq.update_layout(
            height=320, paper_bgcolor='#111214', plot_bgcolor='#111214',
            font=dict(family='Inter', color='#d0d3d8', size=11),
            xaxis=dict(title='Numero trade', gridcolor='#2e3035', tickfont=dict(size=10), fixedrange=False),
            yaxis=dict(title='P&L cumulativo ($)', gridcolor='#2e3035', tickfont=dict(size=10),
                       tickformat='$.0f', fixedrange=False),
            margin=dict(l=55,r=20,t=20,b=45),
            showlegend=False, dragmode='pan',
        )
        st.plotly_chart(fig_eq, use_container_width=True,
                        config={'scrollZoom':True,'displayModeBar':True,'displaylogo':False,
                                'modeBarButtonsToRemove':['select2d','lasso2d','toImage']})

        # Distribuzione P&L
        st.markdown("#### Distribuzione P&L per trade")
        colors_bar = ['#4caf82' if p >= 0 else '#c05f5f' for p in pnls]
        labels_bar = [h.get('ticker','?') + '<br>' + h.get('data_chiusura','')[:10] for h in closed_s]

        fig_dist = go.Figure()
        fig_dist.add_trace(go.Bar(
            x=list(range(1, n+1)), y=pnls,
            marker_color=colors_bar,
            text=[f'${p:.0f}' for p in pnls],
            textposition='outside', textfont=dict(size=9),
            customdata=labels_bar,
            hovertemplate='<b>%{customdata}</b><br>P&L: $%{y:.0f}<extra></extra>',
        ))
        fig_dist.add_hline(y=0, line_color='rgba(255,255,255,0.2)', line_width=1)
        fig_dist.add_hline(y=expectancy, line_dash='dash', line_color='#d4a843', line_width=1,
                           annotation=dict(text=f'Media ${expectancy:.0f}', font=dict(color='#d4a843', size=10)))
        fig_dist.update_layout(
            height=280, paper_bgcolor='#111214', plot_bgcolor='#111214',
            font=dict(family='Inter', color='#d0d3d8', size=10),
            xaxis=dict(title='Trade #', gridcolor='#2e3035', tickfont=dict(size=9), fixedrange=False),
            yaxis=dict(title='P&L ($)', gridcolor='#2e3035', tickfont=dict(size=9),
                       tickformat='$.0f', fixedrange=False),
            margin=dict(l=50,r=20,t=20,b=45),
            showlegend=False, dragmode='pan',
        )
        st.plotly_chart(fig_dist, use_container_width=True,
                        config={'scrollZoom':True,'displayModeBar':True,'displaylogo':False,
                                'modeBarButtonsToRemove':['select2d','lasso2d','toImage']})

        # Performance per motivo
        st.markdown("#### Performance per motivo di chiusura")
        motivi = {}
        for h in closed_s:
            m = h.get('motivo_chiusura','Non specificato')
            if m not in motivi: motivi[m] = []
            motivi[m].append(h['pnl_finale'])

        rows = []
        for m, vals in motivi.items():
            w = len([v for v in vals if v > 0])
            rows.append({'Motivo': m, 'Trade': len(vals),
                         'Win Rate': f"{w/len(vals)*100:.0f}%",
                         'P&L Medio': f"${np.mean(vals):.1f}",
                         'P&L Tot': f"${sum(vals):.0f}"})
        if rows:
            st.dataframe(pd.DataFrame(rows).set_index('Motivo'), use_container_width=True)

        # Performance per ticker
        st.markdown("#### Performance per ticker")
        tickers_stat = {}
        for h in closed_s:
            tk_ = h.get('ticker','?')
            if tk_ not in tickers_stat: tickers_stat[tk_] = []
            tickers_stat[tk_].append(h['pnl_finale'])

        rows_t = []
        for tk_, vals in sorted(tickers_stat.items(), key=lambda x: sum(x[1]), reverse=True):
            w = len([v for v in vals if v > 0])
            rows_t.append({'Ticker': tk_, 'Trade': len(vals),
                           'Win Rate': f"{w/len(vals)*100:.0f}%",
                           'P&L Medio': f"${np.mean(vals):.1f}",
                           'P&L Tot': f"${sum(vals):.0f}"})
        if rows_t:
            st.dataframe(pd.DataFrame(rows_t).set_index('Ticker'), use_container_width=True)

st.markdown("---")
st.caption("⚠️ andpast Credit è uno strumento educativo. Non costituisce consulenza finanziaria. Il trading di opzioni comporta rischi significativi, incluso il rischio di perdita totale del capitale investito.")
