"""
app.py — UPI Pulse Analytics Dashboard
=======================================
Streamlit dashboard with six institution-specific views.
Run: python -m streamlit run app.py
"""

import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
import sys, os

sys.path.insert(0, os.path.dirname(__file__))
from generate_data import get_or_generate

# ── Page config ────────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="UPI Pulse",
    page_icon="◈",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ── Palette & constants ────────────────────────────────────────────────────────
C = {
    "bg":      "#F5F7FA",
    "surface": "#FFFFFF",
    "border":  "#E3E8F0",
    "text":    "#111827",
    "muted":   "#64748B",
    "blue":    "#2563EB",
    "sky":     "#0EA5E9",
    "green":   "#10B981",
    "amber":   "#F59E0B",
    "red":     "#EF4444",
    "purple":  "#7C3AED",
    "rose":    "#F43F5E",
    "teal":    "#14B8A6",
    "orange":  "#F97316",
    "indigo":  "#4F46E5",
}

CAT10 = [C["blue"], C["sky"], C["green"], C["amber"],
         C["red"],  C["purple"], C["rose"], C["teal"],
         C["orange"], C["indigo"]]

MONTHS = {1:"Jan",2:"Feb",3:"Mar",4:"Apr",5:"May",6:"Jun",
          7:"Jul",8:"Aug",9:"Sep",10:"Oct",11:"Nov",12:"Dec"}

DOW = ["Monday","Tuesday","Wednesday","Thursday","Friday","Saturday","Sunday"]
AGE_ORDER = ["16-18","18-22","23-25","26-40","41-55","55+"]

# ── CSS ────────────────────────────────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=IBM+Plex+Mono:wght@400;500;600&family=IBM+Plex+Sans:ital,wght@0,300;0,400;0,500;0,600;1,400&display=swap');

html, body, [class*="css"] {
    font-family: 'IBM Plex Sans', sans-serif;
    background-color: #F5F7FA;
    color: #111827;
}
/* ── Sidebar: deep navy, everything reads clearly on it ── */
[data-testid="stSidebar"] {
    background: #1E293B !important;
    border-right: 2px solid #334155 !important;
}

/* All plain text inside sidebar → light */
[data-testid="stSidebar"] p,
[data-testid="stSidebar"] span,
[data-testid="stSidebar"] div,
[data-testid="stSidebar"] label {
    color: #E2E8F0 !important;
}

/* Section headings (GLOBAL FILTERS, ADVANCED FILTERS etc.) */
[data-testid="stSidebar"] .sec {
    color: #94A3B8 !important;
    border-bottom: 1px solid #334155 !important;
}

/* The UPI Pulse logo text in sidebar */
[data-testid="stSidebar"] .logo { color: #F1F5F9 !important; }
[data-testid="stSidebar"] .logo span { color: #38BDF8 !important; }

/* Multiselect filter tags → teal/indigo on dark */
[data-testid="stSidebar"] [data-baseweb="tag"] {
    background-color: #0F4C81 !important;
    border: 1px solid #3B82F6 !important;
}
[data-testid="stSidebar"] [data-baseweb="tag"] span {
    color: #E0F2FE !important;
}

/* Multiselect dropdown input box */
[data-testid="stSidebar"] [data-baseweb="select"] > div {
    background-color: #0F172A !important;
    border-color: #334155 !important;
}

/* Radio button labels (Festival Filter options) */
[data-testid="stSidebar"] [data-testid="stRadio"] label,
[data-testid="stSidebar"] [data-testid="stRadio"] p {
    color: #F1F5F9 !important;
}

/* Slider track */
[data-testid="stSidebar"] [data-testid="stSlider"] div[role="slider"] {
    background: #3B82F6 !important;
}

/* Quick combo buttons */
[data-testid="stSidebar"] .stButton > button {
    border-color: #38BDF8 !important;
    color: #38BDF8 !important;
    background: transparent !important;
}
[data-testid="stSidebar"] .stButton > button:hover {
    background: #38BDF8 !important;
    color: #0F172A !important;
}

/* Selectbox (Institution View dropdown) */
[data-testid="stSidebar"] [data-testid="stSelectbox"] > div > div {
    background-color: #0F172A !important;
    border-color: #334155 !important;
    color: #F1F5F9 !important;
}
#MainMenu, footer, header { visibility: hidden; }
.block-container { padding: 1.4rem 2rem 2.5rem 2rem; max-width: 1480px; }

/* KPI card */
.kpi {
    background: #fff;
    border: 1.5px solid #E3E8F0;
    border-radius: 10px;
    padding: 18px 20px 16px;
    position: relative;
    overflow: hidden;
}
.kpi::after {
    content: '';
    position: absolute;
    top: 0; left: 0; right: 0; height: 3px;
    background: linear-gradient(90deg, #2563EB 0%, #0EA5E9 100%);
}
.kpi-label {
    font-family: 'IBM Plex Mono', monospace;
    font-size: 9.5px; font-weight: 500;
    letter-spacing: .13em; text-transform: uppercase;
    color: #64748B; margin-bottom: 5px;
}
.kpi-value {
    font-family: 'IBM Plex Mono', monospace;
    font-size: 24px; font-weight: 600;
    color: #111827; line-height: 1.1;
}
.kpi-sub { font-size: 11.5px; color: #94A3B8; margin-top: 3px; }

/* Insight card */
.ic {
    background: #F0F7FF;
    border: 1.5px solid #BFDBFE;
    border-left: 4px solid #2563EB;
    border-radius: 8px;
    padding: 13px 15px;
    margin-bottom: 10px;
    font-size: 13px; line-height: 1.6; color: #1E293B;
}
.ic-tag {
    font-family: 'IBM Plex Mono', monospace;
    font-size: 9px; font-weight: 600;
    letter-spacing: .12em; text-transform: uppercase;
    background: #DBEAFE; color: #1D4ED8;
    padding: 2px 7px; border-radius: 4px;
    margin-bottom: 5px; display: inline-block;
}

/* Section label */
.sec {
    font-family: 'IBM Plex Mono', monospace;
    font-size: 10px; font-weight: 500;
    letter-spacing: .14em; text-transform: uppercase;
    color: #94A3B8;
    border-bottom: 1.5px solid #E3E8F0;
    padding-bottom: 7px; margin: 22px 0 14px;
}

/* Topbar */
.topbar {
    display: flex; align-items: baseline;
    gap: 10px; margin-bottom: 22px;
}
.logo {
    font-family: 'IBM Plex Mono', monospace;
    font-size: 21px; font-weight: 600;
    color: #111827; letter-spacing: -.02em;
}
.logo span { color: #2563EB; }
.badge {
    font-family: 'IBM Plex Mono', monospace;
    font-size: 11px; color: #64748B;
    background: #F1F5F9; border: 1px solid #E3E8F0;
    padding: 2px 10px; border-radius: 20px;
}

/* Sidebar labels */
div[data-testid="stSelectbox"] label,
div[data-testid="stMultiSelect"] label,
div[data-testid="stSlider"] label,
div[data-testid="stRadio"] label {
    font-family: 'IBM Plex Mono', monospace !important;
    font-size: 9.5px !important; letter-spacing: .10em !important;
    text-transform: uppercase !important; color: #94A3B8 !important;
}
.stButton > button {
    font-family: 'IBM Plex Mono', monospace; font-size: 10.5px;
    letter-spacing: .07em; border-radius: 7px;
    border: 1.5px solid #2563EB; color: #2563EB;
    background: transparent; width: 100%; padding: 7px;
    margin-bottom: 4px;
}
.stButton > button:hover { background: #2563EB; color: #fff; }

div[data-testid="stSidebar"] .sec {
    font-size: 9px; margin: 14px 0 8px;
}

/* Chart containers — explicit white so labels never clash */
[data-testid="stPlotlyChart"] {
    background: #FFFFFF !important;
    border: 1.5px solid #E3E8F0;
    border-radius: 10px;
    padding: 4px;
}
</style>
""", unsafe_allow_html=True)


# ── Data ───────────────────────────────────────────────────────────────────────
@st.cache_data(show_spinner="Building dataset...")
def load():
    return get_or_generate()

df_full = load()


# ── Chart helper ───────────────────────────────────────────────────────────────
def fmt(fig, title="", h=360, xl="", yl="", legend=True):
    # Explicit white backgrounds so charts never clash with dark browser themes
    fig.update_layout(
        title=dict(text=title, font=dict(family="IBM Plex Sans", size=13,
                   color="#111827"), x=0, xanchor="left"),
        height=h,
        paper_bgcolor="#FFFFFF",
        plot_bgcolor="#FFFFFF",
        font=dict(family="IBM Plex Sans", size=11, color="#374151"),
        margin=dict(l=8, r=8, t=44, b=8),
        legend=dict(
            bgcolor="#FFFFFF",
            bordercolor="#E3E8F0",
            borderwidth=1,
            font=dict(size=10, color="#374151"),
            orientation="h",
            yanchor="bottom", y=1.02, xanchor="right", x=1,
        ) if legend else dict(visible=False),
        xaxis=dict(
            title=dict(text=xl, font=dict(size=11, color="#374151")),
            gridcolor="#E5E7EB",
            linecolor="#D1D5DB",
            tickfont=dict(size=10, color="#374151"),
            zeroline=False,
            showgrid=True,
        ),
        yaxis=dict(
            title=dict(text=yl, font=dict(size=11, color="#374151")),
            gridcolor="#E5E7EB",
            linecolor="#D1D5DB",
            tickfont=dict(size=10, color="#374151"),
            zeroline=False,
            showgrid=True,
        ),
        colorway=CAT10,
    )
    return fig

def show(fig, col=None):
    cfg = {"displayModeBar": False}
    if col:
        with col: st.plotly_chart(fig, use_container_width=True, config=cfg)
    else:       st.plotly_chart(fig, use_container_width=True, config=cfg)

def sec(label):
    st.markdown(f'<div class="sec">{label}</div>', unsafe_allow_html=True)

def insight(tag, html):
    st.markdown(f'<div class="ic"><span class="ic-tag">{tag}</span><br>{html}</div>',
                unsafe_allow_html=True)

def kpi(col, label, val, sub=""):
    col.markdown(f'<div class="kpi"><div class="kpi-label">{label}</div>'
                 f'<div class="kpi-value">{val}</div>'
                 f'<div class="kpi-sub">{sub}</div></div>', unsafe_allow_html=True)


# ── Sidebar ────────────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown('<div class="logo" style="padding:8px 0 20px">UPI <span>Pulse</span></div>',
                unsafe_allow_html=True)

    inst = st.selectbox("Institution View", [
        "Bank",
        "Fintech / UPI App",
        "Government / RBI",
        "Retail / Merchant",
        "Food Delivery Platform",
        "Urban Researcher",
    ])

    st.markdown('<div class="sec">Global Filters</div>', unsafe_allow_html=True)

    age_sel  = st.multiselect("Age Group",
                               AGE_ORDER, default=AGE_ORDER)
    tier_sel = st.multiselect("City Tier",
                               ["metro","tier2","tier3","rural"],
                               default=["metro","tier2","tier3","rural"])
    inc_sel  = st.multiselect("Income Group",
                               ["low","middle","high"],
                               default=["low","middle","high"])
    typ_sel  = st.multiselect("Transaction Type",
                               ["P2P","Merchant"], default=["P2P","Merchant"])
    mon_rng  = st.slider("Month Range", 1, 12, (1, 12))

    st.markdown('<div class="sec">Advanced Filters</div>', unsafe_allow_html=True)
    dev_sel  = st.multiselect("Device Type",
                               df_full["device_type"].unique().tolist(),
                               default=df_full["device_type"].unique().tolist())
    app_sel  = st.multiselect("App Used",
                               df_full["app_used"].unique().tolist(),
                               default=df_full["app_used"].unique().tolist())
    fest_sel = st.radio("Festival Filter", ["All","Festival Only","Non-Festival"],
                        horizontal=True,
                        help="Filter by Indian festival dates (Diwali, Holi, Eid, Navratri etc.)")

    st.markdown('<div class="sec">Quick Combos</div>', unsafe_allow_html=True)
    if st.button("Late-Night Metro Youth"):
        age_sel  = ["18-22","23-25"]
        tier_sel = ["metro"]
    if st.button("Rural Low-Income P2P"):
        tier_sel = ["rural"]
        inc_sel  = ["low"]
        typ_sel  = ["P2P"]
    if st.button("Festival Season All"):
        fest_sel = "Festival Only"


# ── Apply filters ──────────────────────────────────────────────────────────────
df = df_full.copy()
if age_sel:  df = df[df["age_group"].isin(age_sel)]
if tier_sel: df = df[df["city_tier"].isin(tier_sel)]
if inc_sel:  df = df[df["income_group"].isin(inc_sel)]
if typ_sel:  df = df[df["transaction_type"].isin(typ_sel)]
if dev_sel:  df = df[df["device_type"].isin(dev_sel)]
if app_sel:  df = df[df["app_used"].isin(app_sel)]
df = df[(df["month"] >= mon_rng[0]) & (df["month"] <= mon_rng[1])]
if fest_sel == "Festival Only":  df = df[df["festival_period_flag"] == 1]
elif fest_sel == "Non-Festival": df = df[df["festival_period_flag"] == 0]


# ── Top bar ────────────────────────────────────────────────────────────────────
st.markdown(f"""
<div class="topbar">
  <span class="logo">UPI <span>Pulse</span></span>
  <span class="badge">{inst}</span>
  <span style="font-size:11px;color:#94A3B8;">{len(df):,} transactions in view</span>
</div>""", unsafe_allow_html=True)


# ── Universal KPIs ─────────────────────────────────────────────────────────────
k = st.columns(6)
kpi(k[0], "Total Transactions",  f"{len(df):,}",                  "filtered view")
kpi(k[1], "Total Value",          f"₹{df['transaction_amount'].sum()/1e7:.2f} Cr", "aggregate")
kpi(k[2], "Avg Transaction",      f"₹{df['transaction_amount'].mean():,.0f}",      "per transaction")
kpi(k[3], "Cashback Dispensed",   f"₹{df['cashback_applied'].sum()/1e5:.1f} L",   "merchant only")
kpi(k[4], "Merchant Share",       f"{(df['transaction_type']=='Merchant').mean()*100:.1f}%", "of transactions")
kpi(k[5], "Late-Night Activity",  f"{df['late_night_flag'].mean()*100:.1f}%",      "11 PM – 4 AM")
st.markdown("<br>", unsafe_allow_html=True)


# ══════════════════════════════════════════════════════════════════════════════
# INSTITUTION VIEWS
# ══════════════════════════════════════════════════════════════════════════════

# ── BANK ──────────────────────────────────────────────────────────────────────
if inst == "Bank":

    sec("Automated Insights")
    ln = df[df["late_night_flag"]==1]["age_group"].value_counts(normalize=True)
    top_ag = ln.index[0] if len(ln) else "18-22"
    insight("Behavioural Risk",
            f"<b>{ln.get(top_ag,0)*100:.0f}%</b> of late-night transactions originate "
            f"from the <b>{top_ag}</b> age group — an unsupervised spending cluster "
            f"that warrants closer monitoring for overdraft and fraud exposure.")

    peak_m = MONTHS.get(df.groupby("month")["transaction_amount"].sum().idxmax(),"Oct")
    insight("Seasonality",
            f"Transaction value peaks in <b>{peak_m}</b> driven by festival-season "
            f"spending. Banks should pre-position liquidity and manage overdraft "
            f"limits proactively during this window.")

    eom = df[df["day_of_month"]>=25]["transaction_amount"].mean()
    bom = df[df["day_of_month"]<=5]["transaction_amount"].mean()
    insight("Monthly Cycle",
            f"Average transaction value is <b>₹{bom:,.0f}</b> in the first 5 days "
            f"(rent & bills) vs <b>₹{eom:,.0f}</b> in the last week of the month "
            f"— a <b>{((bom/eom)-1)*100:.0f}%</b> drop signalling end-of-month "
            f"balance pressure across the customer base.")

    sec("Volume & Monthly Cycle")
    c1, c2 = st.columns(2)

    mon = df.groupby("month").agg(
            txns=("transaction_id","count"),
            val=("transaction_amount","sum")).reset_index()
    mon["Month"] = mon["month"].map(MONTHS)
    fig = go.Figure()
    fig.add_trace(go.Scatter(x=mon["Month"], y=mon["txns"], name="Transaction Count",
                              mode="lines+markers",
                              line=dict(color=C["blue"], width=2.5), marker=dict(size=6)))
    fig.add_trace(go.Scatter(x=mon["Month"], y=mon["val"]/1e6, name="Value (₹ Lakhs)",
                              mode="lines+markers", yaxis="y2",
                              line=dict(color=C["green"], width=2.5, dash="dot"),
                              marker=dict(size=6)))
    fig.update_layout(yaxis2=dict(overlaying="y", side="right",
                                   title="Value (₹ Lakhs)",
                                   title_font=dict(size=11, color="#374151"),
                                   tickfont=dict(size=10, color="#374151"),
                                   gridcolor="rgba(0,0,0,0)", zeroline=False))
    fmt(fig, "Monthly Transaction Volume & Aggregate Value",
        xl="Month", yl="Number of Transactions")
    show(fig, c1)

    dom = df.groupby("day_of_month")["transaction_amount"].mean().reset_index()
    fig2 = go.Figure(go.Bar(x=dom["day_of_month"], y=dom["transaction_amount"],
                             marker_color=C["blue"], marker_line_width=0, opacity=0.85))
    fmt(fig2, "Average Transaction Value by Day of Month (Monthly Spending Cycle)",
        xl="Day of Month", yl="Average Transaction Amount (₹)", legend=False)
    show(fig2, c2)

    sec("Demographic Breakdown")
    c3, c4, c5 = st.columns(3)

    age_avg = df.groupby("age_group")["transaction_amount"].mean().reindex(AGE_ORDER).reset_index()
    fig3 = px.bar(age_avg, x="age_group", y="transaction_amount",
                   color="age_group", color_discrete_sequence=CAT10,
                   labels={"age_group":"Age Group","transaction_amount":"Avg Amount (₹)"})
    fig3.update_traces(showlegend=False)
    fmt(fig3, "Average Transaction Value by Age Group",
        xl="Age Group", yl="Average Transaction Amount (₹)", legend=False)
    show(fig3, c3)

    pt = df["transaction_type"].value_counts().reset_index()
    pt.columns = ["Type","Count"]
    fig4 = px.pie(pt, values="Count", names="Type",
                   color_discrete_sequence=[C["blue"], C["green"]], hole=0.52)
    fig4.update_traces(textposition="outside", textinfo="percent+label")
    fmt(fig4, "Payment Type Distribution — P2P vs Merchant", legend=False)
    show(fig4, c4)

    inc_avg = df.groupby("income_group")["transaction_amount"].mean().reset_index()
    fig5 = px.bar(inc_avg, x="income_group", y="transaction_amount",
                   color="income_group", color_discrete_sequence=CAT10,
                   labels={"income_group":"Income Group","transaction_amount":"Avg Amount (₹)"})
    fig5.update_traces(showlegend=False)
    fmt(fig5, "Average Transaction Value by Income Group",
        xl="Income Group", yl="Average Transaction Amount (₹)", legend=False)
    show(fig5, c5)

    sec("Activity Heatmap & Risk Scatter")
    c6, c7 = st.columns([1.45, 1])

    heat = df.groupby(["day_of_week","hour"])["transaction_id"].count().reset_index()
    hp   = heat.pivot(index="day_of_week", columns="hour",
                       values="transaction_id").reindex(DOW).fillna(0)
    fig6 = go.Figure(go.Heatmap(
        z=hp.values,
        x=[f"{h:02d}:00" for h in hp.columns],
        y=hp.index.tolist(),
        colorscale=[[0,"#EFF6FF"],[0.5,"#3B82F6"],[1,"#1E3A8A"]],
        showscale=True,
        colorbar=dict(title=dict(text="Transactions", side="right"),
                      thickness=12, tickfont=dict(size=9, color="#374151"))
    ))
    fmt(fig6, "Transaction Activity Heatmap — Hour of Day × Day of Week",
        xl="Hour of Day", yl="Day of Week", legend=False)
    show(fig6, c6)

    hv = df[df["transaction_amount"] > df["transaction_amount"].quantile(0.90)]
    hv = hv.sample(min(2500, len(hv)), random_state=1)
    fig7 = px.scatter(hv, x="hour", y="transaction_amount", color="age_group",
                       opacity=0.55, color_discrete_sequence=CAT10,
                       labels={"hour":"Hour of Day",
                               "transaction_amount":"Transaction Amount (₹)",
                               "age_group":"Age Group"})
    fmt(fig7, "High-Value Transactions — Top 10% (Risk Scatter)",
        xl="Hour of Day", yl="Transaction Amount (₹)")
    show(fig7, c7)


# ── FINTECH ────────────────────────────────────────────────────────────────────
elif inst == "Fintech / UPI App":

    sec("Automated Insights")
    top_app       = df["app_used"].value_counts().index[0]
    top_app_share = df["app_used"].value_counts(normalize=True).iloc[0]*100
    insight("Market Share",
            f"<b>{top_app}</b> leads with <b>{top_app_share:.1f}%</b> of transactions "
            f"in the current filter. Metro users aged 18–25 disproportionately drive "
            f"this dominance — a demographic segment with strong app-switching risk.")

    cb_y = df[df["cashback_applied"]>0]["transaction_amount"].mean()
    cb_n = df[df["cashback_applied"]==0]["transaction_amount"].mean()
    if cb_n > 0:
        lift = (cb_y/cb_n - 1)*100
        insight("Cashback Lift",
                f"Cashback-eligible transactions average <b>₹{cb_y:,.0f}</b> vs "
                f"<b>₹{cb_n:,.0f}</b> without — a <b>{lift:.1f}%</b> value lift, "
                f"confirming that cashback promotions attract higher-basket behaviour.")

    ln_share = df[df["late_night_flag"]==1]["app_used"].value_counts(normalize=True)
    if len(ln_share):
        insight("Night-Time Dominance",
                f"<b>{ln_share.index[0]}</b> captures <b>{ln_share.iloc[0]*100:.0f}%</b> "
                f"of all late-night transactions — a critical engagement window for "
                f"food delivery and cab integrations.")

    sec("Engagement & App Metrics")
    c1, c2 = st.columns(2)

    heat2 = df.groupby(["age_group","hour"])["transaction_id"].count().reset_index()
    hp2   = heat2.pivot(index="age_group", columns="hour",
                         values="transaction_id").reindex(AGE_ORDER).fillna(0)
    fig1 = go.Figure(go.Heatmap(
        z=hp2.values,
        x=[f"{h:02d}:00" for h in range(24)],
        y=hp2.index.tolist(),
        colorscale=[[0,"#F0FDF4"],[0.5,"#10B981"],[1,"#064E3B"]],
        showscale=True,
        colorbar=dict(title=dict(text="Transactions", side="right"),
                      thickness=12, tickfont=dict(size=9, color="#374151"))
    ))
    fmt(fig1, "Active Transactions by Hour of Day × Age Group",
        xl="Hour of Day", yl="Age Group", legend=False)
    show(fig1, c1)

    apps = df["app_used"].value_counts().reset_index()
    apps.columns = ["App","Transactions"]
    fig2 = px.bar(apps, x="App", y="Transactions", color="App",
                   color_discrete_sequence=CAT10,
                   labels={"App":"UPI App","Transactions":"Number of Transactions"})
    fig2.update_traces(showlegend=False)
    fmt(fig2, "Transaction Volume by UPI App",
        xl="UPI App", yl="Number of Transactions", legend=False)
    show(fig2, c2)

    sec("Product & Feature Analytics")
    c3, c4, c5 = st.columns(3)

    cat = df["merchant_category"].value_counts().reset_index()
    cat.columns = ["Category","Count"]
    fig3 = px.pie(cat, values="Count", names="Category",
                   color_discrete_sequence=CAT10, hole=0.46)
    fig3.update_traces(textposition="outside", textinfo="percent+label",
                        textfont_size=9)
    fmt(fig3, "Transaction Category Distribution", legend=False)
    show(fig3, c3)

    cb = df.groupby("month").agg(
         with_cb=("cashback_applied", lambda x:(x>0).sum()),
         no_cb  =("cashback_applied", lambda x:(x==0).sum())).reset_index()
    cb["Month"] = cb["month"].map(MONTHS)
    figcb = go.Figure()
    figcb.add_trace(go.Bar(x=cb["Month"], y=cb["with_cb"],   name="With Cashback",    marker_color=C["green"]))
    figcb.add_trace(go.Bar(x=cb["Month"], y=cb["no_cb"],     name="Without Cashback", marker_color="#E2E8F0"))
    figcb.update_layout(barmode="stack")
    fmt(figcb, "Cashback vs Non-Cashback Transactions by Month",
        xl="Month", yl="Number of Transactions")
    show(figcb, c4)

    dev = df["device_type"].value_counts().reset_index()
    dev.columns = ["Device","Count"]
    fig5 = px.bar(dev, x="Device", y="Count", color="Device",
                   color_discrete_sequence=CAT10,
                   labels={"Device":"Device Type","Count":"Number of Transactions"})
    fig5.update_traces(showlegend=False)
    fmt(fig5, "Transactions by Device Type",
        xl="Device Type", yl="Number of Transactions", legend=False)
    show(fig5, c5)

    sec("Night Economy & App Preference by Age")
    c6, c7 = st.columns(2)

    ln_app = df[df["late_night_flag"]==1]["app_used"].value_counts().reset_index()
    ln_app.columns = ["App","Late-Night Transactions"]
    fig6 = px.bar(ln_app, x="App", y="Late-Night Transactions", color="App",
                   color_discrete_sequence=CAT10,
                   labels={"App":"UPI App","Late-Night Transactions":"Late-Night Transactions (11 PM–4 AM)"})
    fig6.update_traces(showlegend=False)
    fmt(fig6, "Late-Night Transaction Volume by UPI App (11 PM – 4 AM)",
        xl="UPI App", yl="Late-Night Transactions", legend=False)
    show(fig6, c6)

    aa = df.groupby(["age_group","app_used"])["transaction_id"].count().reset_index()
    aa.columns = ["Age Group","App","Transactions"]
    fig7 = px.bar(aa, x="Age Group", y="Transactions", color="App",
                   barmode="stack", color_discrete_sequence=CAT10,
                   category_orders={"Age Group": AGE_ORDER},
                   labels={"Age Group":"Age Group","Transactions":"Number of Transactions","App":"App"})
    fmt(fig7, "App Preference by Age Group (Stacked)",
        xl="Age Group", yl="Number of Transactions")
    show(fig7, c7)


# ── GOVERNMENT / RBI ──────────────────────────────────────────────────────────
elif inst == "Government / RBI":

    sec("Automated Insights")
    rp2p = df[df["city_tier"]=="rural"]["transaction_type"].value_counts(normalize=True).get("P2P",0)*100
    mm   = df[df["city_tier"]=="metro"]["transaction_type"].value_counts(normalize=True).get("Merchant",0)*100
    insight("Financial Inclusion Gap",
            f"Rural users conduct <b>{rp2p:.0f}%</b> of transactions as P2P transfers "
            f"vs only <b>{100-mm:.0f}%</b> in metros — indicating limited merchant "
            f"QR infrastructure in rural areas that policy intervention could address.")

    low_rural = df[(df["city_tier"].isin(["rural","tier3"]))&(df["income_group"]=="low")]
    insight("Grassroots Penetration",
            f"<b>{len(low_rural):,}</b> transactions recorded from low-income users "
            f"in Tier-3 & rural areas (avg ₹{low_rural['transaction_amount'].mean():.0f}). "
            f"While volume is growing, average values remain low — suggesting usage "
            f"is replacing cash for micro-payments, not yet reaching larger commerce.")

    sec("Regional Adoption")
    c1, c2 = st.columns(2)

    ts = df.groupby("city_tier").agg(
            P2P_Share=("transaction_type", lambda x:(x=="P2P").mean()*100),
            Merchant_Share=("transaction_type", lambda x:(x=="Merchant").mean()*100),
            Avg_Value=("transaction_amount","mean"),
            Transactions=("transaction_id","count")).reset_index()

    fig1 = px.bar(ts, x="city_tier",
                   y=["P2P_Share","Merchant_Share"],
                   barmode="group", color_discrete_sequence=[C["blue"], C["green"]],
                   labels={"city_tier":"City Tier","value":"Share of Transactions (%)","variable":"Payment Type"})
    fmt(fig1, "P2P vs Merchant Payment Share by City Tier",
        xl="City Tier", yl="Share of Transactions (%)")
    show(fig1, c1)

    fig2 = px.bar(ts, x="city_tier", y="Avg_Value",
                   color="city_tier", color_discrete_sequence=CAT10,
                   labels={"city_tier":"City Tier","Avg_Value":"Average Transaction Amount (₹)"})
    fig2.update_traces(showlegend=False)
    fmt(fig2, "Average Transaction Value by City Tier",
        xl="City Tier", yl="Average Transaction Amount (₹)", legend=False)
    show(fig2, c2)

    sec("Sector Digitisation & Growth")
    c3, c4 = st.columns(2)

    ct = df.groupby(["city_tier","merchant_category"])["transaction_id"].count().reset_index()
    ct.columns = ["City Tier","Category","Transactions"]
    fig3 = px.bar(ct, x="City Tier", y="Transactions", color="Category",
                   barmode="stack", color_discrete_sequence=CAT10,
                   labels={"City Tier":"City Tier","Transactions":"Number of Transactions","Category":"Category"})
    fmt(fig3, "Transaction Category Mix by City Tier (Sector Digitisation)",
        xl="City Tier", yl="Number of Transactions")
    show(fig3, c3)

    mt = df.groupby(["month","city_tier"])["transaction_id"].count().reset_index()
    mt.columns = ["Month No","City Tier","Transactions"]
    mt["Month"] = mt["Month No"].map(MONTHS)
    fig4 = px.line(mt, x="Month", y="Transactions", color="City Tier",
                    markers=True, color_discrete_sequence=CAT10,
                    labels={"Month":"Month","Transactions":"Number of Transactions","City Tier":"City Tier"})
    fmt(fig4, "Monthly UPI Growth Trajectory by City Tier",
        xl="Month", yl="Number of Transactions")
    show(fig4, c4)

    sec("Financial Inclusion Dimensions")
    c5, c6 = st.columns(2)

    it = df.groupby(["city_tier","income_group"])["transaction_id"].count().reset_index()
    it.columns = ["City Tier","Income Group","Transactions"]
    fig5 = px.bar(it, x="City Tier", y="Transactions",
                   color="Income Group", barmode="group",
                   color_discrete_sequence=CAT10,
                   labels={"City Tier":"City Tier","Transactions":"Number of Transactions","Income Group":"Income Group"})
    fmt(fig5, "Transaction Volume by Income Group Across City Tiers",
        xl="City Tier", yl="Number of Transactions")
    show(fig5, c5)

    lt = df.groupby(["city_tier","digital_literacy"])["transaction_id"].count().reset_index()
    lp = lt.pivot(index="city_tier", columns="digital_literacy",
                   values="transaction_id").fillna(0)
    fig6 = go.Figure(go.Heatmap(
        z=lp.values, x=lp.columns.tolist(), y=lp.index.tolist(),
        colorscale=[[0,"#FEF9C3"],[0.5,"#F59E0B"],[1,"#78350F"]],
        showscale=True,
        colorbar=dict(title=dict(text="Transactions", side="right"),
                      thickness=12, tickfont=dict(size=9, color="#374151")),
        text=lp.values.astype(int), texttemplate="%{text}"
    ))
    fmt(fig6, "Digital Literacy Distribution by City Tier",
        xl="Digital Literacy Level", yl="City Tier", legend=False)
    show(fig6, c6)


# ── RETAIL / MERCHANT ─────────────────────────────────────────────────────────
elif inst == "Retail / Merchant":
    md = df[df["transaction_type"]=="Merchant"].copy()

    sec("Automated Insights")
    ph = md.groupby("hour")["transaction_id"].count().idxmax()
    insight("Peak Trading Hour",
            f"Merchant transactions peak at <b>{ph:02d}:00</b>. Businesses should "
            f"ensure checkout infrastructure and staff availability are at maximum "
            f"capacity during this window to minimise payment friction.")

    rp = (md.groupby("user_id")["transaction_id"].count() >= 3).mean()*100
    insight("Repeat Customer Signal",
            f"<b>{rp:.0f}%</b> of users completed 3 or more merchant transactions "
            f"in the selected period — indicating a solid cohort of repeat-payment "
            f"customers whose habits can be leveraged for loyalty programmes.")

    top_cat = md["merchant_category"].value_counts().index[0]
    insight("Leading Category",
            f"<b>{top_cat}</b> is the highest-volume merchant category. Targeted "
            f"promotions and QR placement strategies in this category could yield "
            f"the highest return on merchant acquisition spend.")

    sec("Sales Timing")
    c1, c2 = st.columns(2)

    hm = md.groupby(["day_of_week","hour"])["transaction_id"].count().reset_index()
    hp = hm.pivot(index="day_of_week", columns="hour",
                   values="transaction_id").reindex(DOW).fillna(0)
    fig1 = go.Figure(go.Heatmap(
        z=hp.values, x=[f"{h:02d}:00" for h in hp.columns],
        y=hp.index.tolist(),
        colorscale=[[0,"#FFF7ED"],[0.5,"#F97316"],[1,"#7C2D12"]],
        showscale=True,
        colorbar=dict(title=dict(text="Transactions", side="right"),
                      thickness=12, tickfont=dict(size=9, color="#374151"))
    ))
    fmt(fig1, "Merchant Transaction Heatmap — Hour of Day × Day of Week",
        xl="Hour of Day", yl="Day of Week", legend=False)
    show(fig1, c1)

    dw = md.groupby("day_of_week")["transaction_amount"].sum().reindex(DOW).reset_index()
    fig2 = px.bar(dw, x="day_of_week", y="transaction_amount",
                   color="day_of_week", color_discrete_sequence=CAT10,
                   labels={"day_of_week":"Day of Week","transaction_amount":"Total Sales (₹)"})
    fig2.update_traces(showlegend=False)
    fmt(fig2, "Total Merchant Sales by Day of Week",
        xl="Day of Week", yl="Total Sales (₹)", legend=False)
    show(fig2, c2)

    sec("Customer Demographics & Basket Size")
    c3, c4, c5 = st.columns(3)

    ac = md["age_group"].value_counts().reindex(AGE_ORDER).reset_index()
    ac.columns = ["Age Group","Transactions"]
    fig3 = px.bar(ac, x="Age Group", y="Transactions",
                   color="Age Group", color_discrete_sequence=CAT10,
                   labels={"Age Group":"Age Group","Transactions":"Number of Transactions"})
    fig3.update_traces(showlegend=False)
    fmt(fig3, "Customer Age Distribution — Merchant Payments",
        xl="Age Group", yl="Number of Transactions", legend=False)
    show(fig3, c3)

    samp = md["transaction_amount"].sample(min(8000, len(md)), random_state=42)
    fig4 = go.Figure(go.Histogram(x=samp, nbinsx=45,
                                    marker_color=C["orange"],
                                    marker_line_width=0, opacity=0.85))
    fmt(fig4, "Basket Size Distribution — Transaction Amount Histogram",
        xl="Transaction Amount (₹)", yl="Frequency", legend=False)
    show(fig4, c4)

    cats = md["merchant_category"].value_counts().reset_index()
    cats.columns = ["Category","Transactions"]
    fig5 = px.bar(cats.head(10), x="Transactions", y="Category",
                   orientation="h", color="Category",
                   color_discrete_sequence=CAT10,
                   labels={"Transactions":"Number of Transactions","Category":"Merchant Category"})
    fig5.update_traces(showlegend=False)
    fmt(fig5, "Top Merchant Categories by Volume",
        xl="Number of Transactions", yl="Merchant Category", legend=False, h=380)
    show(fig5, c5)

    sec("Festival vs Regular Period Sales")
    c6, _ = st.columns([1.6, 1])
    fm = md.groupby(["month","festival_period_flag"])["transaction_amount"].sum().reset_index()
    fm["Month"]   = fm["month"].map(MONTHS)
    fm["Period"]  = fm["festival_period_flag"].map({0:"Regular",1:"Festival"})
    fig6 = px.bar(fm, x="Month", y="transaction_amount", color="Period",
                   barmode="stack",
                   color_discrete_sequence=[C["blue"], C["amber"]],
                   labels={"Month":"Month","transaction_amount":"Total Sales (₹)","Period":"Period"})
    fmt(fig6, "Monthly Merchant Sales — Festival vs Regular Periods",
        xl="Month", yl="Total Sales (₹)")
    show(fig6, c6)


# ── FOOD DELIVERY ─────────────────────────────────────────────────────────────
elif inst == "Food Delivery Platform":
    fd = df[df["merchant_category"].isin(["Food Delivery","Restaurant"])].copy()

    sec("Automated Insights")
    lna = fd[fd["late_night_flag"]==1]["age_group"].value_counts(normalize=True)
    top_ln = lna.index[0] if len(lna) else "18-22"
    insight("Late-Night Demand Hotspot",
            f"<b>{lna.get(top_ln,0)*100:.0f}%</b> of late-night food orders come from "
            f"the <b>{top_ln}</b> age group. Platforms should concentrate driver supply "
            f"near student hostels and shared apartments in metro areas from 11 PM–2 AM.")

    wkend = fd[fd["day_of_week"].isin(["Saturday","Sunday"])]["transaction_amount"].sum()
    wkday_avg = fd[~fd["day_of_week"].isin(["Saturday","Sunday"])]["transaction_amount"].sum()/5
    insight("Weekend Surge",
            f"Weekend food spend totals <b>₹{wkend/1e6:.1f} L</b> across both days "
            f"vs a <b>₹{wkday_avg/1e6:.1f} L</b> average per weekday — a clear "
            f"weekend demand surge requiring higher driver capacity on Fri/Sat nights.")

    top_city = fd.groupby("city")["transaction_id"].count().idxmax()
    insight("Top Demand City",
            f"<b>{top_city}</b> generates the highest food order volume in the "
            f"selected filters. Hyper-local restaurant partnerships and delivery "
            f"radius expansion here would capture outsized incremental revenue.")

    sec("Order Timing & Demand Patterns")
    c1, c2 = st.columns(2)

    hf = fd.groupby(["day_of_week","hour"])["transaction_id"].count().reset_index()
    hp = hf.pivot(index="day_of_week", columns="hour",
                   values="transaction_id").reindex(DOW).fillna(0)
    fig1 = go.Figure(go.Heatmap(
        z=hp.values, x=[f"{h:02d}:00" for h in range(24)],
        y=hp.index.tolist(),
        colorscale=[[0,"#FFF1F2"],[0.5,"#F43F5E"],[1,"#881337"]],
        showscale=True,
        colorbar=dict(title=dict(text="Orders", side="right"),
                      thickness=12, tickfont=dict(size=9, color="#374151"))
    ))
    fmt(fig1, "Food Order Heatmap — Hour of Day × Day of Week",
        xl="Hour of Day", yl="Day of Week", legend=False)
    show(fig1, c1)

    fd["Day Type"] = fd["day_of_week"].apply(
        lambda x: "Weekend" if x in ("Saturday","Sunday") else "Weekday")
    wk = fd.groupby(["hour","Day Type"])["transaction_id"].count().reset_index()
    fig2 = px.line(wk, x="hour", y="transaction_id", color="Day Type",
                    markers=True,
                    color_discrete_sequence=[C["rose"], C["blue"]],
                    labels={"hour":"Hour of Day","transaction_id":"Number of Orders","Day Type":"Day Type"})
    fmt(fig2, "Food Orders — Weekday vs Weekend Hourly Trend",
        xl="Hour of Day", yl="Number of Orders")
    show(fig2, c2)

    sec("Demographics & City Demand")
    c3, c4, c5 = st.columns(3)

    lnb = fd[fd["late_night_flag"]==1].groupby("age_group")["transaction_id"].count().reindex(AGE_ORDER).reset_index()
    lnb.columns = ["Age Group","Late-Night Orders"]
    fig3 = px.bar(lnb, x="Age Group", y="Late-Night Orders",
                   color="Age Group", color_discrete_sequence=CAT10,
                   labels={"Age Group":"Age Group","Late-Night Orders":"Late-Night Orders (11 PM – 4 AM)"})
    fig3.update_traces(showlegend=False)
    fmt(fig3, "Late-Night Food Orders by Age Group",
        xl="Age Group", yl="Late-Night Orders (11 PM – 4 AM)", legend=False)
    show(fig3, c3)

    city_d = fd.groupby("city")["transaction_id"].count().sort_values(ascending=False).head(15).reset_index()
    city_d.columns = ["City","Orders"]
    fig4 = px.bar(city_d, x="Orders", y="City", orientation="h",
                   color="City", color_discrete_sequence=CAT10,
                   labels={"Orders":"Number of Orders","City":"City"})
    fig4.update_traces(showlegend=False)
    fmt(fig4, "Top 15 Cities by Food Order Volume",
        xl="Number of Orders", yl="City", legend=False, h=420)
    show(fig4, c4)

    fm = fd.groupby(["month","festival_period_flag"])["transaction_amount"].sum().reset_index()
    fm["Month"]  = fm["month"].map(MONTHS)
    fm["Period"] = fm["festival_period_flag"].map({0:"Regular",1:"Festival"})
    fig5 = px.bar(fm, x="Month", y="transaction_amount", color="Period",
                   barmode="stack",
                   color_discrete_sequence=[C["blue"], C["amber"]],
                   labels={"Month":"Month","transaction_amount":"Total Order Value (₹)","Period":"Period"})
    fmt(fig5, "Monthly Food Spend — Festival vs Regular",
        xl="Month", yl="Total Order Value (₹)")
    show(fig5, c5)


# ── URBAN RESEARCHER ──────────────────────────────────────────────────────────
elif inst == "Urban Researcher":

    sec("Automated Insights")
    ys = df[df["age_group"].isin(["18-22","23-25"])]["transaction_id"].count()/len(df)*100
    insight("Youth-Led Digital Commerce",
            f"Users aged 18–25 account for <b>{ys:.1f}%</b> of all transactions — "
            f"significantly above their population share. This cohort is the primary "
            f"engine of UPI growth and a leading indicator of digital commerce expansion.")

    nm = df[(df["city_tier"]=="metro")&(df["late_night_flag"]==1)]["transaction_id"].count()
    nr = df[(df["city_tier"]=="rural")&(df["late_night_flag"]==1)]["transaction_id"].count()
    insight("Night Economy Concentration",
            f"Metro areas log <b>{nm:,}</b> late-night transactions vs <b>{nr:,}</b> "
            f"in rural areas — a <b>{nm//max(nr,1)}x</b> differential, confirming that "
            f"the digital night economy is heavily concentrated in urban cores.")

    hostel_ln = df[df["living_environment"]=="hostel"]["late_night_flag"].mean()*100
    insight("Hostel Cluster Behaviour",
            f"Users in hostel/PG living environments show a <b>{hostel_ln:.0f}%</b> "
            f"late-night transaction rate — the highest of any living environment — "
            f"underlining hostels as spatial anchors for night-time digital commerce.")

    sec("City Tier Comparison")
    c1, c2 = st.columns(2)

    tf = df.groupby("city_tier").agg(
            Avg_Value=("transaction_amount","mean"),
            Transactions=("transaction_id","count")).reset_index()
    fig1 = px.scatter(tf, x="city_tier", y="Avg_Value", size="Transactions",
                       color="city_tier", color_discrete_sequence=CAT10,
                       labels={"city_tier":"City Tier",
                               "Avg_Value":"Average Transaction Value (₹)",
                               "Transactions":"Total Transactions"})
    fmt(fig1, "City Tier — Avg Value vs Volume (Bubble = Transaction Count)",
        xl="City Tier", yl="Average Transaction Value (₹)")
    show(fig1, c1)

    ym = df[df["age_group"].isin(["18-22","23-25"])].groupby("month")["transaction_amount"].sum().reset_index()
    am = df.groupby("month")["transaction_amount"].sum().reset_index()
    ym = ym.merge(am, on="month", suffixes=("_y","_a"))
    ym["Youth Share (%)"] = ym["transaction_amount_y"]/ym["transaction_amount_a"]*100
    ym["Month"] = ym["month"].map(MONTHS)
    fig2 = px.line(ym, x="Month", y="Youth Share (%)", markers=True,
                    color_discrete_sequence=[C["purple"]],
                    labels={"Month":"Month","Youth Share (%)":"Youth Share of Total Spend (%)"})
    fig2.update_traces(line=dict(width=2.5), marker=dict(size=7))
    fmt(fig2, "Youth (18–25) Share of Monthly Transaction Value",
        xl="Month", yl="Youth Share of Total Spend (%)", legend=False)
    show(fig2, c2)

    sec("Night Economy & Living Environment")
    c3, c4 = st.columns(2)

    night = df[df["hour"].isin(list(range(21,24))+list(range(0,5)))]
    nt    = night.groupby(["city_tier","hour"])["transaction_id"].count().reset_index()
    fig3  = px.line(nt, x="hour", y="transaction_id", color="city_tier",
                     markers=True, color_discrete_sequence=CAT10,
                     labels={"hour":"Hour of Day",
                             "transaction_id":"Number of Transactions",
                             "city_tier":"City Tier"})
    fmt(fig3, "Night Economy Activity (9 PM – 5 AM) by City Tier",
        xl="Hour of Day", yl="Number of Transactions")
    show(fig3, c3)

    le = df.groupby("living_environment")["late_night_flag"].mean().mul(100).reset_index()
    le.columns = ["Living Environment","Late-Night Share (%)"]
    fig4 = px.bar(le, x="Living Environment", y="Late-Night Share (%)",
                   color="Living Environment", color_discrete_sequence=CAT10,
                   labels={"Living Environment":"Living Environment",
                           "Late-Night Share (%)":"Late-Night Transaction Share (%)"})
    fig4.update_traces(showlegend=False)
    fmt(fig4, "Late-Night Activity Rate by Living Environment",
        xl="Living Environment", yl="Late-Night Transaction Share (%)", legend=False)
    show(fig4, c4)

    sec("Occupation Profile & Category Mix")
    c5, c6 = st.columns(2)

    ot = df.groupby(["city_tier","occupation"])["transaction_id"].count().reset_index()
    fig5 = px.bar(ot, x="city_tier", y="transaction_id",
                   color="occupation", barmode="stack",
                   color_discrete_sequence=CAT10,
                   labels={"city_tier":"City Tier",
                           "transaction_id":"Number of Transactions",
                           "occupation":"Occupation"})
    fmt(fig5, "Occupation Profile by City Tier",
        xl="City Tier", yl="Number of Transactions")
    show(fig5, c5)

    ct2 = df.groupby(["city_tier","merchant_category"])["transaction_id"].count().reset_index()
    fig6 = px.bar(ct2, x="city_tier", y="transaction_id",
                   color="merchant_category", barmode="stack",
                   color_discrete_sequence=CAT10,
                   labels={"city_tier":"City Tier",
                           "transaction_id":"Number of Transactions",
                           "merchant_category":"Category"})
    fmt(fig6, "Transaction Category Mix by City Tier",
        xl="City Tier", yl="Number of Transactions")
    show(fig6, c6)


# ── Footer ─────────────────────────────────────────────────────────────────────
st.markdown("""
<div style="margin-top:44px;padding-top:16px;border-top:1.5px solid #E3E8F0;
     display:flex;justify-content:space-between;align-items:center;">
  <div style="font-family:'IBM Plex Mono',monospace;font-size:10.5px;color:#94A3B8;">
    UPI Pulse &nbsp;·&nbsp; 15,000 Synthetic Users &nbsp;·&nbsp;
    300,000 Transactions &nbsp;·&nbsp; FY 2024
  </div>
  <div style="font-family:'IBM Plex Mono',monospace;font-size:10.5px;color:#94A3B8;">
    Streamlit + Plotly + Python
  </div>
</div>
""", unsafe_allow_html=True)