import streamlit as st
import pandas as pd
import plotly.express as px
import requests
import folium
import base64
import os
from dotenv import load_dotenv
from streamlit_folium import st_folium
from datetime import date, timedelta

# Load environment variables from a local .env file (if present)
load_dotenv()

# -------------------- Local asset helper --------------------
def _load_image_as_data_uri(relative_path, mime="image/webp"):
    """Read a local image next to this script and return a base64 data URI."""
    script_dir = os.path.dirname(os.path.abspath(__file__))
    image_path = os.path.join(script_dir, relative_path)
    with open(image_path, "rb") as f:
        encoded = base64.b64encode(f.read()).decode("utf-8")
    return f"data:{mime};base64,{encoded}"

st.set_page_config(
    page_title="ASTRA — Live NASA NEO Tracker",
    page_icon="☄️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# -------------------- Styling --------------------
st.markdown("""
<style>
.stApp {
    position: relative;
    overflow-x: hidden;
    background:
        radial-gradient(circle at 18% 20%, rgba(129, 92, 246, 0.22) 0%, transparent 24%),
        radial-gradient(circle at 82% 16%, rgba(52, 211, 235, 0.16) 0%, transparent 22%),
        radial-gradient(circle at 55% 78%, rgba(168, 85, 247, 0.14) 0%, transparent 30%),
        radial-gradient(circle at 30% 90%, rgba(59, 130, 246, 0.12) 0%, transparent 25%),
        linear-gradient(135deg, #02030d 0%, #080d24 38%, #110a2d 68%, #02030d 100%);
    background-attachment: fixed;
}

.stApp::before {
    content: "";
    position: fixed;
    inset: 0;
    pointer-events: none;
    z-index: 0;
    opacity: 0.9;
    background-image:
        radial-gradient(circle, rgba(255,255,255,1) 0 1.4px, transparent 2.2px),
        radial-gradient(circle, rgba(125,211,252,0.90) 0 1.2px, transparent 2px),
        radial-gradient(circle, rgba(196,181,253,0.88) 0 1.2px, transparent 2px),
        radial-gradient(circle, rgba(255,255,255,0.85) 0 1px, transparent 1.7px),
        radial-gradient(circle, rgba(103,232,249,0.75) 0 1px, transparent 1.6px),
        radial-gradient(circle, rgba(255,255,255,0.65) 0 0.8px, transparent 1.3px),
        radial-gradient(circle, rgba(167,139,250,0.55) 0 0.8px, transparent 1.3px);
    background-size:
        173px 173px, 257px 257px, 319px 319px,
        97px 97px, 137px 137px, 61px 61px, 89px 89px;
    background-position:
        18px 31px, 97px 141px, 211px 63px,
        44px 12px, 150px 88px, 22px 70px, 70px 20px;
    animation: starShimmer 4s ease-in-out infinite alternate;
}

.stApp .twinkle-layer {
    position: fixed;
    inset: 0;
    pointer-events: none;
    z-index: 0;
    background-image:
        radial-gradient(circle, rgba(255,255,255,1) 0 1.6px, transparent 2.4px),
        radial-gradient(circle, rgba(224,231,255,1) 0 1.4px, transparent 2.2px),
        radial-gradient(circle, rgba(165,243,252,1) 0 1.2px, transparent 2px);
    background-size: 211px 211px, 149px 149px, 277px 277px;
    background-position: 60px 90px, 130px 20px, 15px 200px;
    animation: starTwinkleFast 2.4s ease-in-out infinite alternate;
    mix-blend-mode: screen;
}

@keyframes starTwinkleFast {
    0%   { opacity: 0.15; }
    30%  { opacity: 0.95; }
    55%  { opacity: 0.25; }
    80%  { opacity: 0.85; }
    100% { opacity: 0.35; }
}

.stApp::after {
    content: "";
    position: fixed;
    inset: -20%;
    pointer-events: none;
    z-index: 0;
    background:
        radial-gradient(ellipse at 50% 50%, transparent 25%, rgba(99,102,241,0.08) 48%, transparent 68%),
        radial-gradient(ellipse at 30% 65%, rgba(56,189,248,0.06), transparent 35%),
        radial-gradient(ellipse at 75% 30%, rgba(168,85,247,0.07), transparent 35%);
    filter: blur(22px);
    animation: cosmicGlow 12s ease-in-out infinite alternate;
}

@keyframes starShimmer {
    0% {
        opacity: 0.42;
        transform: scale(1);
    }
    50% {
        opacity: 0.78;
    }
    100% {
        opacity: 0.58;
        transform: scale(1.015);
    }
}

@keyframes cosmicGlow {
    0% {
        opacity: 0.45;
        transform: translate3d(-1%, -1%, 0) scale(1);
    }
    50% {
        opacity: 0.72;
    }
    100% {
        opacity: 0.52;
        transform: translate3d(1%, 1%, 0) scale(1.04);
    }
}
.stApp > div {
    position: relative;
    z-index: 1;
}

[data-testid="stSidebar"] {
    background:
        radial-gradient(circle at 20% 10%, rgba(200, 210, 255, 0.25), transparent 30%),
        radial-gradient(circle at 80% 65%, rgba(220, 220, 255, 0.2), transparent 34%),
        linear-gradient(180deg, #f8f9fc 0%, #f0f2f9 48%, #e8ecf5 100%);
    border-right: 1px solid rgba(100, 150, 220, 0.15);
    height: auto !important;
    max-height: none !important;
    overflow: visible !important;
}

/* Remove sidebar's internal scroller so all content is visible without scrolling it */
[data-testid="stSidebar"] > div,
[data-testid="stSidebarUserContent"],
[data-testid="stSidebarContent"],
section[data-testid="stSidebar"] div[data-testid="stVerticalBlock"] {
    height: auto !important;
    max-height: none !important;
    overflow-y: visible !important;
    overflow: visible !important;
}

/* Tighten vertical spacing between sidebar elements so all content fits without scrolling */
[data-testid="stSidebar"] div[data-testid="stVerticalBlock"] {
    gap: 0.35rem !important;
}

[data-testid="stSidebar"] div[data-testid="stVerticalBlockBorderWrapper"] {
    margin: 0 !important;
}

[data-testid="stSidebar"] div[data-testid="stElementContainer"] {
    margin-bottom: 0 !important;
    padding-bottom: 0 !important;
}

[data-testid="stSidebar"] .stButton {
    margin-top: 0 !important;
    margin-bottom: 0 !important;
}

[data-testid="stSidebar"] .stButton button {
    padding-top: 0.35rem !important;
    padding-bottom: 0.35rem !important;
    margin: 0 !important;
}

[data-testid="stSidebar"] hr {
    margin-top: 0.5rem !important;
    margin-bottom: 0.5rem !important;
}

[data-testid="stSidebar"] div[data-testid="stMarkdownContainer"] {
    margin-bottom: 0 !important;
}

[data-testid="stSidebar"] div[data-testid="stMarkdownContainer"] p {
    margin-bottom: 0.2rem !important;
}

[data-testid="stSidebar"] [data-testid="stCaptionContainer"] {
    margin-top: 0 !important;
    margin-bottom: 0 !important;
}

[data-testid="stSidebar"] button {
    background:
        linear-gradient(135deg, rgba(15, 12, 45, 0.92) 0%, rgba(49, 26, 92, 0.85) 50%, rgba(20, 30, 70, 0.92) 100%);
    backdrop-filter: blur(14px);
    -webkit-backdrop-filter: blur(14px);
    color: #FFFFFF !important;
    border: 1px solid rgba(129, 92, 246, 0.35) !important;
    border-radius: 10px !important;
    transition: all 0.25s ease;
    box-shadow:
        0 4px 18px rgba(20, 10, 50, 0.4),
        inset 0 1px 0 rgba(255, 255, 255, 0.08);
}

[data-testid="stSidebar"] button:hover {
    background:
        linear-gradient(135deg, rgba(24, 19, 65, 0.96) 0%, rgba(66, 33, 120, 0.9) 50%, rgba(26, 40, 90, 0.96) 100%);
    border-color: rgba(129, 92, 246, 0.55) !important;
    color: #FFFFFF !important;
    box-shadow:
        0 0 18px rgba(76, 29, 149, 0.4),
        0 0 28px rgba(30, 58, 138, 0.3),
        inset 0 1px 0 rgba(255, 255, 255, 0.12);
    transform: translateY(-1px);
}

[data-testid="stSidebar"] button:focus {
    border-color: rgba(129, 92, 246, 0.65) !important;
    color: #FFFFFF !important;
    box-shadow: 0 0 0 2px rgba(76, 29, 149, 0.3), 0 0 18px rgba(30, 58, 138, 0.3);
}

[data-testid="stSidebar"] button p {
    color: #FFFFFF !important;
}

[data-testid="stSidebar"] h2 {
    color: #0B1F4D !important;
}

[data-testid="stSidebar"] h3 {
    color: #0B1F4D !important;
}

[data-testid="stSidebar"] h4 {
    color: #0B1F4D !important;
}

[data-testid="stSidebar"] p, [data-testid="stSidebar"] label {
    color: #0B1F4D !important;
}

[data-testid="stSidebar"] small {
    color: #0B1F4D !important;
}

/* Slightly larger, easier-to-read sidebar copy */
[data-testid="stSidebar"] div[data-testid="stMarkdownContainer"] p,
[data-testid="stSidebar"] label,
[data-testid="stSidebar"] [data-testid="stCaptionContainer"] p,
[data-testid="stSidebar"] .astra-tagline {
    font-size: 15.5px !important;
    line-height: 1.5 !important;
}

[data-testid="stSidebar"] h3, [data-testid="stSidebar"] h4 {
    font-size: 17px !important;
}

.astra-tagline {
    color: #0B1F4D !important;
    font-weight: 500;
    margin-top: -6px;
}

/* Unique gradient treatment reserved only for the ASTRA wordmark in the sidebar */
.astra-logo-text {
    background: linear-gradient(90deg, #2E1065 0%, #4C1D95 50%, #1E3A8A 100%);
    -webkit-background-clip: text;
    background-clip: text;
    -webkit-text-fill-color: transparent;
    color: transparent;
    letter-spacing: 0.5px;
}

.hero {
    padding: 28px 30px;
    border: 1px solid rgba(103, 232, 249, 0.28);
    border-radius: 22px;
    background:
        radial-gradient(circle at 12% 25%, rgba(99, 102, 241, 0.28) 0%, transparent 34%),
        radial-gradient(circle at 88% 20%, rgba(34, 211, 238, 0.18) 0%, transparent 30%),
        radial-gradient(circle at 65% 100%, rgba(168, 85, 247, 0.22) 0%, transparent 38%),
        linear-gradient(135deg, #111936 0%, #15113a 45%, #0b1830 100%);
    box-shadow:
        0 0 30px rgba(99, 102, 241, 0.10),
        inset 0 0 35px rgba(103, 232, 249, 0.035);
    margin-bottom: 22px;
}
.hero h1 { font-size: 42px; margin: 0; }
.hero p { color: #94a3b8; font-size: 17px; margin-top: 8px; }
.metric-card {
    padding: 18px 20px;
    border: 1px solid #26324a;
    border-radius: 16px;
    background: rgba(10,15,28,.82);
    min-height: 105px;
}
.metric-title { color:#94a3b8; font-size:14px; }
.metric-value { color:#f8fafc; font-size:29px; font-weight:700; margin-top:6px; }
.metric-sub { color:#64748b; font-size:12px; margin-top:4px; }
.section-title { font-size:23px; font-weight:700; margin:28px 0 10px; }
.info-box {
    padding:16px;
    border-radius:14px;
    border:1px solid rgba(11, 31, 77, 0.35);
    background: rgba(214, 228, 255, 0.65);
    color: #0B1F4D;
}


/* -------------------- Shooting Star Sky Animation -------------------- */
.stApp { overflow-x: hidden; }

[data-testid="stAppViewContainer"] {
    position: relative;
    z-index: 1;
}

[data-testid="stSidebar"] {
    position: relative;
    z-index: 5;
}

.space-animation {
    position: fixed;
    inset: 0;
    z-index: 0;
    pointer-events: none;
    overflow: hidden;
    background-image:
        radial-gradient(circle at 12% 18%, rgba(255,255,255,.70) 0 1px, transparent 1.5px),
        radial-gradient(circle at 31% 72%, rgba(103,232,249,.55) 0 1px, transparent 1.5px),
        radial-gradient(circle at 52% 24%, rgba(255,255,255,.65) 0 1px, transparent 1.5px),
        radial-gradient(circle at 73% 58%, rgba(167,139,250,.65) 0 1px, transparent 1.5px),
        radial-gradient(circle at 91% 13%, rgba(255,255,255,.65) 0 1px, transparent 1.5px),
        radial-gradient(circle at 84% 84%, rgba(103,232,249,.45) 0 1px, transparent 1.5px),
        radial-gradient(circle at 17% 91%, rgba(167,139,250,.45) 0 1px, transparent 1.5px);
}

.shooting-star {
    position: absolute;
    width: 140px;
    height: 2.5px;
    border-radius: 999px;
    opacity: 0;
    transform: rotate(-35deg);
    background: linear-gradient(90deg, transparent, rgba(255,255,255,1), rgba(103,232,249,.85));
    box-shadow:
        0 0 10px rgba(255,255,255,.9),
        0 0 22px rgba(103,232,249,.85),
        0 0 34px rgba(167,139,250,.5);
    animation: shooting-star-flight 6s linear infinite;
}

.shooting-star::before {
    content: "";
    position: absolute;
    right: -1px;
    top: 50%;
    width: 5px;
    height: 5px;
    border-radius: 50%;
    background: #ffffff;
    transform: translateY(-50%);
    box-shadow: 0 0 10px 3px rgba(255,255,255,.95), 0 0 20px 6px rgba(103,232,249,.6);
}

.star-1  { top: 6%;  left: 4%;  animation-delay: 0s;    animation-duration: 6s;   width: 150px; }
.star-2  { top: 14%; left: 55%; animation-delay: 1.3s;  animation-duration: 7s;   width: 100px; }
.star-3  { top: 24%; left: 20%; animation-delay: 2.6s;  animation-duration: 6.5s; width: 130px; }
.star-4  { top: 33%; left: 70%; animation-delay: 0.7s;  animation-duration: 8s;   width: 90px; }
.star-5  { top: 42%; left: 10%; animation-delay: 4.1s;  animation-duration: 7.2s; width: 160px; }
.star-6  { top: 50%; left: 85%; animation-delay: 2s;    animation-duration: 6.8s; width: 110px; }
.star-7  { top: 58%; left: 38%; animation-delay: 5.3s;  animation-duration: 7.6s; width: 140px; }
.star-8  { top: 66%; left: 62%; animation-delay: 3.4s;  animation-duration: 6.2s; width: 95px; }
.star-9  { top: 74%; left: 15%; animation-delay: 6.1s;  animation-duration: 8.4s; width: 125px; }
.star-10 { top: 82%; left: 78%; animation-delay: 1.8s;  animation-duration: 7.8s; width: 105px; }
.star-11 { top: 88%; left: 46%; animation-delay: 4.7s;  animation-duration: 6.6s; width: 150px; }
.star-12 { top: 20%; left: 92%; animation-delay: 3.9s;  animation-duration: 7.4s; width: 85px; }

@keyframes shooting-star-flight {
    0% { opacity: 0; transform: translate3d(0, 0, 0) rotate(-35deg) scaleX(.5); }
    6% { opacity: 1; }
    26% { opacity: .85; transform: translate3d(220px, 155px, 0) rotate(-35deg) scaleX(1); }
    36%, 100% { opacity: 0; transform: translate3d(440px, 310px, 0) rotate(-35deg) scaleX(.65); }
}

</style>
""", unsafe_allow_html=True)

st.markdown("""
<div class="space-animation" aria-hidden="true">
    <div class="twinkle-layer"></div>
    <span class="shooting-star star-1"></span>
    <span class="shooting-star star-2"></span>
    <span class="shooting-star star-3"></span>
    <span class="shooting-star star-4"></span>
    <span class="shooting-star star-5"></span>
    <span class="shooting-star star-6"></span>
    <span class="shooting-star star-7"></span>
    <span class="shooting-star star-8"></span>
    <span class="shooting-star star-9"></span>
    <span class="shooting-star star-10"></span>
    <span class="shooting-star star-11"></span>
    <span class="shooting-star star-12"></span>
</div>
""", unsafe_allow_html=True)
#CSS
# -------------------- Plotly Space Theme --------------------
# Dark blue-violet palette for the chart areas to match the app's deep-space aesthetic.
PLOT_BG = "#0B1026"       # deep navy plot background
PLOT_PAPER = "#120B2B"    # deep violet outer chart background
PLOT_GRID = "#2D3B67"     # subtle blue-violet grid lines
PLOT_TEXT = "#E2E8F0"     # light text for dark theme
PLOT_CYAN = "#67E8F9"
PLOT_PURPLE = "#A78BFA"
PLOT_BLUE = "#60A5FA"
PLOT_RED = "#F87171"
PLOT_GREEN = "#34D399"

def apply_space_chart_theme(fig, height=390):
    fig.update_layout(
        template="plotly_dark",
        height=height,
        paper_bgcolor=PLOT_PAPER,
        plot_bgcolor=PLOT_BG,
        font=dict(color=PLOT_TEXT),
        title_font=dict(color=PLOT_TEXT, size=18),
        legend=dict(
            bgcolor="rgba(18,11,43,0.75)",
            bordercolor="rgba(167,139,250,0.5)",
            borderwidth=1
        ),
        margin=dict(l=55, r=25, t=65, b=55)
    )
    fig.update_xaxes(
        gridcolor=PLOT_GRID,
        zerolinecolor=PLOT_GRID,
        linecolor="#7C8DB5",
        tickfont=dict(color="#E2E8F0"),
        title_font=dict(color=PLOT_TEXT)
    )
    fig.update_yaxes(
        gridcolor=PLOT_GRID,
        zerolinecolor=PLOT_GRID,
        linecolor="#7C8DB5",
        tickfont=dict(color="#E2E8F0"),
        title_font=dict(color=PLOT_TEXT)
    )
    return fig


# -------------------- NASA API --------------------
NASA_FEED_URL = "https://api.nasa.gov/neo/rest/v1/feed"

# NASA API key is read from the environment (see .env / .env.example).
# Falls back to NASA's public DEMO_KEY if none is set, which has much lower request limits.
NASA_API_KEY = os.getenv("NASA_API_KEY", "DEMO_KEY")

@st.cache_data(ttl=900, show_spinner=False)
def fetch_neo_data(start_date, end_date):
    params = {
        "start_date": start_date,
        "end_date": end_date,
        "api_key": NASA_API_KEY
    }

    response = requests.get(NASA_FEED_URL, params=params, timeout=30)
    response.raise_for_status()
    payload = response.json()

    records = []

    for day, objects in payload.get("near_earth_objects", {}).items():
        for obj in objects:
            approaches = obj.get("close_approach_data", [])

            # Use the Earth close-approach record for the selected feed date.
            approach = approaches[0] if approaches else {}

            diameter = obj.get("estimated_diameter", {}).get("kilometers", {})
            diameter_min = diameter.get("estimated_diameter_min")
            diameter_max = diameter.get("estimated_diameter_max")

            records.append({
                "name": obj.get("name"),
                "id": obj.get("id"),
                "date": day,
                "absolute_magnitude": obj.get("absolute_magnitude_h"),
                "diameter_min_km": diameter_min,
                "diameter_max_km": diameter_max,
                "hazardous": obj.get("is_potentially_hazardous_asteroid", False),
                "approach_date": approach.get("close_approach_date"),
                "distance_km": (
                    float(approach["miss_distance"]["kilometers"])
                    if approach.get("miss_distance", {}).get("kilometers")
                    else None
                ),
                "distance_lunar": (
                    float(approach["miss_distance"]["lunar"])
                    if approach.get("miss_distance", {}).get("lunar")
                    else None
                ),
                "velocity_km_s": (
                    float(approach["relative_velocity"]["kilometers_per_second"])
                    if approach.get("relative_velocity", {}).get("kilometers_per_second")
                    else None
                ),
                "orbiting_body": approach.get("orbiting_body", "Earth"),
                "nasa_jpl_url": obj.get("nasa_jpl_url"),
            })

    df = pd.DataFrame(records)

    if not df.empty:
        df["date"] = pd.to_datetime(df["date"])
        df["diameter_mid_km"] = (
            df["diameter_min_km"] + df["diameter_max_km"]
        ) / 2
        df["distance_km"] = pd.to_numeric(df["distance_km"], errors="coerce")
        df["velocity_km_s"] = pd.to_numeric(df["velocity_km_s"], errors="coerce")
        df = df.sort_values("distance_km", na_position="last").reset_index(drop=True)

    return df, payload.get("element_count", len(records))

# FEATURE SEARCH: sidebar navigation and page routing
#SIDEBAR_CODE
# -------------------- Sidebar --------------------
if "page" not in st.session_state:
    st.session_state.page = "Home"

astra_logo_uri = _load_image_as_data_uri("astra_logo.png", mime="image/png")
st.sidebar.markdown(f"""
<div style="display:flex; align-items:center; gap:10px; margin-bottom:10px;">
    <img src="{astra_logo_uri}" alt="ASTRA logo" style="height:72px; width:auto; display:block;">
    <span class="astra-logo-text" style="font-size:38px; font-weight:800;">ASTRA</span>
</div>
""", unsafe_allow_html=True)
st.sidebar.markdown(
    '<p class="astra-tagline">Live NASA Near-Earth Object Dashboard</p>',
    unsafe_allow_html=True
)
#DATES
# -------------------- Date Range (past + up to 7 days ahead) --------------------
# Users may select ANY historical date, including dates from previous
# months and previous years, as well as up to 7 days into the future.
# NASA NeoWs supports a maximum 7-day inclusive feed range regardless of
# whether that window sits in the past, present, or near future.
today = date.today()
max_selectable_date = today + timedelta(days=7)  # allow selection up to 7 days ahead of today

# By default, load the latest 7-day window ending today.
default_start = today - timedelta(days=6)
default_end = today

start = st.sidebar.date_input(
    "Start date",
    value=default_start,
    min_value=date(1900, 1, 1),
    max_value=max_selectable_date,
    help="Any past date, today, or up to 7 days ahead."
)

end = st.sidebar.date_input(
    "End date",
    value=default_end,
    min_value=date(1900, 1, 1),
    max_value=max_selectable_date,
    help="Any past date, today, or up to 7 days ahead."
)

if end < start:
    st.sidebar.error("End date must be on or after the start date.")
    st.stop()

# NASA NeoWs Feed allows a maximum of 7 consecutive calendar days.
if (end - start).days > 6:
    st.sidebar.error("Please select a maximum of 7 consecutive days.")
    st.stop()

load = st.sidebar.button("Load NASA data", use_container_width=True)

st.sidebar.divider()
st.sidebar.markdown("### 🧭 Navigation")

# FEATURE SEARCH: home page, dashboard, NEO explorer, analytics, and satellite map navigation
# Home is a dedicated landing page; the four buttons below are the application modules.
if st.sidebar.button("Home", use_container_width=True):
    st.session_state.page = "Home"

st.sidebar.markdown("#### 🛠️ ASTRA Modules")
for module_name, icon in [
    ("Dashboard", ""),
    ("NEO Explorer", ""),
    ("Analytics", ""),
    ("Satellite Map", ""),
]:
    if st.sidebar.button(f"{module_name}", key=f"nav_{module_name}", use_container_width=True):
        st.session_state.page = module_name

st.sidebar.divider()
st.sidebar.caption("LIVE DATA SOURCE")
st.sidebar.write("NASA NeoWs · JPL Asteroid Team")

page = st.session_state.get("page", "Home")

# FEATURE SEARCH: home landing page
# -------------------- Main Home Page --------------------
if page == "Home":
    # Keep the Home title/tagline visually identical to the Dashboard header.
    astra_logo_uri = _load_image_as_data_uri("astra_logo.png", mime="image/png")
    #st.markdown("## Home page: ASTRA overview and module entry", unsafe_allow_html=True)
    st.markdown(f"""
    <div class="hero">
        <div style="display:flex; align-items:center; gap:16px;">
            <img src="{astra_logo_uri}" alt="ASTRA logo" style="height:82px; width:auto; display:block;">
            <h1 style="margin:0;">ASTRA</h1>
        </div>
        <p>LIVE NASA Near-Earth Object Intelligence · Track · Analyze · Visualize</p>
    </div>
    """, unsafe_allow_html=True)

    # Divider separating the header from the NASA space image.
    st.markdown(
        '<div style="height:1px; background:#26324a; margin:0 0 22px 0;"></div>',
        unsafe_allow_html=True
    )

    hero_image_uri = _load_image_as_data_uri("neowise-pia17254-full.webp")
    st.markdown(f"""
    <div style="width:100%; overflow:hidden; border-radius:16px; border:1px solid #26324a;">
        <img
            src="{hero_image_uri}"
            alt="NASA WISE spacecraft observing Comet NEOWISE"
            style="width:100%; display:block;"
        >
    </div>
    """, unsafe_allow_html=True)

    st.markdown("""
    <div class="info-box" style="margin-top:22px; text-align:center;">
        Select one of the four ASTRA modules from the sidebar to explore live NASA data.
        <br><br>
        <b>Dashboard</b> · <b>NEO Explorer</b> · <b>Analytics</b> · <b>Satellite Map</b>
    </div>
    """, unsafe_allow_html=True)
    st.stop()

# FEATURE SEARCH: NASA data loading and API fetch
# -------------------- NASA Data Loading --------------------
if "loaded" not in st.session_state:
    st.session_state.loaded = False

should_load = load or not st.session_state.loaded

if should_load:
    with st.spinner("Contacting NASA NeoWs..."):
        try:
            df, element_count = fetch_neo_data(
                start.isoformat(),
                end.isoformat(),
            )
            st.session_state.df = df
            st.session_state.element_count = element_count
            st.session_state.api_error = None
            st.session_state.loaded = True
        except requests.HTTPError as e:
            message = e.response.text if e.response is not None else str(e)
            st.session_state.api_error = f"NASA API returned an HTTP error: {message}"
        except requests.RequestException as e:
            st.session_state.api_error = f"Could not reach NASA API: {e}"
        except Exception as e:
            st.session_state.api_error = f"Unexpected error: {e}"

if st.session_state.get("api_error"):
    st.error(st.session_state.api_error)
    st.info(
        "If DEMO_KEY reaches NASA's request limit, add your own NASA API key to the "
        ".env file as NASA_API_KEY=your_key_here."
    )
    st.stop()

df = st.session_state.get("df", pd.DataFrame())

if df.empty:
    st.warning("NASA returned no NEO records for the selected date range.")
    st.stop()

# -------------------- Module Header --------------------
astra_logo_uri_module = _load_image_as_data_uri("astra_logo.png", mime="image/png")
st.markdown(f"""
<div class="hero">
    <div style="display:flex; align-items:center; gap:16px;">
        <img src="{astra_logo_uri_module}" alt="ASTRA logo" style="height:82px; width:auto; display:block;">
        <h1 style="margin:0;">ASTRA</h1>
    </div>
    <p>LIVE NASA Near-Earth Object Intelligence · Track · Analyze · Visualize</p>
</div>
""", unsafe_allow_html=True)

st.caption(
    f"Live NASA NeoWs data · {start.strftime('%d %b %Y')} → {end.strftime('%d %b %Y')} · "
    f"{len(df)} objects loaded"
)

# FEATURE SEARCH: dashboard metrics, closest approaches, and quick analysis
# -------------------- Dashboard --------------------
if page == "Dashboard":
    st.markdown("## Dashboard: live NEO overview and closest approach metrics", unsafe_allow_html=True)
    closest = df.loc[df["distance_km"].idxmin()]
    hazardous_count = int(df["hazardous"].sum())
    avg_speed = df["velocity_km_s"].mean()

    c1, c2, c3, c4 = st.columns(4)
#NEAR OBJECTS
    cards = [
        ("NEAR-EARTH OBJECTS", f"{len(df)}", "Live NASA records"),
        ("POTENTIALLY HAZARDOUS", f"{hazardous_count}", "NASA classification"),
        ("CLOSEST APPROACH", f"{closest['distance_km']:,.0f} km", closest["name"]),
        ("AVG. RELATIVE SPEED", f"{avg_speed:.1f} km/s", "Across loaded objects")
    ]

    for col, (title, value, sub) in zip([c1,c2,c3,c4], cards):
        with col:
            st.markdown(
                f'<div class="metric-card"><div class="metric-title">{title}</div>'
                f'<div class="metric-value">{value}</div>'
                f'<div class="metric-sub">{sub}</div></div>',
                unsafe_allow_html=True
            )

    st.markdown('<div class="section-title">📊 Live NEO Analysis</div>', unsafe_allow_html=True)

    left, right = st.columns(2)
#GRAPH_1 => BAR CHART
    with left:
        plot_df = df.nsmallest(10, "distance_km")
        fig = px.bar(
            plot_df,
            x="name",
            y="distance_km",
            title="Closest Earth approaches",
            labels={"name": "NEO", "distance_km": "Distance (km)"}
        )
        fig.update_traces(
            marker=dict(color=PLOT_PURPLE, line=dict(color="#d8ccff", width=1))
        )
        apply_space_chart_theme(fig, height=390)
        st.plotly_chart(fig, use_container_width=True)
#GRAPH_2 => SCATTER PLOT
    with right:
        fig = px.scatter(
    df,
    x="distance_km",
    y="velocity_km_s",
    size="diameter_mid_km",
    color="hazardous",
    hover_name="name",

    # Space-themed contrasting colors
    color_discrete_map={
        True: "#8B5CF6",   # Cosmic purple
        False: "#38BDF8"   # Space blue
    },

    title="Distance vs relative velocity",

    labels={
        "distance_km": "Distance (km)",
        "velocity_km_s": "Velocity (km/s)",
        "hazardous": "Potentially hazardous"
    }
)

# Make ALL chart text white
        fig.update_layout(
            title_font_color="white",
            font=dict(color="white"),  #changed the colour of it

            # Legend text
            legend=dict(
                font=dict(color="white"),
                title_font=dict(color="white")
            ),

            # Axis text
            xaxis=dict(
                title_font=dict(color="white"),
                tickfont=dict(color="white")
            ),
            yaxis=dict(
                title_font=dict(color="white"),
                tickfont=dict(color="white")
            )
        )
        fig.update_traces(
            marker=dict(line=dict(color="#eef2ff", width=1), opacity=0.88)
        )
        apply_space_chart_theme(fig, height=390)
        st.plotly_chart(fig, use_container_width=True)

    st.markdown('<div class="section-title">🚨 Closest Approaches</div>', unsafe_allow_html=True)

    display = df.nsmallest(8, "distance_km").copy()
    display["date"] = display["date"].dt.strftime("%d %b %Y")
    display["distance_km"] = display["distance_km"].map(lambda x: f"{x:,.0f}")
    display["velocity_km_s"] = display["velocity_km_s"].map(lambda x: f"{x:.2f}")
    display["diameter_mid_km"] = display["diameter_mid_km"].map(
        lambda x: f"{x:.3f}" if pd.notna(x) else "N/A"
    )

    st.dataframe(
        display[
            ["name","date","distance_km","distance_lunar",
             "velocity_km_s","diameter_mid_km","hazardous"]
        ],
        use_container_width=True,
        hide_index=True
    )

# FEATURE SEARCH: NEO Explorer filter, selection, and object details
# -------------------- Explorer --------------------
elif page == "NEO Explorer":
    st.markdown('<div class="section-title">🔎 Live NEO Explorer</div>', unsafe_allow_html=True)
    st.markdown("### Explorer: filter objects, inspect asteroid details, and compare close approaches", unsafe_allow_html=True)
#applying filters
    max_distance = st.slider(
        "Maximum Earth distance (km)",
        min_value=100_000,
        max_value=max(10_000_000, int(df["distance_km"].max())),
        value=min(8_000_000, int(df["distance_km"].max())),
        step=100_000
    )

    hazardous_only = st.checkbox("Show potentially hazardous objects only")

    filtered = df[df["distance_km"] <= max_distance].copy()

    if hazardous_only:
        filtered = filtered[filtered["hazardous"]]

    st.write(f"**{len(filtered)} objects** match your filters.")

    st.dataframe(
        filtered[
            ["name","date","distance_km","distance_lunar",
             "velocity_km_s","diameter_min_km","diameter_max_km","hazardous"]
        ].sort_values("distance_km"),
        use_container_width=True,
        hide_index=True
    )

    if not filtered.empty:
        selected = st.selectbox("Select an NEO", filtered["name"].tolist())
        row = filtered[filtered["name"] == selected].iloc[0]

        a, b, c = st.columns(3)
        a.metric("Closest approach", f"{row.distance_km:,.0f} km")
        b.metric("Relative velocity", f"{row.velocity_km_s:.2f} km/s")
        c.metric(
            "Estimated diameter",
            f"{row.diameter_min_km:.3f}–{row.diameter_max_km:.3f} km"
            if pd.notna(row.diameter_min_km) else "N/A"
        )

        if row.hazardous:
            st.warning("⚠️ NASA classifies this asteroid as potentially hazardous.")
        else:
            st.success("✓ NASA does not classify this asteroid as potentially hazardous.")

        st.write("**NASA/JPL object ID:**", row.id)
        st.write("**Absolute magnitude:**", row.absolute_magnitude)

        # Brief human-readable description based on the live NASA NeoWs record.
        hazard_text = (
            "NASA classifies it as potentially hazardous."
            if row.hazardous
            else
            "NASA does not classify it as potentially hazardous."
        )
        description = (
            f"About {row['name']} — This Near-Earth Object (NEO) is an asteroid "
            f"tracked by NASA's Jet Propulsion Laboratory. Its estimated diameter is "
            f"{row.diameter_min_km:.3f}–{row.diameter_max_km:.3f} km, and its selected "
            f"close approach is about {row.distance_km:,.0f} km from Earth. "
            f"{hazard_text}"
        )
        st.markdown(
            f'<div class="info-box">{description}</div>',
            unsafe_allow_html=True
        )

        if row.nasa_jpl_url:
            st.link_button("Open NASA/JPL object page", row.nasa_jpl_url)

# FEATURE SEARCH: analytics charts for distance, velocity, and size
# -------------------- Analytics --------------------
elif page == "Analytics":
    st.markdown('<div class="section-title">📈 NASA Data Analytics</div>', unsafe_allow_html=True)
    st.markdown("### Analytics: trend, velocity, and size analysis", unsafe_allow_html=True)

    tab1, tab2, tab3 = st.tabs(["Distance Trend", "Velocity", "Size"])

    with tab1:
        daily = (
            df.groupby("date", as_index=False)["distance_km"]
            .mean()
            .sort_values("date")
        )
#GRAPH_3 => LINE CHART
        fig = px.line(
            daily,
            x="date",
            y="distance_km",
            markers=True,
            title="Average NEO close-approach distance by date",
            labels={"date":"Date", "distance_km":"Average distance (km)"}
        )
        fig.update_traces(
            line=dict(width=3, color=PLOT_CYAN),
            marker=dict(size=9, color=PLOT_CYAN, line=dict(color="#d9fbff", width=1))
        )
        apply_space_chart_theme(fig, height=450)
        st.plotly_chart(fig, use_container_width=True)
#GRAPH_4 => SCATTER PLOT
    with tab2:
        fig = px.scatter(
            df,
            x="velocity_km_s",
            y="distance_km",
            color="hazardous",
            size="diameter_mid_km",
            hover_name="name",
            color_discrete_map={
                True: PLOT_RED,
                False: PLOT_GREEN
            },
            title="Relative velocity vs Earth distance",
            labels={
                "velocity_km_s":"Relative velocity (km/s)",
                "distance_km":"Distance (km)",
                "hazardous":"Potentially hazardous"
            }
        )
        fig.update_traces(
            marker=dict(
                line=dict(color="#eef2ff", width=1),
                opacity=0.88
            )
        )
        apply_space_chart_theme(fig, height=450)
        st.plotly_chart(fig, use_container_width=True)
#GRAPH_5 => HISTOGRAM
    with tab3:
        size_df = df.dropna(subset=["diameter_mid_km"])
        fig = px.histogram(
            size_df,
            x="diameter_mid_km",
            nbins=12,
            title="Estimated NEO diameter distribution",
            labels={"diameter_mid_km":"Estimated diameter (km)"}
        )
        fig.update_traces(
            marker=dict(color=PLOT_PURPLE, line=dict(color="#e5ddff", width=1))
        )
        apply_space_chart_theme(fig, height=450)
        st.plotly_chart(fig, use_container_width=True)

# FEATURE SEARCH: satellite map and observation location
# -------------------- Satellite Map --------------------
elif page == "Satellite Map":
    st.markdown('<div class="section-title">🛰️ Earth Satellite View</div>', unsafe_allow_html=True)
    st.markdown("### Satellite Map: Earth observation layer and global city view", unsafe_allow_html=True)

    st.markdown(
        '<div class="info-box">The NASA NeoWs asteroid feed gives close-approach '
        'and orbital information, not ordinary latitude/longitude positions for '
        'asteroids on Earth. This map is therefore the Earth observation layer '
        'of ASTRA rather than an asteroid-position map.</div>',
        unsafe_allow_html=True
    )

    locations = {
        # India
        "Bengaluru, India": (12.9716, 77.5946),
        "New Delhi, India": (28.6139, 77.2090),
        "Mumbai, India": (19.0760, 72.8777),
        "Hyderabad, India": (17.3850, 78.4867),
        "Chennai, India": (13.0827, 80.2707),
        "Kolkata, India": (22.5726, 88.3639),

        # Asia
        "Tokyo, Japan": (35.6762, 139.6503),
        "Beijing, China": (39.9042, 116.4074),
        "Singapore": (1.3521, 103.8198),
        "Seoul, South Korea": (37.5665, 126.9780),
        "Dubai, UAE": (25.2048, 55.2708),
        "Bangkok, Thailand": (13.7563, 100.5018),
        "Jakarta, Indonesia": (-6.2088, 106.8456),
        "Bali, Indonesia": (-8.4095, 115.1889),
        "Manila, Philippines": (14.5995, 120.9842),
        "Ho Chi Minh City, Vietnam": (10.8231, 106.6297),
        "Karachi, Pakistan": (24.8607, 67.0011),

        # Europe
        "London, UK": (51.5074, -0.1278),
        "Paris, France": (48.8566, 2.3522),
        "Berlin, Germany": (52.5200, 13.4050),
        "Rome, Italy": (41.9028, 12.4964),
        "Moscow, Russia": (55.7558, 37.6173),
        "Istanbul, Turkey": (41.0082, 28.9784),
        "Madrid, Spain": (40.4168, -3.7038),
        "Amsterdam, Netherlands": (52.3676, 4.9041),
        "Lisbon, Portugal": (38.7223, -9.1393),
        "Athens, Greece": (37.9838, 23.7275),
        "Warsaw, Poland": (52.2297, 21.0122),

        # North America
        "New York, USA": (40.7128, -74.0060),
        "Los Angeles, USA": (34.0522, -118.2437),
        "Toronto, Canada": (43.6532, -79.3832),
        "Mexico City, Mexico": (19.4326, -99.1332),
        "Chicago, USA": (41.8781, -87.6298),
        "Miami, USA": (25.7617, -80.1918),
        "Vancouver, Canada": (49.2827, -123.1207),
        "Honolulu, USA": (21.3069, -157.8583),

        # South America
        "São Paulo, Brazil": (-23.5505, -46.6333),
        "Buenos Aires, Argentina": (-34.6037, -58.3816),
        "Bogotá, Colombia": (4.7110, -74.0721),
        "Lima, Peru": (-12.0464, -77.0428),

        # Africa
        "Cairo, Egypt": (30.0444, 31.2357),
        "Cape Town, South Africa": (-33.9249, 18.4241),
        "Nairobi, Kenya": (-1.2921, 36.8219),
        "Johannesburg, South Africa": (-26.2041, 28.0473),
        "Algiers, Algeria": (36.7538, 3.0588),
        "Lagos, Nigeria": (6.5244, 3.3792),

        # Oceania
        "Sydney, Australia": (-33.8688, 151.2093),
        "Auckland, New Zealand": (-36.8509, 174.7645),
        "Melbourne, Australia": (-37.8136, 144.9631),
        "Hobart, Australia": (-42.8821, 147.3274)
    }

    selected_location = st.selectbox(
        "Observation location",
        list(locations.keys())
    )

    lat, lon = locations[selected_location]

    m = folium.Map(
        location=[lat, lon],
        zoom_start=5,
        tiles=None,
        control_scale=True
    )

    folium.TileLayer(
        tiles="https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{z}/{y}/{x}",
        attr="Esri",
        name="Satellite imagery"
    ).add_to(m)

    folium.Marker(
        [lat, lon],
        tooltip=selected_location,
        popup=f"Observation location: {selected_location}",
        icon=folium.Icon(icon="eye", prefix="fa")
    ).add_to(m)

    folium.Circle(
        [lat, lon],
        radius=150000,
        tooltip="Example observation region",
        fill=True
    ).add_to(m)

    folium.LayerControl().add_to(m)

    st_folium(m, width=None, height=560)

    st.caption(
        "Satellite imagery layer: Esri World Imagery. The asteroid statistics "
        "shown elsewhere on the dashboard come directly from NASA NeoWs."
    )