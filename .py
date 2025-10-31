import streamlit as st
import plotly.graph_objects as go
import pandas as pd

# --- PAGE CONFIG ---
st.set_page_config(page_title="Algo Option Manipulation Simulator", layout="wide")

# --- SIDEBAR PARAMETERS ---
st.sidebar.header("⚙️ Simulation Controls")

fair_price = st.sidebar.slider("Fair Value of Option (₹)", 20, 100, 40, 1)
algo_bid = st.sidebar.slider("Initial Algo Bid (₹)", 10, fair_price, 20, 1)
algo_ask = st.sidebar.slider("Initial Algo Ask (₹)", fair_price, 120, 80, 1)
human_start = st.sidebar.slider("Human Starting Buy Price (₹)", algo_bid + 1, fair_price, 21, 1)
human_aggression = st.sidebar.slider("Human Aggression (Price Step per Trade)", 1, 5, 1)
time_steps = st.sidebar.slider("Simulation Steps", 5, 30, 15)
st.sidebar.markdown("---")
st.sidebar.markdown("💡 *If human keeps buying above fair value, Algo sells at 20% above fair and resets.*")

# --- SIMULATION LOGIC ---
trade_data = []
human_price = human_start
bid = algo_bid
ask = algo_ask
sell_trigger = round(fair_price * 1.2, 2)
algo_sold = False

for step in range(time_steps):
    trade_data.append({"Step": step, "Algo Bid": bid, "Algo Ask": ask, "Human Order": human_price})

    # Algo reacts to human order
    bid = human_price + 1

    # Human continues buying higher
    human_price += human_aggression

    # When human crosses 20% above fair value
    if human_price >= sell_trigger and not algo_sold:
        trade_data.append({"Step": step + 1, "Algo Bid": bid, "Algo Ask": sell_trigger, "Human Order": human_price})
        algo_sold = True
        st.warning(f"⚠️ Human pushed price too high! Algo sells at ₹{sell_trigger} (20% above fair). Human at loss.")
        # Reset to initial
        bid, ask = algo_bid, algo_ask
        break

# --- CONVERT TO DATAFRAME ---
df = pd.DataFrame(trade_data)

# --- DISPLAY TITLE ---
st.title("💹 Algo Option Market Simulation (Illiquid Market Example)")
st.markdown("""
This simulation shows how an **algorithmic market maker** can manipulate a **non-liquid option**:
- Starts with wide bid–ask spread.
- Follows human buyer upward.
- Sells when human trades 20% above fair value.
- Resets to original spread, leaving human at loss.
""")

# --- DISPLAY TABLE ---
st.subheader("📊 Trade Log")
st.dataframe(df, use_container_width=True)

# --- PLOTLY VISUALIZATION ---
fig = go.Figure()

fig.add_trace(go.Scatter(x=df["Step"], y=df["Algo Bid"], mode="lines+markers", name="Algo Bid", line=dict(color="green")))
fig.add_trace(go.Scatter(x=df["Step"], y=df["Algo Ask"], mode="lines+markers", name="Algo Ask", line=dict(color="red")))
fig.add_trace(go.Scatter(x=df["Step"], y=df["Human Order"], mode="lines+markers", name="Human Order", line=dict(color="orange", dash="dot")))
fig.add_hline(y=fair_price, line=dict(color="blue", dash="dot"), annotation_text="Fair Value", annotation_position="top left")
fig.add_hline(y=sell_trigger, line=dict(color="purple", dash="dot"), annotation_text="20% Above Fair", annotation_position="top left")

fig.update_layout(
    title="Algo vs Human — Illiquid Option Simulation",
    xaxis_title="Step",
    yaxis_title="Price (₹)",
    template="plotly_white",
    legend=dict(orientation="h", y=-0.2)
)

st.plotly_chart(fig, use_container_width=True)

# --- FOOTER ---
st.markdown("---")
st.caption("🧠 Educational simulation — shows how algos exploit low-liquidity option markets. Created with Streamlit + Plotly.")
