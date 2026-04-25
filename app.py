import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import json
import re
from pathlib import Path

# --- Design System: Swiggy Colors ---
ORANGE      = "#fc8019"   # Swiggy primary
ORANGE_DARK = "#e67312"   # Hover / emphasis
ORANGE_LIGHT= "#fff4eb"   # Tinted backgrounds
CHARCOAL    = "#282c3f"   # Primary text
GRAY_700    = "#3d4152"   # Secondary text
GRAY_400    = "#93959f"   # Muted text
GRAY_100    = "#f2f2f2"   # Subtle backgrounds
WHITE       = "#ffffff"
GREEN       = "#60b246"   # Positive / success
RED         = "#e23744"   # Negative / critical  (Swiggy's red accent)
AMBER       = "#db7c38"   # Warning

# Plotly palette built from Swiggy tones
PLOTLY_SEQ  = [ORANGE, ORANGE_DARK, "#d4670b", "#b55609", "#964607"]
PLOTLY_PAIR = [ORANGE, CHARCOAL, GREEN, RED, AMBER, GRAY_400, "#8a5cf5", "#2196f3"]

st.set_page_config(
    page_title="MenuGPT - AI Restaurant Strategist",
    page_icon=":fork_and_knife:",
    layout="wide",
    initial_sidebar_state="expanded",
)

# --- Global CSS ---
st.markdown(f"""
<style>
  /* ---------- typography & base ---------- */
  @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap');
  html, body, [class*="css"] {{
    font-family: 'Inter', -apple-system, system-ui, sans-serif;
    color: {CHARCOAL};
  }}

  /* ---------- sidebar ---------- */
  section[data-testid="stSidebar"] {{
    background: {CHARCOAL};
  }}
  section[data-testid="stSidebar"] * {{
    color: {WHITE} !important;
  }}
  section[data-testid="stSidebar"] hr {{
    border-color: rgba(255,255,255,0.12);
  }}
  section[data-testid="stSidebar"] label[data-testid="stWidgetLabel"] {{
    color: {GRAY_400} !important;
  }}

  /* sidebar radio buttons */
  section[data-testid="stSidebar"] div[role="radiogroup"] label {{
    border-radius: 8px;
    padding: 2px 6px;
    transition: background 0.15s;
  }}
  section[data-testid="stSidebar"] div[role="radiogroup"] label:hover {{
    background: rgba(252,128,25,0.15);
  }}

  /* ---------- metrics ---------- */
  [data-testid="stMetric"] {{
    background: {WHITE};
    border: 1px solid {GRAY_100};
    border-radius: 12px;
    padding: 16px 20px;
    box-shadow: 0 1px 3px rgba(0,0,0,0.04);
  }}
  [data-testid="stMetricLabel"] {{
    color: {GRAY_400} !important;
    font-size: 0.78rem !important;
    text-transform: uppercase;
    letter-spacing: 0.04em;
  }}
  [data-testid="stMetricValue"] {{
    color: {CHARCOAL} !important;
    font-weight: 700 !important;
  }}
  [data-testid="stMetricDelta"] svg {{ display:none; }}

  /* ---------- progress bars ---------- */
  .stProgress > div > div {{
    background: {ORANGE} !important;
  }}

  /* ---------- dataframes ---------- */
  .stDataFrame {{
    border-radius: 10px;
    overflow: hidden;
  }}

  /* ---------- expander ---------- */
  .streamlit-expanderHeader {{
    font-weight: 600;
    color: {CHARCOAL};
  }}

  /* ---------- custom card ---------- */
  .card {{
    background: {WHITE};
    border: 1px solid {GRAY_100};
    border-radius: 14px;
    padding: 24px 28px;
    margin-bottom: 16px;
    box-shadow: 0 1px 4px rgba(0,0,0,0.04);
  }}
  .card-critical {{
    border-left: 4px solid {RED};
  }}
  .card-warning {{
    border-left: 4px solid {AMBER};
  }}
  .card-success {{
    border-left: 4px solid {GREEN};
  }}
  .card h4 {{
    margin: 0 0 8px 0;
    font-size: 1.05rem;
    color: {CHARCOAL};
  }}
  .card p {{
    margin: 0 0 6px 0;
    color: {GRAY_700};
    font-size: 0.92rem;
    line-height: 1.55;
  }}
  .card .action {{
    margin-top: 10px;
    padding: 10px 14px;
    background: {ORANGE_LIGHT};
    border-radius: 8px;
    font-size: 0.88rem;
    color: {ORANGE_DARK};
    font-weight: 500;
  }}

  /* ---------- section header ---------- */
  .section-hdr {{
    font-size: 0.72rem;
    text-transform: uppercase;
    letter-spacing: 0.08em;
    color: {GRAY_400};
    margin-bottom: 4px;
  }}

  /* ---------- score ring ---------- */
  .score-ring {{
    width: 140px; height: 140px;
    border-radius: 50%;
    display: flex; align-items: center; justify-content: center;
    flex-direction: column;
    margin: 0 auto 12px auto;
  }}
  .score-ring h1 {{
    margin: 0; font-size: 2.4rem; font-weight: 700;
  }}
  .score-ring span {{
    font-size: 0.82rem; opacity: 0.7;
  }}

  /* ---------- before/after ---------- */
  .listing-card {{
    border: 1px solid {GRAY_100};
    border-radius: 12px;
    padding: 20px;
    background: {WHITE};
  }}
  .listing-card.bad {{
    border-color: {RED}40;
    background: #fff5f5;
  }}
  .listing-card.good {{
    border-color: {GREEN}40;
    background: #f4fbf1;
  }}
  .listing-card .badge {{
    display: inline-block;
    padding: 2px 10px;
    border-radius: 4px;
    font-size: 0.72rem;
    font-weight: 600;
    text-transform: uppercase;
  }}
  .badge-best {{
    background: {ORANGE};
    color: {WHITE};
  }}

  /* ---------- ai callout ---------- */
  .ai-callout {{
    background: linear-gradient(135deg, {ORANGE_LIGHT}, #fff8f2);
    border: 1px solid {ORANGE}30;
    border-radius: 14px;
    padding: 20px 24px;
  }}
  .ai-callout h4 {{
    margin: 0 0 8px 0;
    color: {ORANGE_DARK};
  }}
  .ai-callout p {{
    margin: 0;
    color: {GRAY_700};
    line-height: 1.6;
  }}

  /* ---------- hide Streamlit chrome ---------- */
  #MainMenu, header[data-testid="stHeader"], footer {{ display: none; }}
</style>
""", unsafe_allow_html=True)


# --- Helpers ---
def insight_card(title, detail, action, severity="success"):
    cls = f"card card-{severity}"
    return f"""<div class="{cls}">
      <h4>{title}</h4>
      <p>{detail}</p>
      <div class="action">Action: {action}</div>
    </div>"""

def ai_callout(title, body):
    return f"""<div class="ai-callout">
      <h4>AI Insight  &mdash;  {title}</h4>
      <p>{body}</p>
    </div>"""

def plotly_defaults(fig, height=400):
    """Apply Swiggy-themed defaults to a Plotly figure."""
    fig.update_layout(
        height=height,
        font_family="Inter, sans-serif",
        font_color=CHARCOAL,
        plot_bgcolor=WHITE,
        paper_bgcolor=WHITE,
        margin=dict(l=40, r=20, t=48, b=40),
        title_font_size=15,
        title_font_color=CHARCOAL,
        colorway=PLOTLY_PAIR,
    )
    fig.update_xaxes(gridcolor=GRAY_100, zeroline=False)
    fig.update_yaxes(gridcolor=GRAY_100, zeroline=False)
    return fig


# --- Load Data ---
@st.cache_data
def load_mock_data():
    base = Path("mock_data")
    with open(base / "restaurants.json", encoding="utf-8") as f:
        restaurants = json.load(f)
    with open(base / "menus.json", encoding="utf-8") as f:
        menus = json.load(f)
    with open(base / "insights.json", encoding="utf-8") as f:
        insights = json.load(f)
    return restaurants, menus, insights

@st.cache_data
def load_reviews():
    df = pd.read_csv("reviews_1777101634008808600.csv", encoding="utf-8")
    df["at"] = pd.to_datetime(df["at"])
    df["month"] = df["at"].dt.to_period("M").astype(str)
    df["content_lower"] = df["content"].fillna("").str.lower()
    return df

restaurants, menus, insights = load_mock_data()
reviews_df = load_reviews()

partner = next(r for r in restaurants if r["is_partner"])
competitors = [r for r in restaurants if not r["is_partner"]]


# --- Sidebar ---
st.sidebar.markdown(
    f"<div style='text-align:center; padding:18px 0 8px'>"
    f"<span style='font-size:1.6rem; font-weight:700; color:{ORANGE}'>MenuGPT</span><br>"
    f"<span style='font-size:0.82rem; color:{GRAY_400}'>AI Restaurant Strategist</span>"
    f"</div>", unsafe_allow_html=True,
)
st.sidebar.markdown("---")
st.sidebar.markdown(f"**Restaurant** &nbsp; {partner['name']}")
st.sidebar.markdown(f"**Area** &nbsp; {partner['area']}")
st.sidebar.markdown(f"**Cuisine** &nbsp; {', '.join(partner['cuisine'])}")
st.sidebar.markdown(f"**Rating** &nbsp; {partner['rating']}")
st.sidebar.markdown("---")

page = st.sidebar.radio(
    "Navigate",
    ["Dashboard", "Market Intelligence", "Menu Optimizer",
     "Listing Score", "Track Changes", "Review Insights"],
    label_visibility="collapsed",
)

st.sidebar.markdown("---")
st.sidebar.caption("Powered by Swiggy MCP + Claude AI")
st.sidebar.caption("Demo with simulated data")


# ========================================================
#  PAGE: Dashboard
# ========================================================
if page == "Dashboard":
    st.markdown(f"<p class='section-hdr'>Overview</p>", unsafe_allow_html=True)
    st.markdown(f"## {partner['name']}")

    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Search Rank", f"#{partner['search_rank']}", delta="-4 from last month", delta_color="inverse")
    col2.metric("Rating", f"{partner['rating']}", delta="+0.2")
    col3.metric("Monthly Orders", f"{partner['monthly_orders']}", delta="+50%")
    col4.metric("Menu Items", f"{partner['menu_item_count']}", delta="+2")

    st.markdown("####")  # spacer

    col_left, col_right = st.columns(2)

    with col_left:
        st.markdown(f"<p class='section-hdr'>You vs Area Average</p>", unsafe_allow_html=True)
        comp_ratings = [r["rating"] for r in competitors]
        comp_items = [r["menu_item_count"] for r in competitors]
        comp_photos = [r["photo_count"] for r in competitors]
        comparison_data = pd.DataFrame({
            "Metric": ["Rating", "Menu Items", "Photos", "Delivery Time (min)"],
            partner["name"]: [partner["rating"], partner["menu_item_count"],
                              partner["photo_count"], partner["delivery_time_min"]],
            "Area Avg": [
                round(sum(comp_ratings)/len(comp_ratings), 1),
                round(sum(comp_items)/len(comp_items)),
                round(sum(comp_photos)/len(comp_photos)),
                round(sum(r["delivery_time_min"] for r in competitors)/len(competitors)),
            ],
        })
        st.dataframe(comparison_data, use_container_width=True, hide_index=True)

    with col_right:
        st.markdown(f"<p class='section-hdr'>Competitor Landscape</p>", unsafe_allow_html=True)
        fig = px.scatter(
            pd.DataFrame(competitors), x="rating", y="monthly_orders",
            size="menu_item_count", color="name",
            hover_data=["delivery_time_min", "price_for_two"],
        )
        fig.add_trace(go.Scatter(
            x=[partner["rating"]], y=[partner["monthly_orders"]],
            mode="markers+text",
            marker=dict(size=18, color=ORANGE, symbol="star", line=dict(width=2, color=WHITE)),
            text=["YOU"], textposition="top center",
            textfont=dict(color=ORANGE, size=12, family="Inter"),
            name=partner["name"],
        ))
        plotly_defaults(fig, 380)
        fig.update_layout(showlegend=False,
                          xaxis_title="Rating", yaxis_title="Monthly Orders")
        st.plotly_chart(fig, use_container_width=True)

    st.markdown("####")
    st.markdown(ai_callout(
        "Quick Diagnosis",
        f"Your restaurant ranks <b>#{partner['search_rank']}</b> of 10 in local search. "
        f"With {partner['menu_item_count']} items and {partner['photo_count']} photos, "
        f"the gap vs top performers is <b>listing quality, not food quality</b>. "
        f"Meghana Foods (47 items, 93% photos, 4.5 rating) captures 14x your order volume. "
        f"Head to <b>Menu Optimizer</b> for specific fixes.",
    ), unsafe_allow_html=True)


# ========================================================
#  PAGE: Market Intelligence
# ========================================================
elif page == "Market Intelligence":
    st.markdown(f"<p class='section-hdr'>Market Intelligence</p>", unsafe_allow_html=True)
    st.markdown("## Koramangala Biryani Segment")

    trends = insights["market_trends"]

    for ins in trends["insights"]:
        sev = {"critical": "critical", "warning": "warning"}.get(ins["type"], "success")
        st.markdown(insight_card(ins["title"], ins["detail"], ins["action"], sev),
                    unsafe_allow_html=True)

    st.markdown("####")

    # Price chart
    st.markdown(f"<p class='section-hdr'>Price Positioning</p>", unsafe_allow_html=True)
    st.markdown("##### Chicken Biryani across competitors")
    biryani_prices = {
        "Mani's Dum Biryani": 199, "Ammi's Biryani": 219,
        "Meghana Foods": 239, "The Biryani Pot": 239,
        "Paradise Biryani": 249, "HB House": 259,
        "Behrouz Biryani": 289, "Spice Kitchen (You)": 299,
    }
    price_df = pd.DataFrame(list(biryani_prices.items()), columns=["Restaurant", "Price"])
    price_df = price_df.sort_values("Price")
    colors = [ORANGE if "You" in r else CHARCOAL for r in price_df["Restaurant"]]

    fig = go.Figure(go.Bar(
        x=price_df["Restaurant"], y=price_df["Price"],
        marker_color=colors, text=price_df["Price"].apply(lambda p: f"Rs.{p}"),
        textposition="outside",
    ))
    fig.add_hline(y=239, line_dash="dot", line_color=GRAY_400,
                  annotation_text="Area Median Rs.239", annotation_font_color=GRAY_400)
    plotly_defaults(fig, 380)
    fig.update_layout(yaxis_title="Price (Rs.)", xaxis_title="")
    st.plotly_chart(fig, use_container_width=True)

    # Cuisine saturation
    st.markdown(f"<p class='section-hdr'>Opportunity Map</p>", unsafe_allow_html=True)
    st.markdown("##### Competition Index by cuisine (lower = more opportunity)")
    sat = pd.DataFrame({
        "Cuisine": ["Biryani", "North Indian", "Chinese", "South Indian",
                     "Mughlai", "Tandoor", "Kebabs", "Cafe"],
        "Restaurants": [8, 5, 3, 2, 2, 2, 2, 1],
        "Searches": [12000, 8500, 6000, 4500, 3000, 2500, 2000, 3500],
    })
    sat["Index"] = (sat["Restaurants"] / sat["Searches"] * 1000).round(2)
    sat = sat.sort_values("Index")
    fig = go.Figure(go.Bar(
        x=sat["Cuisine"], y=sat["Index"],
        marker_color=[GREEN if v < 0.5 else AMBER if v < 0.7 else RED for v in sat["Index"]],
        text=sat["Index"], textposition="outside",
    ))
    plotly_defaults(fig, 360)
    fig.update_layout(yaxis_title="Competition Index")
    st.plotly_chart(fig, use_container_width=True)


# ========================================================
#  PAGE: Menu Optimizer
# ========================================================
elif page == "Menu Optimizer":
    st.markdown(f"<p class='section-hdr'>Menu Optimizer</p>", unsafe_allow_html=True)
    st.markdown("## Side-by-Side Comparison")

    comp_options = {k: v["restaurant"] for k, v in menus.items() if k != "partner_001"}
    selected_comp = st.selectbox("Compare with", list(comp_options.values()))
    comp_id = [k for k, v in comp_options.items() if v == selected_comp][0]

    partner_menu = menus["partner_001"]
    comp_menu = menus[comp_id]

    col1, col2 = st.columns(2)
    for col, menu_data, label in [
        (col1, partner_menu, f"{partner_menu['restaurant']} (You)"),
        (col2, comp_menu, comp_menu["restaurant"]),
    ]:
        with col:
            st.markdown(f"##### {label}")
            items = []
            for cat in menu_data["categories"]:
                for item in cat["items"]:
                    items.append({
                        "Category": cat["name"],
                        "Item": item["name"],
                        "Price": f"Rs.{item['price']}",
                        "Photo": "Yes" if item["has_photo"] else "-",
                        "Desc": "Yes" if item["description"] else "-",
                    })
            st.dataframe(pd.DataFrame(items), use_container_width=True, hide_index=True,
                         height=360)
            total = len(items)
            photos = sum(1 for i in items if i["Photo"] == "Yes")
            descs = sum(1 for i in items if i["Desc"] == "Yes")
            st.caption(f"{total} items  |  {photos} photos ({photos*100//total}%)  |  "
                       f"{descs} descriptions ({descs*100//total}%)")

    st.markdown("####")

    # Head-to-Head
    st.markdown(f"<p class='section-hdr'>Head to Head</p>", unsafe_allow_html=True)
    comparison = insights["menu_comparison"]
    comp_tbl = pd.DataFrame(comparison["comparison_points"])
    comp_tbl.columns = ["Aspect", partner_menu["restaurant"], "Top Competitor", "Verdict"]
    st.dataframe(comp_tbl, use_container_width=True, hide_index=True)

    # Missing categories
    partner_cats = {c["name"] for c in partner_menu["categories"]}
    comp_cats = {c["name"] for c in comp_menu["categories"]}
    missing = comp_cats - partner_cats
    if missing:
        st.markdown(
            f"<div class='card card-warning'><h4>Missing Categories</h4>"
            f"<p>{selected_comp} has categories you don't: <b>{', '.join(missing)}</b></p></div>",
            unsafe_allow_html=True,
        )

    st.markdown("####")
    st.markdown(ai_callout(
        "Menu Recommendations",
        "<b>1.</b> Add a <b>Bestsellers</b> section -- highlight your top 3 items.<br>"
        "<b>2.</b> Create <b>3 combo meals</b> -- Solo (Rs.249), Couple (Rs.449), Family (Rs.899).<br>"
        "<b>3.</b> Rename items -- 'Chicken Biryani' to 'Spice Kitchen Smoky Chicken Dum Biryani'.<br>"
        "<b>4.</b> Add descriptions to every item -- cooking method, spice level, serving size.<br>"
        "<b>5.</b> Add a <b>Budget Meals</b> section -- Mini Biryani at Rs.129.",
    ), unsafe_allow_html=True)


# ========================================================
#  PAGE: Listing Score
# ========================================================
elif page == "Listing Score":
    st.markdown(f"<p class='section-hdr'>Listing Score</p>", unsafe_allow_html=True)
    st.markdown("## Optimization Checklist")

    opt = insights["listing_optimization"]
    score = opt["overall_score"]
    ring_color = RED if score < 40 else AMBER if score < 70 else GREEN

    col1, col2 = st.columns([1, 3])
    with col1:
        st.markdown(
            f"<div class='score-ring' style='border:6px solid {ring_color};'>"
            f"<h1 style='color:{ring_color}'>{score}</h1>"
            f"<span>out of 100</span></div>",
            unsafe_allow_html=True,
        )
    with col2:
        st.markdown(
            "Your listing score is **well below the area average** (top restaurants score 75-90). "
            "Every 10-point improvement correlates with ~15% more orders."
        )
        st.markdown(
            f"**Biggest gaps:** Photos, Descriptions, and Offers."
        )

    st.markdown("####")

    for cat in opt["categories"]:
        pct = cat["score"]
        bar_col, detail_col = st.columns([3, 2])
        with bar_col:
            st.markdown(f"**{cat['name']}** &nbsp;&nbsp; {pct}/{cat['max']}")
            st.progress(pct / 100)
        with detail_col:
            st.markdown(f"<span style='color:{GRAY_700}; font-size:0.88rem'>{cat['detail']}</span>",
                        unsafe_allow_html=True)
            st.markdown(
                f"<span style='color:{ORANGE_DARK}; font-size:0.84rem'>"
                f"Tip: {cat['recommendation']}</span>",
                unsafe_allow_html=True,
            )
        st.markdown("")  # tiny spacer

    st.markdown("####")

    # Before / After
    st.markdown(f"<p class='section-hdr'>Before & After</p>", unsafe_allow_html=True)
    col1, col2 = st.columns(2)
    with col1:
        st.markdown(
            f"<div class='listing-card bad'>"
            f"<p style='font-weight:600; font-size:1rem; margin-bottom:4px'>Chicken Biryani</p>"
            f"<p style='color:{GRAY_400}'>Rs.299</p>"
            f"<p style='color:{GRAY_400}; font-style:italic; margin-top:8px'>"
            f"No photo &middot; No description &middot; No bestseller tag</p>"
            f"</div>", unsafe_allow_html=True,
        )
    with col2:
        st.markdown(
            f"<div class='listing-card good'>"
            f"<span class='badge badge-best'>Bestseller</span>"
            f"<p style='font-weight:600; font-size:1rem; margin:8px 0 4px'>"
            f"Spice Kitchen's Smoky Chicken Dum Biryani</p>"
            f"<p style='color:{GRAY_400}'>Rs.249</p>"
            f"<p style='color:{GRAY_700}; margin-top:8px; font-size:0.9rem'>"
            f"Slow-cooked Hyderabadi-style dum biryani with tender chicken, "
            f"aromatic basmati rice, and our house-special smoky masala. "
            f"Served with raita and mirchi ka salan. Serves 1.</p>"
            f"</div>", unsafe_allow_html=True,
        )


# ========================================================
#  PAGE: Track Changes
# ========================================================
elif page == "Track Changes":
    st.markdown(f"<p class='section-hdr'>Track Changes</p>", unsafe_allow_html=True)
    st.markdown("## Growth Timeline")

    tracking = insights["change_tracking"]
    snapshots = tracking["snapshots"]
    imp = tracking["total_improvement"]

    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Search Rank", f"#{imp['search_rank']['to']}", delta=imp["search_rank"]["change"])
    col2.metric("Monthly Orders", f"{imp['monthly_orders']['to']}", delta=imp["monthly_orders"]["change"])
    col3.metric("Avg Order Value", f"Rs.{imp['avg_order_value']['to']}", delta=imp["avg_order_value"]["change"])
    col4.metric("Est. Revenue", f"Rs.{imp['estimated_monthly_revenue']['to']:,}", delta=imp["estimated_monthly_revenue"]["change"])

    st.markdown("####")

    snap_df = pd.DataFrame(snapshots)

    # Orders + AOV
    fig = go.Figure()
    fig.add_trace(go.Scatter(
        x=snap_df["date"], y=snap_df["monthly_orders"],
        mode="lines+markers", name="Monthly Orders",
        line=dict(color=ORANGE, width=3),
        marker=dict(size=7, color=ORANGE),
    ))
    fig.add_trace(go.Scatter(
        x=snap_df["date"], y=snap_df["avg_order_value"],
        mode="lines+markers", name="Avg Order Value (Rs.)",
        line=dict(color=CHARCOAL, width=2, dash="dot"),
        marker=dict(size=6, color=CHARCOAL),
        yaxis="y2",
    ))
    plotly_defaults(fig, 380)
    fig.update_layout(
        yaxis=dict(title="Monthly Orders"),
        yaxis2=dict(title="AOV (Rs.)", overlaying="y", side="right"),
        legend=dict(orientation="h", y=1.12),
    )
    st.plotly_chart(fig, use_container_width=True)

    # Rank
    fig2 = go.Figure(go.Scatter(
        x=snap_df["date"], y=snap_df["search_rank"],
        mode="lines+markers+text",
        text=[f"#{r}" for r in snap_df["search_rank"]],
        textposition="top center", textfont=dict(size=11, color=ORANGE),
        line=dict(color=ORANGE, width=3),
        marker=dict(size=8, color=ORANGE),
        fill="tozeroy", fillcolor=f"{ORANGE}10",
    ))
    plotly_defaults(fig2, 280)
    fig2.update_layout(
        yaxis=dict(autorange="reversed", title="Search Rank"),
        xaxis_title="",
    )
    st.plotly_chart(fig2, use_container_width=True)

    # Change log
    st.markdown(f"<p class='section-hdr'>Change Log</p>", unsafe_allow_html=True)
    for snap in snapshots:
        if snap["events"]:
            with st.expander(f"{snap['date']}  --  Rank #{snap['search_rank']}  |  {snap['monthly_orders']} orders"):
                for ev in snap["events"]:
                    st.markdown(f"- **{ev['action']}**  &rarr;  {ev['impact']}")


# ========================================================
#  PAGE: Review Insights
# ========================================================
elif page == "Review Insights":
    st.markdown(f"<p class='section-hdr'>Review Insights</p>", unsafe_allow_html=True)
    st.markdown("## 12,700 Real Partner Reviews")
    st.caption("Swiggy Partner App -- Google Play Store.  Real data, not simulated.")

    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Total Reviews", f"{len(reviews_df):,}")
    col2.metric("Avg Rating", f"{reviews_df['score'].mean():.2f}")
    col3.metric("% Negative (1-2 star)", f"{(reviews_df['score'] <= 2).mean()*100:.0f}%")
    col4.metric("Span", f"{reviews_df['at'].min().year} -- {reviews_df['at'].max().year}")

    st.markdown("####")

    col1, col2 = st.columns(2)
    with col1:
        st.markdown(f"<p class='section-hdr'>Rating Distribution</p>", unsafe_allow_html=True)
        rating_counts = reviews_df["score"].value_counts().sort_index()
        bar_colors = [RED, RED, AMBER, GREEN, GREEN]
        fig = go.Figure(go.Bar(
            x=rating_counts.index, y=rating_counts.values,
            marker_color=bar_colors,
            text=rating_counts.values, textposition="outside",
        ))
        plotly_defaults(fig, 300)
        fig.update_layout(xaxis_title="Stars", yaxis_title="Count")
        st.plotly_chart(fig, use_container_width=True)

    with col2:
        st.markdown(f"<p class='section-hdr'>Year-over-Year Trend</p>", unsafe_allow_html=True)
        rdf = reviews_df.copy()
        rdf["year"] = rdf["at"].dt.year
        yearly = rdf.groupby("year").agg(
            avg_rating=("score", "mean"), count=("score", "count"),
        ).reset_index()
        yearly = yearly[yearly["count"] >= 10]
        fig = go.Figure(go.Scatter(
            x=yearly["year"], y=yearly["avg_rating"],
            mode="lines+markers", line=dict(color=ORANGE, width=3),
            marker=dict(size=7, color=ORANGE),
        ))
        fig.add_hline(y=3.0, line_dash="dot", line_color=RED,
                      annotation_text="Critical threshold", annotation_font_color=RED)
        plotly_defaults(fig, 300)
        fig.update_layout(xaxis_title="Year", yaxis_title="Avg Rating")
        st.plotly_chart(fig, use_container_width=True)

    st.markdown("####")

    # Themes
    THEMES = {
        "Login / OTP": ["login", "otp", "log in", "sign in", "can't login", "unable to login"],
        "Payout / Payment": ["payout", "payment", "money", "deduction", "deducted", "commission", "charges", "settlement", "earning"],
        "App Crashes / Bugs": ["crash", "hang", "freeze", "bug", "slow", "lag", "not working", "not responding", "loading", "error", "stuck"],
        "Customer Support": ["support", "customer care", "helpline", "no response", "ticket", "complaint", "resolve", "poc", "team"],
        "Order / Delivery": ["order", "delivery", "cancel", "cancelled", "delayed", "late", "wrong order", "missing"],
        "UI / Usability": ["difficult", "confusing", "ui", "interface", "complicated", "user friendly", "menu", "navigate"],
    }

    theme_data = []
    for theme, kws in THEMES.items():
        pat = "|".join(re.escape(k) for k in kws)
        mask = reviews_df["content_lower"].str.contains(pat, regex=True)
        m = reviews_df[mask]
        neg_m = m[m["score"] <= 2]
        theme_data.append({
            "Theme": theme, "Mentions": len(m), "Negative": len(neg_m),
            "Avg Rating": round(m["score"].mean(), 2) if len(m) else 0,
            "Total Upvotes": neg_m["thumbsUpCount"].sum(),
        })
    theme_df = pd.DataFrame(theme_data).sort_values("Total Upvotes", ascending=False)

    st.markdown(f"<p class='section-hdr'>Pain Points by Shared Impact</p>", unsafe_allow_html=True)
    fig = go.Figure(go.Bar(
        x=theme_df["Theme"], y=theme_df["Total Upvotes"],
        marker_color=ORANGE, text=theme_df["Total Upvotes"],
        textposition="outside",
    ))
    plotly_defaults(fig, 380)
    fig.update_layout(yaxis_title="Total Upvotes (negative reviews)")
    st.plotly_chart(fig, use_container_width=True)
    st.dataframe(theme_df, use_container_width=True, hide_index=True)

    st.markdown("####")

    # Zomato
    st.markdown(f"<p class='section-hdr'>Competitive Sentiment</p>", unsafe_allow_html=True)
    st.markdown("##### Zomato Mentions")
    zmask = reviews_df["content_lower"].str.contains("zomato", regex=False)
    zr = reviews_df[zmask]

    col1, col2, col3 = st.columns(3)
    col1.metric("Mentions", f"{len(zr):,}")
    col2.metric("Avg Rating", f"{zr['score'].mean():.2f}")
    col3.metric("% Negative", f"{(zr['score'] <= 2).mean()*100:.0f}%")

    st.markdown(
        f"<div class='card card-critical'><h4>90% of Zomato mentions are negative</h4>"
        f"<p>Partners compare Swiggy unfavorably on app UX, partner support, and menu management features. "
        f"This signals churn risk -- and an opportunity for tools that bridge the gap.</p></div>",
        unsafe_allow_html=True,
    )

    st.markdown("####")

    # Churn
    st.markdown(f"<p class='section-hdr'>Churn Signals</p>", unsafe_allow_html=True)
    churn_phrases = {
        "\"Never again\" / \"Worst ever\"": ["never again", "worst ever", "worst app ever", "total waste"],
        "Warning others not to join": ["don't join", "don't register", "stay away", "beware", "fraud", "scam"],
        "Comparing unfavorably": ["zomato is better", "better than swiggy", "compared to zomato"],
        "Actively switching": ["switch to zomato", "shifting to zomato", "move to zomato", "left swiggy"],
    }
    churn_data = []
    for sig, phrases in churn_phrases.items():
        pat = "|".join(re.escape(p) for p in phrases)
        mask = reviews_df["content_lower"].str.contains(pat, regex=True)
        m = reviews_df[mask]
        churn_data.append({"Signal": sig, "Count": len(m), "Total Upvotes": m["thumbsUpCount"].sum()})
    churn_df = pd.DataFrame(churn_data).sort_values("Total Upvotes", ascending=False)
    st.dataframe(churn_df, use_container_width=True, hide_index=True)

    total_churn = churn_df["Count"].sum()

    st.markdown("####")
    st.markdown(ai_callout(
        "Why This Matters",
        f"<b>{total_churn} reviews ({total_churn*100//len(reviews_df)}%)</b> show active churn signals. "
        "The #1 theme: partners feel powerless -- they can't see competition, can't optimize listings, "
        "can't track what works. <b>MenuGPT</b> addresses this directly with competitive intelligence, "
        "listing optimization, and change tracking.",
    ), unsafe_allow_html=True)
