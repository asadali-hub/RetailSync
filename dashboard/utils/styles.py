
import streamlit as st


def apply_styles():
    css = """
    /* =====================================
       RETAILSYNC PREMIUM DARK BURGUNDY THEME
    ===================================== */

    :root {
        --bg-primary: #09070b;
        --bg-secondary: #100b12;
        --bg-card: rgba(22, 15, 24, 0.94);
        --bg-card-hover: rgba(34, 17, 29, 0.96);
        --accent: #ef244b;
        --accent-dark: #a50932;
        --text-primary: #ffffff;
        --text-secondary: #c5b8c5;
        --border: rgba(239, 36, 75, 0.24);
    }

    /* =====================================
       MAIN BACKGROUND
    ===================================== */

    .stApp {
        background:
            radial-gradient(
                ellipse at 10% 0%,
                rgba(105, 10, 40, 0.16),
                transparent 38%
            ),
            radial-gradient(
                ellipse at 90% 20%,
                rgba(65, 15, 55, 0.10),
                transparent 38%
            ),
            linear-gradient(
                135deg,
                #09070b 0%,
                #100a12 50%,
                #08070b 100%
            );
        color: var(--text-primary);
    }

    /* Header */

    [data-testid="stHeader"] {
        background: rgba(9, 7, 11, 0.88);
        backdrop-filter: blur(18px);
    }

    /* Main content */

    .block-container {
        max-width: 1450px;
        padding-top: 2rem;
        padding-bottom: 3rem;
    }

    /* =====================================
       SIDEBAR
    ===================================== */

    [data-testid="stSidebar"] {
        background:
            radial-gradient(
                circle at 20% 0%,
                rgba(150, 15, 55, 0.10),
                transparent 38%
            ),
            linear-gradient(
                180deg,
                #171019 0%,
                #100c13 55%,
                #09070c 100%
            );
        border-right: 1px solid rgba(239, 36, 75, 0.22);
    }

    [data-testid="stSidebar"] > div {
        background: transparent;
    }

    [data-testid="stSidebar"] p,
    [data-testid="stSidebar"] label {
        color: #d8cbd5;
    }

    
    /* =====================================
       PREMIUM SIDEBAR NAVIGATION
    ===================================== */

    [data-testid="stSidebar"] [data-testid="stRadio"] > label {
        color: #eadde7 !important;
        font-weight: 700;
        letter-spacing: 1px;
        font-size: 0.78rem;
        margin-bottom: 12px;
    }

    [data-testid="stSidebar"] [role="radiogroup"] {
        gap: 10px;
    }

    [data-testid="stSidebar"] [role="radiogroup"] label {
        position: relative;
        display: flex;
        align-items: center;
        background: rgba(255, 255, 255, 0.018);
        border: 1px solid rgba(255, 255, 255, 0.035);
        border-radius: 13px;
        padding: 11px 13px;
        transition:
            background 0.25s ease,
            border-color 0.25s ease,
            box-shadow 0.25s ease,
            transform 0.25s ease;
    }

    [data-testid="stSidebar"] [role="radiogroup"] label:hover {
        background: rgba(239, 36, 75, 0.10);
        border-color: rgba(239, 36, 75, 0.40);
        transform: translateX(3px);
        box-shadow: 0 4px 16px rgba(165, 9, 50, 0.12);
    }

    [data-testid="stSidebar"] [role="radiogroup"] label:has(input:checked) {
        background: linear-gradient(
            110deg,
            rgba(239, 36, 75, 0.25),
            rgba(100, 8, 35, 0.17)
        );
        border-color: rgba(239, 36, 75, 0.65);
        box-shadow:
            0 4px 18px rgba(165, 9, 50, 0.20),
            inset 3px 0 0 #ef244b;
    }

    [data-testid="stSidebar"] [role="radiogroup"] label:has(input:checked):hover {
        transform: translateX(3px);
        box-shadow:
            0 6px 22px rgba(165, 9, 50, 0.24),
            inset 3px 0 0 #ff4268;
    }

    [data-testid="stSidebar"] [role="radiogroup"] label:focus-within {
        outline: 2px solid rgba(239, 36, 75, 0.55);
        outline-offset: 2px;
    }


    /* =====================================
       TYPOGRAPHY
    ===================================== */

    h1, h2, h3 {
        color: #ffffff !important;
        font-weight: 750 !important;
        letter-spacing: -0.5px;
    }

    p, label {
        color: #d0c6d0;
    }

    /* =====================================
       INPUT FIELDS
    ===================================== */

    input, textarea {
        border-radius: 12px !important;
        color: #ffffff !important;
    }

    [data-baseweb="input"],
    [data-baseweb="select"] {
        background: rgba(18, 13, 21, 0.96);
        border-radius: 12px;
        border-color: rgba(239, 36, 75, 0.22);
    }

    [data-baseweb="input"]:focus-within,
    [data-baseweb="select"]:focus-within {
        border-color: rgba(239, 36, 75, 0.75);
        box-shadow: 0 0 0 2px rgba(239, 36, 75, 0.10);
    }

    /* =====================================
       BUTTONS
    ===================================== */

    button[kind="primary"] {
        background: linear-gradient(
            110deg,
            #e91e46,
            #94082e
        ) !important;
        border: 1px solid rgba(255, 255, 255, 0.10) !important;
        border-radius: 12px !important;
        color: white !important;
        font-weight: 700 !important;
        transition: all 0.25s ease !important;
        box-shadow: 0 5px 18px rgba(165, 9, 50, 0.20);
    }

    button[kind="primary"]:hover {
        background: linear-gradient(
            110deg,
            #ff3158,
            #b20b3b
        ) !important;
        transform: translateY(-2px);
        box-shadow: 0 8px 24px rgba(239, 36, 75, 0.28);
    }

    button[kind="secondary"] {
        border-radius: 11px !important;
        border: 1px solid rgba(239, 36, 75, 0.25) !important;
        background: rgba(22, 15, 24, 0.90) !important;
        color: #f5eaf0 !important;
        transition: all 0.2s ease;
    }

    button[kind="secondary"]:hover {
        border-color: #ef244b !important;
        color: white !important;
        transform: translateY(-1px);
    }

    /* =====================================
       KPI METRIC CARDS
    ===================================== */

    
    [data-testid="stMetric"] {
        position: relative;
        min-width: 0;
        overflow: hidden;
        background: linear-gradient(
            145deg,
            rgba(34, 20, 33, 0.96),
            rgba(13, 10, 18, 0.98)
        );
        border: 1px solid rgba(239, 36, 75, 0.24);
        padding: 22px;
        border-radius: 18px;
        backdrop-filter: blur(20px);
        -webkit-backdrop-filter: blur(20px);
        box-shadow:
            0 8px 28px rgba(0, 0, 0, 0.35),
            inset 0 1px 0 rgba(255, 255, 255, 0.04);
        transition:
            transform 0.3s ease,
            box-shadow 0.3s ease,
            border-color 0.3s ease,
            background 0.3s ease;
    }

    [data-testid="stMetric"]::before {
        content: "";
        position: absolute;
        inset: 0;
        background: radial-gradient(
            circle at 80% 0%,
            rgba(239, 36, 75, 0.10),
            transparent 65%
        );
        pointer-events: none;
        opacity: 0;
        transition: opacity 0.3s ease;
    }

    [data-testid="stMetric"]:hover {
        transform: translateY(-5px);
        border-color: rgba(239, 36, 75, 0.65);
        box-shadow:
            0 14px 35px rgba(0, 0, 0, 0.42),
            0 6px 25px rgba(165, 9, 50, 0.16);
    }

    [data-testid="stMetric"]:hover::before {
        opacity: 1;
    }

    [data-testid="stMetricLabel"] {
        color: #cbbbc9 !important;
        font-size: 0.9rem !important;
        font-weight: 500 !important;
    }

    [data-testid="stMetricValue"] {
        color: #ffffff !important;
        font-size: clamp(1rem, 1.5vw, 1.5rem) !important;
        font-weight: 800 !important;
        white-space: normal !important;
        overflow: visible !important;
        text-overflow: clip !important;
        overflow-wrap: anywhere !important;
        line-height: 1.3 !important;
        letter-spacing: -0.6px;
        transition: color 0.3s ease;
    }

    [data-testid="stMetricValue"] > div {
        font-size: inherit !important;
        white-space: normal !important;
        overflow: visible !important;
        text-overflow: clip !important;
        overflow-wrap: anywhere !important;
    }

    [data-testid="stMetric"]:hover [data-testid="stMetricValue"] {
        color: #fff2f5 !important;
    }

    @media (prefers-reduced-motion: reduce) {
        [data-testid="stMetric"],
        [data-testid="stMetric"]::before,
        [data-testid="stMetricValue"] {
            transition: none !important;
        }

        [data-testid="stMetric"]:hover {
            transform: none;
        }
    }


    /* =====================================
       FORMS
    ===================================== */

    [data-testid="stForm"] {
        background: rgba(17, 12, 20, 0.94);
        border: 1px solid rgba(239, 36, 75, 0.24);
        border-radius: 18px;
        padding: 24px;
        backdrop-filter: blur(18px);
        box-shadow: 0 8px 28px rgba(0, 0, 0, 0.30);
    }

    /* =====================================
       DATA TABLES
    ===================================== */

    [data-testid="stDataFrame"],
    [data-testid="stTable"] {
        border: 1px solid rgba(239, 36, 75, 0.20);
        border-radius: 14px;
        overflow: hidden;
    }

    /* =====================================
       EXPANDERS
    ===================================== */

    [data-testid="stExpander"] {
        background: rgba(17, 12, 20, 0.90);
        border: 1px solid rgba(239, 36, 75, 0.22);
        border-radius: 14px;
        transition: border-color 0.2s ease;
    }

    [data-testid="stExpander"]:hover {
        border-color: rgba(239, 36, 75, 0.48);
    }

    /* =====================================
       TABS
    ===================================== */

    button[data-baseweb="tab"] {
        color: #cdbdc9;
        transition: color 0.2s ease;
    }

    button[data-baseweb="tab"][aria-selected="true"] {
        color: #ff4268 !important;
        border-bottom-color: #ef244b !important;
    }

    /* =====================================
       RETAILSYNC BRAND ELEMENTS
    ===================================== */

    .retail-brand {
        font-size: 35px;
        font-weight: 800;
        color: white;
        letter-spacing: -1px;
    }

    .retail-accent {
        color: #ef244b;
    }

    .retail-subtitle {
        color: #aaa3ac;
        font-size: 16px;
    }

    .retail-feature {
        background: linear-gradient(
            135deg,
            rgba(27, 17, 28, 0.96),
            rgba(15, 11, 19, 0.98)
        );
        border: 1px solid rgba(239, 36, 75, 0.25);
        border-radius: 16px;
        padding: 20px;
        text-align: center;
        backdrop-filter: blur(16px);
        transition: all 0.25s ease;
    }

    .retail-feature:hover {
        transform: translateY(-4px);
        border-color: #ef244b;
        box-shadow: 0 10px 28px rgba(165, 9, 50, 0.18);
    }

    .retail-accent-line {
        height: 3px;
        width: 65px;
        background: linear-gradient(
            90deg,
            #ef244b,
            #a50932
        );
        border-radius: 10px;
        margin: 10px 0 20px 0;
    }

    /* =====================================
       DIVIDERS
    ===================================== */

    hr {
        border-color: rgba(239, 36, 75, 0.17) !important;
    }

    /* =====================================
       ALERTS
    ===================================== */

    [data-testid="stAlert"] {
        border-radius: 13px;
        backdrop-filter: blur(14px);
    }

    /* =====================================
       CHART CONTAINERS
    ===================================== */

   
    /* =====================================
       PREMIUM CHART CONTAINERS
    ===================================== */

    [data-testid="stPlotlyChart"] {
        background: linear-gradient(
            145deg,
            rgba(20, 12, 21, 0.96),
            rgba(10, 8, 14, 0.98)
        );
        border: 1px solid rgba(239, 36, 75, 0.22);
        border-radius: 18px;
        padding: 10px;
        box-shadow:
            0 8px 28px rgba(0, 0, 0, 0.30),
            inset 0 1px 0 rgba(255, 255, 255, 0.025);
        transition:
            border-color 0.3s ease,
            box-shadow 0.3s ease,
            transform 0.3s ease;
    }

    [data-testid="stPlotlyChart"]:hover {
        border-color: rgba(239, 36, 75, 0.50);
        box-shadow:
            0 12px 32px rgba(0, 0, 0, 0.40),
            0 4px 20px rgba(165, 9, 50, 0.12);
        transform: translateY(-2px);
    }

    @media (prefers-reduced-motion: reduce) {
        [data-testid="stPlotlyChart"] {
            transition: none !important;
        }

        [data-testid="stPlotlyChart"]:hover {
            transform: none;
        }
    }


    /* =====================================
       RESPONSIVE DESIGN
    ===================================== */

    @media (max-width: 768px) {
        .block-container {
            padding: 1rem 1rem 2rem 1rem;
        }

        .retail-brand {
            font-size: 27px;
        }

        [data-testid="stMetric"] {
            padding: 14px;
        }

        [data-testid="stMetricValue"] {
            font-size: 1.05rem !important;
        }
    }
    """

    st.markdown(
        f"<style>{css}</style>",
        unsafe_allow_html=True
    )
