import streamlit as st
import yfinance as yf
import pandas as pd
import plotly.graph_objects as go
from streamlit_autorefresh import st_autorefresh

# --- KONFIGURACE PRO BĚH 24/7 ---
st.set_page_config(page_title="NEURAL ALPHA SCANNER PRO", layout="wide")
st_autorefresh(interval=30000, key="global_refresh") 

st.markdown("""
    <style>
    .main { background-color: #050505; }
    [data-testid="stMetricValue"] { color: #00ffcc; font-family: 'Courier New', monospace; font-size: 1.8rem; }
    .signal-box-buy { background-color: #002200; padding: 30px; border: 4px solid #00ff00; border-radius: 15px; text-align: center; animation: blinker 1.5s linear infinite; margin-bottom: 20px; }
    .signal-box-sell { background-color: #220000; padding: 30px; border: 4px solid #ff4b4b; border-radius: 15px; text-align: center; animation: blinker 1.5s linear infinite; margin-bottom: 20px; }
    @keyframes blinker { 50% { opacity: 0.6; } }
    </style>
    """, unsafe_allow_html=True)

def get_market_data():
    symbols = {"GOLD": "GC=F", "OIL": "CL=F", "USD_INDEX": "DX-Y.NYB", "USDCAD": "CAD=X", "VIX": "^VIX"}
    try:
        data = yf.download(list(symbols.values()), period="5d", interval="5m", progress=False)['Close']
        if isinstance(data.columns, pd.MultiIndex):
            data.columns = data.columns.get_level_values(1)
        inv_map = {v: k for k, v in symbols.items()}
        return data.rename(columns=inv_map).ffill().dropna()
    except: return pd.DataFrame()

def check_signals(df):
    if len(df) < 50: return []
    df['RATIO'] = df['GOLD'] / df['USD_INDEX']
    z = (df['RATIO'] - df['RATIO'].rolling(50).mean()) / df['RATIO'].rolling(50).std()
    last_z = z.iloc[-1]
    if last_z < -2.1: return [{"T": "BUY", "A": "ZLATO", "R": f"Podhodnoceno (Z:{last_z:.2f})"}]
    if last_z > 2.1: return [{"T": "SELL", "A": "ZLATO", "R": f"Nadhodnoceno (Z:{last_z:.2f})"}]
    return []

try:
    df = get_market_data()
    if not df.empty:
        signals = check_signals(df)
        
        # Metriky
        m = st.columns(5)
        for i, col in enumerate(['USD_INDEX', 'GOLD', 'OIL', 'USDCAD', 'VIX']):
            change = ((df[col].iloc[-1] - df[col].iloc[0]) / df[col].iloc[0]) * 100
            m[i].metric(col, f"{df[col].iloc[-1]:.2f}", f"{change:.2f}%")

        # Signály a Zvuk
        if signals:
            st.components.v1.html('<audio autoplay><source src="https://actions.google.com"></…o>', height=0)
            for s in signals:
                box = "signal-box-buy" if s['T'] == "BUY" else "signal-box-sell"
                st.markdown(f'<div class="{box}"><h1 style="color:white;">🚨 {s["T"]} {s["A"]}</h1><p>{s["R"]}</p></div>', unsafe_allow_html=True)
                st.link_button("OTEVŘÍT XTB", "https://xstation5.xtb.com")
        else:
            st.success("✅ Trhy jsou v rovnováze.")

        # Graf s časem a ropou
        norm = (df / df.iloc[0] - 1) * 100
        fig = go.Figure()
        fig.add_trace(go.Scatter(x=norm.index, y=norm['GOLD'], name="Zlato", line=dict(color='#FFD700', width=3)))
        fig.add_trace(go.Scatter(x=norm.index, y=norm['OIL'], name="Ropa", line=dict(color='#FFFFFF', width=2)))
        fig.add_trace(go.Scatter(x=norm.index, y=norm['USD_INDEX'], name="USD Index", line=dict(color='#0080FF', dash='dot')))
        
        fig.update_xaxes(type='date', tickformat="%d.%m %H:%M")
        fig.update_layout(template="plotly_dark", height=500, margin=dict(l=0,r=0,t=0,b=0), xaxis_rangeslider_visible=True)
        st.plotly_chart(fig, use_container_width=True)
except: st.info("Načítám...")

