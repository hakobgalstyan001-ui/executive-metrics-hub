import streamlit as st
import pandas as pd
import numpy as np
import plotly.graph_objects as go
import plotly.express as px
from plotly.subplots import make_subplots
from datetime import datetime, timedelta
import random

# ─── Page config ────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="Executive Metrics Hub",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ─── Custom CSS ─────────────────────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Syne:wght@400;600;700;800&family=DM+Mono:wght@300;400;500&display=swap');

/* Base */
html, body, [class*="css"] {
    font-family: 'Syne', sans-serif;
}
.stApp {
    background-color: #0d0f14;
    color: #e8e8e8;
}

/* Sidebar */
[data-testid="stSidebar"] {
    background: #13151c;
    border-right: 1px solid #1e2230;
}
[data-testid="stSidebar"] .stSelectbox label,
[data-testid="stSidebar"] .stMultiSelect label,
[data-testid="stSidebar"] p {
    color: #8b8fa8;
    font-size: 11px;
    letter-spacing: 0.1em;
    text-transform: uppercase;
    font-family: 'DM Mono', monospace;
}

/* KPI cards */
.kpi-card {
    background: #13151c;
    border: 1px solid #1e2230;
    border-radius: 12px;
    padding: 24px;
    position: relative;
    overflow: hidden;
}
.kpi-card::before {
    content: '';
    position: absolute;
    top: 0; left: 0; right: 0;
    height: 2px;
    background: var(--accent);
}
.kpi-label {
    font-family: 'DM Mono', monospace;
    font-size: 10px;
    letter-spacing: 0.15em;
    text-transform: uppercase;
    color: #5c6070;
    margin-bottom: 8px;
}
.kpi-value {
    font-size: 32px;
    font-weight: 800;
    color: #f0f0f0;
    line-height: 1;
    margin-bottom: 6px;
    font-family: 'Syne', sans-serif;
}
.kpi-delta {
    font-family: 'DM Mono', monospace;
    font-size: 11px;
    font-weight: 500;
}
.kpi-delta.pos { color: #a8f0c0; }
.kpi-delta.neg { color: #f0a8a8; }

/* Section headers */
.section-header {
    font-size: 11px;
    letter-spacing: 0.2em;
    text-transform: uppercase;
    color: #4a4e60;
    font-family: 'DM Mono', monospace;
    margin-bottom: 16px;
    padding-bottom: 8px;
    border-bottom: 1px solid #1a1d26;
}
.page-title {
    font-size: 36px;
    font-weight: 800;
    color: #f0f0f0;
    letter-spacing: -0.02em;
    margin-bottom: 4px;
}
.page-subtitle {
    font-size: 13px;
    color: #4a4e60;
    font-family: 'DM Mono', monospace;
    margin-bottom: 32px;
}

/* Metric badge */
.badge {
    display: inline-block;
    background: #1a1d26;
    border: 1px solid #252838;
    border-radius: 4px;
    padding: 2px 8px;
    font-family: 'DM Mono', monospace;
    font-size: 10px;
    color: #8b8fa8;
    letter-spacing: 0.1em;
    margin-right: 6px;
}

/* Funnel bars */
.funnel-row {
    margin: 6px 0;
}

/* Hide default streamlit elements */
#MainMenu, footer, header { visibility: hidden; }
.block-container { padding-top: 2rem; padding-bottom: 2rem; }
</style>
""", unsafe_allow_html=True)

# ─── Data generation ─────────────────────────────────────────────────────────
@st.cache_data
def generate_data(seed=42):
    rng = np.random.default_rng(seed)
    today = datetime.today()
    dates = [today - timedelta(days=i) for i in range(90, -1, -1)]

    # Revenue time series
    base = 85_000
    trend = np.linspace(0, 30_000, len(dates))
    noise = rng.normal(0, 4000, len(dates))
    seasonality = np.sin(np.linspace(0, 4 * np.pi, len(dates))) * 8000
    revenue = np.maximum(base + trend + noise + seasonality, 0)

    revenue_df = pd.DataFrame({
        "date": dates,
        "revenue": revenue,
        "mrr": revenue * 0.72,
        "arr": revenue * 0.72 * 12,
    })

    # Funnel
    funnel_stages = ["Visitors", "Sign-ups", "Activated", "Trial", "Paid"]
    funnel_values = [120_000, 14_400, 7_200, 3_600, 1_440]
    funnel_df = pd.DataFrame({"stage": funnel_stages, "users": funnel_values})

    # Cohort retention
    cohorts = [f"Cohort {i+1}" for i in range(6)]
    weeks = [f"Week {i}" for i in range(8)]
    retention = np.zeros((6, 8))
    for i in range(6):
        retention[i, 0] = 100
        for j in range(1, 8):
            retention[i, j] = max(retention[i, j-1] * rng.uniform(0.7, 0.88), 5)
    cohort_df = pd.DataFrame(retention, index=cohorts, columns=weeks)

    # Channel performance
    channels = ["Organic Search", "Paid Search", "Social", "Email", "Direct", "Referral"]
    channel_df = pd.DataFrame({
        "channel": channels,
        "sessions": rng.integers(5000, 50000, 6),
        "conversions": rng.integers(50, 800, 6),
        "revenue": rng.integers(10000, 120000, 6),
        "cac": rng.integers(20, 200, 6),
    })

    # Weekly breakdown
    weekly = revenue_df.set_index("date").resample("W").sum().reset_index().tail(13)

    return revenue_df, funnel_df, cohort_df, channel_df, weekly


revenue_df, funnel_df, cohort_df, channel_df, weekly_df = generate_data()

# ─── Plotly theme ─────────────────────────────────────────────────────────────
CHART_BG = "#13151c"
GRID_COLOR = "#1a1d26"
ACCENT_GREEN = "#a8f0c0"
ACCENT_BLUE = "#7eb8f7"
ACCENT_ORANGE = "#f7c47e"
ACCENT_PURPLE = "#c4a8f7"
TEXT_DIM = "#4a4e60"

def base_layout(title=""):
    return dict(
        plot_bgcolor=CHART_BG,
        paper_bgcolor=CHART_BG,
        font=dict(family="DM Mono, monospace", color="#8b8fa8", size=11),
        title=dict(text=title, font=dict(family="Syne", size=13, color="#c0c0d0"), x=0, xanchor="left"),
        margin=dict(l=16, r=16, t=36, b=16),
        xaxis=dict(showgrid=False, linecolor=GRID_COLOR, tickcolor=GRID_COLOR),
        yaxis=dict(showgrid=True, gridcolor=GRID_COLOR, linecolor=GRID_COLOR),
        legend=dict(bgcolor="rgba(0,0,0,0)", bordercolor=GRID_COLOR),
    )

# ─── Sidebar ──────────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("""
    <div style='padding:20px 0 12px'>
        <div style='font-family:Syne;font-size:18px;font-weight:800;color:#f0f0f0;'>Executive<br>Metrics Hub</div>
        <div style='font-family:DM Mono,monospace;font-size:9px;color:#3a3d50;letter-spacing:0.2em;margin-top:4px;'>GROWTH · FUNNEL · RETENTION</div>
    </div>
    """, unsafe_allow_html=True)

    st.divider()

    view = st.selectbox("VIEW", ["Growth Overview", "Funnel Analysis", "Cohort Retention", "Channel Performance"])

    date_range = st.selectbox("DATE RANGE", ["Last 30 days", "Last 60 days", "Last 90 days"])
    days = {"Last 30 days": 30, "Last 60 days": 60, "Last 90 days": 90}[date_range]

    st.divider()

    # Live "last updated"
    st.markdown(f"""
    <div style='font-family:DM Mono,monospace;font-size:9px;color:#2a2d3a;letter-spacing:0.1em;'>
        LAST SYNC<br>
        <span style='color:#4a4e60'>{datetime.now().strftime('%Y-%m-%d %H:%M')}</span>
    </div>
    """, unsafe_allow_html=True)


# ─── Filter data by date range ────────────────────────────────────────────────
filtered = revenue_df.tail(days)

# ─── KPI computations ─────────────────────────────────────────────────────────
total_rev = filtered["revenue"].sum()
prev_rev = revenue_df.iloc[-(days * 2):-days]["revenue"].sum() if len(revenue_df) >= days * 2 else total_rev * 0.88
rev_delta = (total_rev - prev_rev) / prev_rev * 100

mrr_current = filtered["mrr"].iloc[-1]
mrr_prev = filtered["mrr"].iloc[0]
mrr_delta = (mrr_current - mrr_prev) / mrr_prev * 100

conversion = funnel_df["users"].iloc[-1] / funnel_df["users"].iloc[0] * 100
prev_conversion = conversion * 0.92

avg_rev_per_user = total_rev / funnel_df["users"].iloc[-1]


def kpi_card(label, value, delta, accent, prefix="", suffix=""):
    delta_class = "pos" if delta >= 0 else "neg"
    delta_sign = "↑" if delta >= 0 else "↓"
    return f"""
    <div class="kpi-card" style="--accent:{accent}">
        <div class="kpi-label">{label}</div>
        <div class="kpi-value">{prefix}{value}{suffix}</div>
        <div class="kpi-delta {delta_class}">{delta_sign} {abs(delta):.1f}% vs prev period</div>
    </div>
    """


# ─── VIEWS ────────────────────────────────────────────────────────────────────

if view == "Growth Overview":
    st.markdown('<div class="page-title">Growth Overview</div>', unsafe_allow_html=True)
    st.markdown(f'<div class="page-subtitle">Single source of truth · {date_range}</div>', unsafe_allow_html=True)

    # KPI row
    c1, c2, c3, c4 = st.columns(4)
    with c1:
        st.markdown(kpi_card("Total Revenue", f"${total_rev/1e6:.2f}M", rev_delta, ACCENT_GREEN, ""), unsafe_allow_html=True)
    with c2:
        st.markdown(kpi_card("MRR", f"${mrr_current/1e3:.0f}K", mrr_delta, ACCENT_BLUE, ""), unsafe_allow_html=True)
    with c3:
        st.markdown(kpi_card("Conversion Rate", f"{conversion:.1f}", (conversion - prev_conversion) / prev_conversion * 100, ACCENT_ORANGE, suffix="%"), unsafe_allow_html=True)
    with c4:
        st.markdown(kpi_card("ARPU", f"${avg_rev_per_user:.0f}", 8.3, ACCENT_PURPLE, ""), unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)

    # Revenue chart
    col1, col2 = st.columns([2, 1])
    with col1:
        fig = go.Figure()
        fig.add_trace(go.Scatter(
            x=filtered["date"], y=filtered["revenue"],
            mode="lines", name="Revenue",
            line=dict(color=ACCENT_GREEN, width=2),
            fill="tozeroy",
            fillcolor="rgba(168,240,192,0.05)",
        ))
        fig.add_trace(go.Scatter(
            x=filtered["date"], y=filtered["mrr"],
            mode="lines", name="MRR",
            line=dict(color=ACCENT_BLUE, width=1.5, dash="dot"),
        ))
        fig.update_layout(**base_layout("Revenue & MRR Trend"), height=300)
        st.plotly_chart(fig, use_container_width=True)

    with col2:
        # Weekly bar
        fig2 = go.Figure()
        weekly_filtered = weekly_df.tail(days // 7 + 1)
        colors = [ACCENT_GREEN if i == len(weekly_filtered) - 1 else "#1e2230" for i in range(len(weekly_filtered))]
        fig2.add_trace(go.Bar(
            x=weekly_filtered["date"].dt.strftime("%b %d"),
            y=weekly_filtered["revenue"],
            marker_color=colors,
            marker_line_width=0,
        ))
        fig2.update_layout(**base_layout("Weekly Revenue"), height=300)
        st.plotly_chart(fig2, use_container_width=True)

    # ARR gauge + growth rate
    col3, col4, col5 = st.columns(3)
    with col3:
        arr = mrr_current * 12
        fig3 = go.Figure(go.Indicator(
            mode="gauge+number",
            value=arr / 1e6,
            number=dict(suffix="M", font=dict(family="Syne", size=28, color="#f0f0f0")),
            gauge=dict(
                axis=dict(range=[0, 20], tickcolor=TEXT_DIM, tickfont=dict(color=TEXT_DIM)),
                bar=dict(color=ACCENT_GREEN, thickness=0.25),
                bgcolor="#1a1d26",
                bordercolor=GRID_COLOR,
                steps=[dict(range=[0, 5], color="#13151c"), dict(range=[5, 12], color="#16181f"), dict(range=[12, 20], color="#1a1d26")],
                threshold=dict(line=dict(color=ACCENT_ORANGE, width=2), thickness=0.8, value=12),
            ),
            title=dict(text="ARR ($ millions)", font=dict(family="DM Mono", size=10, color=TEXT_DIM)),
        ))
        fig3.update_layout(paper_bgcolor=CHART_BG, plot_bgcolor=CHART_BG, height=220, margin=dict(l=20, r=20, t=40, b=10))
        st.plotly_chart(fig3, use_container_width=True)

    with col4:
        growth_rates = filtered["revenue"].pct_change(7).dropna() * 100
        fig4 = go.Figure()
        fig4.add_trace(go.Scatter(
            x=filtered["date"].iloc[7:], y=growth_rates,
            mode="lines", fill="tozeroy",
            line=dict(color=ACCENT_ORANGE, width=1.5),
            fillcolor="rgba(247,196,126,0.06)",
        ))
        fig4.add_hline(y=0, line_dash="dot", line_color=GRID_COLOR)
        fig4.update_layout(**base_layout("WoW Growth Rate (%)"), height=220)
        st.plotly_chart(fig4, use_container_width=True)

    with col5:
        cum_rev = filtered["revenue"].cumsum()
        fig5 = go.Figure()
        fig5.add_trace(go.Scatter(
            x=filtered["date"], y=cum_rev,
            mode="lines",
            line=dict(color=ACCENT_PURPLE, width=2),
            fill="tozeroy",
            fillcolor="rgba(196,168,247,0.05)",
        ))
        fig5.update_layout(**base_layout("Cumulative Revenue"), height=220)
        st.plotly_chart(fig5, use_container_width=True)


elif view == "Funnel Analysis":
    st.markdown('<div class="page-title">Funnel Analysis</div>', unsafe_allow_html=True)
    st.markdown('<div class="page-subtitle">Conversion across acquisition stages</div>', unsafe_allow_html=True)

    # KPIs
    c1, c2, c3, c4 = st.columns(4)
    rates = [funnel_df["users"].iloc[i+1] / funnel_df["users"].iloc[i] * 100 for i in range(4)]
    with c1:
        st.markdown(kpi_card("Top → Sign-up", f"{rates[0]:.1f}", 1.2, ACCENT_GREEN, suffix="%"), unsafe_allow_html=True)
    with c2:
        st.markdown(kpi_card("Sign-up → Active", f"{rates[1]:.1f}", -0.5, ACCENT_BLUE, suffix="%"), unsafe_allow_html=True)
    with c3:
        st.markdown(kpi_card("Active → Trial", f"{rates[2]:.1f}", 2.1, ACCENT_ORANGE, suffix="%"), unsafe_allow_html=True)
    with c4:
        st.markdown(kpi_card("Trial → Paid", f"{rates[3]:.1f}", -1.3, ACCENT_PURPLE, suffix="%"), unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)
    col1, col2 = st.columns([1, 1])

    with col1:
        fig = go.Figure(go.Funnel(
            y=funnel_df["stage"],
            x=funnel_df["users"],
            textinfo="value+percent initial",
            textfont=dict(family="DM Mono", size=11, color="#f0f0f0"),
            marker=dict(color=[ACCENT_GREEN, ACCENT_BLUE, ACCENT_ORANGE, ACCENT_PURPLE, "#f7a8c4"],
                        line=dict(width=0)),
            connector=dict(line=dict(color=GRID_COLOR, width=1)),
        ))
        fig.update_layout(**base_layout("Acquisition Funnel"), height=420)
        st.plotly_chart(fig, use_container_width=True)

    with col2:
        # Stage drop-off horizontal bars
        dropoffs = [100] + [funnel_df["users"].iloc[i] / funnel_df["users"].iloc[0] * 100 for i in range(1, 5)]
        colors_bar = [ACCENT_GREEN, ACCENT_BLUE, ACCENT_ORANGE, ACCENT_PURPLE, "#f7a8c4"]
        fig2 = go.Figure()
        for i, (stage, val, clr) in enumerate(zip(funnel_df["stage"], dropoffs, colors_bar)):
            fig2.add_trace(go.Bar(
                name=stage, y=[stage], x=[val],
                orientation="h",
                marker=dict(color=clr, line=dict(width=0)),
                text=f"{val:.1f}%",
                textposition="inside",
                textfont=dict(family="DM Mono", size=10, color="#0d0f14"),
            ))
        fig2.update_layout(
            **base_layout("% Retained by Stage"),
            barmode="overlay", showlegend=False, height=420,
            xaxis=dict(range=[0, 110], showgrid=False),
        )
        st.plotly_chart(fig2, use_container_width=True)

    # Time-series funnel simulation
    st.markdown('<div class="section-header">Funnel Stage Volume — Weekly Trend</div>', unsafe_allow_html=True)
    rng2 = np.random.default_rng(99)
    weeks = pd.date_range(end=datetime.today(), periods=13, freq="W")
    fig3 = go.Figure()
    for stage, base_val, clr in zip(funnel_df["stage"], funnel_df["users"], colors_bar):
        vals = base_val * (1 + rng2.normal(0, 0.08, 13)).cumsum() / 13
        fig3.add_trace(go.Scatter(x=weeks, y=np.abs(vals), name=stage, line=dict(color=clr, width=1.5)))
    fig3.update_layout(**base_layout(""), height=260, showlegend=True)
    st.plotly_chart(fig3, use_container_width=True)


elif view == "Cohort Retention":
    st.markdown('<div class="page-title">Cohort Retention</div>', unsafe_allow_html=True)
    st.markdown('<div class="page-subtitle">Week-over-week user retention by acquisition cohort</div>', unsafe_allow_html=True)

    # Heatmap
    fig = go.Figure(go.Heatmap(
        z=cohort_df.values,
        x=cohort_df.columns,
        y=cohort_df.index,
        colorscale=[[0, "#13151c"], [0.3, "#1a3a2a"], [0.6, "#2a6040"], [1.0, "#a8f0c0"]],
        text=np.round(cohort_df.values, 1),
        texttemplate="%{text}%",
        textfont=dict(family="DM Mono", size=10, color="#f0f0f0"),
        showscale=True,
        colorbar=dict(tickfont=dict(family="DM Mono", color="#4a4e60"), bgcolor=CHART_BG),
    ))
    fig.update_layout(**base_layout("Retention Heatmap (%)"), height=320,
                      xaxis=dict(showgrid=False), yaxis=dict(showgrid=False))
    st.plotly_chart(fig, use_container_width=True)

    col1, col2 = st.columns(2)
    with col1:
        # Retention curves
        fig2 = go.Figure()
        palette = [ACCENT_GREEN, ACCENT_BLUE, ACCENT_ORANGE, ACCENT_PURPLE, "#f7a8c4", "#a8d4f7"]
        for (idx, row), clr in zip(cohort_df.iterrows(), palette):
            fig2.add_trace(go.Scatter(
                x=cohort_df.columns, y=row.values,
                name=idx, mode="lines+markers",
                line=dict(color=clr, width=1.5),
                marker=dict(size=4, color=clr),
            ))
        fig2.update_layout(**base_layout("Retention Curves"), height=280)
        st.plotly_chart(fig2, use_container_width=True)

    with col2:
        # Average retention
        avg_ret = cohort_df.mean()
        fig3 = go.Figure()
        fig3.add_trace(go.Bar(
            x=avg_ret.index, y=avg_ret.values,
            marker=dict(
                color=avg_ret.values,
                colorscale=[[0, "#1a2a20"], [1, ACCENT_GREEN]],
                line=dict(width=0),
            ),
            text=[f"{v:.0f}%" for v in avg_ret.values],
            textposition="outside",
            textfont=dict(family="DM Mono", size=9, color="#8b8fa8"),
        ))
        fig3.update_layout(**base_layout("Average Retention by Week"), height=280, showlegend=False)
        st.plotly_chart(fig3, use_container_width=True)

    # D30 summary table
    st.markdown('<div class="section-header">Cohort Summary</div>', unsafe_allow_html=True)
    summary = pd.DataFrame({
        "Cohort": cohort_df.index,
        "Week 0": cohort_df["Week 0"].astype(int).astype(str) + "%",
        "Week 4": cohort_df["Week 4"].round(1).astype(str) + "%",
        "Week 7": cohort_df["Week 7"].round(1).astype(str) + "%",
        "Δ W0→W7": (cohort_df["Week 7"] - cohort_df["Week 0"]).round(1).astype(str) + "pp",
    })
    st.dataframe(summary, use_container_width=True, hide_index=True)


elif view == "Channel Performance":
    st.markdown('<div class="page-title">Channel Performance</div>', unsafe_allow_html=True)
    st.markdown('<div class="page-subtitle">ROI breakdown by acquisition channel</div>', unsafe_allow_html=True)

    # KPIs
    top_channel = channel_df.loc[channel_df["revenue"].idxmax(), "channel"]
    best_cac = channel_df.loc[channel_df["cac"].idxmin(), "channel"]
    total_sessions = channel_df["sessions"].sum()
    total_conversions = channel_df["conversions"].sum()

    c1, c2, c3, c4 = st.columns(4)
    with c1:
        st.markdown(kpi_card("Top Channel", top_channel.split()[0], 5.2, ACCENT_GREEN), unsafe_allow_html=True)
    with c2:
        st.markdown(kpi_card("Best CAC", best_cac.split()[0], 8.1, ACCENT_BLUE), unsafe_allow_html=True)
    with c3:
        st.markdown(kpi_card("Total Sessions", f"{total_sessions/1e3:.0f}K", 12.3, ACCENT_ORANGE), unsafe_allow_html=True)
    with c4:
        overall_cvr = total_conversions / total_sessions * 100
        st.markdown(kpi_card("Blended CVR", f"{overall_cvr:.2f}", 0.8, ACCENT_PURPLE, suffix="%"), unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)
    col1, col2 = st.columns(2)

    with col1:
        fig = go.Figure()
        fig.add_trace(go.Bar(
            name="Sessions", x=channel_df["channel"], y=channel_df["sessions"],
            marker=dict(color=ACCENT_BLUE, opacity=0.8, line=dict(width=0)),
            yaxis="y", offsetgroup=1,
        ))
        fig.add_trace(go.Bar(
            name="Revenue ($)", x=channel_df["channel"], y=channel_df["revenue"],
            marker=dict(color=ACCENT_GREEN, opacity=0.8, line=dict(width=0)),
            yaxis="y2", offsetgroup=2,
        ))
        fig.update_layout(
            **base_layout("Sessions vs Revenue by Channel"),
            barmode="group", height=320,
            yaxis2=dict(overlaying="y", side="right", showgrid=False, linecolor=GRID_COLOR),
            legend=dict(orientation="h", y=-0.2),
        )
        st.plotly_chart(fig, use_container_width=True)

    with col2:
        fig2 = px.scatter(
            channel_df, x="cac", y="conversions",
            size="revenue", color="channel",
            size_max=50,
            color_discrete_sequence=[ACCENT_GREEN, ACCENT_BLUE, ACCENT_ORANGE, ACCENT_PURPLE, "#f7a8c4", "#a8d4f7"],
            labels={"cac": "CAC ($)", "conversions": "Conversions"},
        )
        fig2.update_layout(**base_layout("CAC vs Conversions (bubble = Revenue)"), height=320)
        st.plotly_chart(fig2, use_container_width=True)

    # ROI table
    st.markdown('<div class="section-header">Channel ROI Summary</div>', unsafe_allow_html=True)
    channel_display = channel_df.copy()
    channel_display["CVR (%)"] = (channel_display["conversions"] / channel_display["sessions"] * 100).round(2)
    channel_display["Rev/Conv ($)"] = (channel_display["revenue"] / channel_display["conversions"]).round(0).astype(int)
    channel_display["ROI (x)"] = (channel_display["revenue"] / (channel_display["cac"] * channel_display["conversions"])).round(2)
    channel_display = channel_display[["channel", "sessions", "conversions", "CVR (%)", "cac", "Rev/Conv ($)", "ROI (x)"]].rename(columns={"channel": "Channel", "sessions": "Sessions", "conversions": "Conversions", "cac": "CAC ($)"})
    st.dataframe(channel_display.sort_values("ROI (x)", ascending=False), use_container_width=True, hide_index=True)


# ─── Footer ───────────────────────────────────────────────────────────────────
st.markdown("""
<div style='margin-top:40px;padding-top:20px;border-top:1px solid #1a1d26;
     font-family:DM Mono,monospace;font-size:9px;color:#2a2d3a;letter-spacing:0.15em;
     display:flex;justify-content:space-between;'>
    <span>EXECUTIVE METRICS HUB · HAKOB GALSTYAN</span>
    <span>BUILT WITH STREAMLIT + PLOTLY · MODELED IN DBT</span>
</div>
""", unsafe_allow_html=True)
