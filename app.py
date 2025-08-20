# app.py
import base64
from pathlib import Path
import streamlit as st

st.set_page_config(
    page_title="The equation for predicting the properties of co-pyrolysis oil from waste tire scraps and used engine oil",
    page_icon="🛢️",
    layout="wide",
)

# ---------------- Utilities ----------------
def set_background(image_path: str, fade: float = 0.5):
    p = Path(image_path)
    ext = p.suffix.lower().lstrip(".") or "png"
    with open(p, "rb") as f:
        b64 = base64.b64encode(f.read()).decode()
    overlay_alpha = min(max(fade, 0.0), 1.0)

    st.markdown(
        f"""
        <style>
        .stApp {{
            background-image:
              linear-gradient(rgba(255,255,255,{overlay_alpha}), rgba(255,255,255,{overlay_alpha})),
              url("data:image/{ext};base64,{b64}");
            background-size: cover;
            background-position: center;
            background-attachment: fixed;
        }}

        /* ตัวอักษรทั้งหมดเป็นสีดำ */
        .stApp, .stApp * {{ color: #000 !important; }}

        /* ช่องอินพุตให้พื้นหลังขาว ตัวอักษรดำ */
        input, textarea, select, .stNumberInput input {{
            background-color: #ffffff !important;
            color: #000000 !important;
            font-weight: 500 !important;
        }}

        .block-container {{ padding-top: 1.2rem; padding-bottom: 2rem; }}
        </style>
        """,
        unsafe_allow_html=True,
    )

def compute_properties(A: float, B_used: float, C_cao: float):
    A1 = (A - 420.0) / 20.0
    B1 = (B_used - 55.0) / 25.0
    C1 = (C_cao - 15.0) / 5.0

    cetane = (
        1260.22844 - 6.05636*A + 0.485064*B_used - 1.76855*C_cao
        - 0.002737*(A*B_used) - 0.000337*(A*C_cao) + 0.00627*(B_used*C_cao)
        + 0.007578*(A**2) + 0.009658*(B_used**2) + 0.047498*(C_cao**2)
    )
    oil_yield = (
        54.91 + 2.84*A1 + 9.28*B1 - 4.47*C1 + 2.65*(A1*B1) - 1.88*(A1*C1)
        + 0.24*(B1*C1) - 1.87*(A1**2) + 0.3041*(B1**2) - 0.5851*(C1**2)
    )
    SG = (
        0.8527 + 0.0076*A1 - 0.0213*B1 - 0.0012*C1 - 0.0011*(A1*B1)
        + 0.0031*(A1*C1) + 0.0049*(B1*C1) - 0.0137*(A1**2) - 0.0001*(B1**2) - 0.0003*(C1**2)
    )
    density = (
        0.8521 + 0.0075*A1 - 0.0213*B1 - 0.0012*C1 - 0.0012*(A1*B1)
        + 0.0033*(A1*C1) + 0.0048*(B1*C1) - 0.0138*(A1**2) - 0.0002*(B1**2) - 0.0004*(C1**2)
    )
    viscosity = (
        3.75 + 0.444*A1 + 0.282*B1 - 0.2279*C1 + 0.468*(A1*B1) - 0.0247*(A1*C1)
        + 0.2733*(B1*C1) - 0.3764*(A1**2) - 0.3819*(B1**2) - 0.1523*(C1**2)
    )
    sulphur = (
        0.3573 + 0.0436*A1 - 0.1229*B1 - 0.093*C1 + 0.0238*(A1*B1) - 0.0162*(A1*C1)
        + 0.0238*(B1*C1) + 0.0349*(A1**2) + 0.0084*(B1**2) - 0.0075*(C1**2)
    )
    chlorine = (
        18.04 - 1.34*A1 - 4.85*B1 - 9.06*C1 + 1.26*(A1*B1) - 0.2737*(A1*C1) - 3.21*(B1*C1)
        + 5.05*(A1**2) + 4.35*(B1**2) + 1.71*(C1**2)
    )
    return dict(
        oil_yield=oil_yield, cetane=cetane, sg=SG, density=density,
        viscosity=viscosity, sulphur=sulphur, chlorine=chlorine
    )

def fmt(x, nd=2):
    try:
        return f"{x:.{nd}f}"
    except Exception:
        return str(x)

# ---------------- Background ----------------
set_background("Sustainable Energy.png", fade=0.5)

# ====== Styles (หัวเรื่อง/อินพุต/การ์ดเอาต์พุต) ======
st.markdown(
    """
    <style>
      .hero{max-width:1200px;margin:0 auto .2rem auto;text-align:center;padding-top:3.25rem;}
      .hero-line{font-size:clamp(28px,3.8vw,44px);font-weight:800;line-height:1.12;margin:0;}

      /* ให้หัวข้อ Inputs/Outputs เสมอกัน */
      .section-title{ text-align:center; margin: .25rem 0 .9rem 0; }

      /* อินพุตฝั่งซ้าย */
      .left-panel .stNumberInput > div > div{max-width:380px;}
      .left-panel div[data-baseweb="input"],
      .left-panel div[data-baseweb="base-input"]{
        background:#fff !important;border:1px solid #00000020 !important;box-shadow:none !important;
      }
      .left-panel div[data-baseweb="input"] input,
      .left-panel div[data-baseweb="base-input"] input{background:transparent !important;color:#000 !important;}
      .left-panel .stNumberInput button,
      .left-panel .stNumberInput div[role="button"],
      .left-panel div[data-baseweb="input"] > div:last-child{
        background:#fff !important;color:#000 !important;border-left:1px solid #00000020 !important;
      }

      /* กริดการ์ดผลลัพธ์ */
      .metrics-grid{
        display:grid;
        grid-template-columns: 1fr 1fr;
        gap: 16px;
      }
      @media (min-width: 1200px){
        .metrics-grid{ grid-template-columns: repeat(3, minmax(0,1fr)); }
      }

      .metric-card{
        background:#ffffff;
        border: 1px solid rgba(0,0,0,.08);
        border-radius: 14px;
        padding: 14px 16px;
        box-shadow: 0 2px 8px rgba(0,0,0,.05);
      }
      .metric-card.primary{ border-width:2px; }

      .metric-label{ font-weight:700; font-size:.95rem; margin:0 0 6px 0; }
      .metric-main{ display:flex; align-items:baseline; gap:6px; }
      .metric-value{ font-weight:800; font-size:2rem; line-height:1; }
      .metric-unit{ font-weight:600; font-size:.95rem; opacity:.85; }
      .metric-bar{ height:4px; border-radius:999px; background:linear-gradient(90deg, rgba(0,0,0,.70), rgba(0,0,0,.15)); margin-top:10px; opacity:.18; }
    </style>
    """,
    unsafe_allow_html=True,
)

# ---------------- Title ----------------
st.markdown(
    """
    <div class="hero">
      <div class="hero-line">The equation for predicting the properties of co-pyrolysis oil</div>
      <div class="hero-line">from waste tire scraps and used engine oil</div>
    </div>
    """,
    unsafe_allow_html=True,
)

# ===== Manage state =====
if "calc" not in st.session_state:
    st.session_state.calc = False

def reset_calc():
    st.session_state.calc = False

# ---------------- Layout ----------------
left, right = st.columns([1, 1], vertical_alignment="top")

with left:
    st.markdown('<h2 class="section-title">Inputs</h2>', unsafe_allow_html=True)
    st.markdown('<div class="left-panel">', unsafe_allow_html=True)

    A = st.number_input(
        "Temperature (380 – 450 °C)",
        min_value=380.0, max_value=450.0, value=380.0, step=1.0, format="%.2f",
        help="°C", key="A", on_change=reset_calc
    )

    ratio_mode = st.radio(
        "Feed ratio input mode",
        options=["Used Lubricant Oil (%)", "Waste Tire (%)"],
        horizontal=True, label_visibility="collapsed", key="mode", on_change=reset_calc
    )

    if ratio_mode == "Used Lubricant Oil (%)":
        B_used = st.number_input(
            "Used Lubricant Oil (0 – 100 %wt)",
            min_value=0.0, max_value=100.0, value=0.0, step=1.0, format="%.2f",
            key="B", on_change=reset_calc
        )
        wtire = 100.0 - B_used
        st.number_input("Waste Tire (0 – 100 %wt)", value=wtire, disabled=True, format="%.2f", key="WTcalc")
    else:
        wtire = st.number_input(
            "Waste Tire (0 – 100 %wt)",
            min_value=0.0, max_value=100.0, value=0.0, step=1.0, format="%.2f",
            key="WT", on_change=reset_calc
        )
        B_used = 100.0 - wtire
        st.number_input("Used Lubricant Oil (0 – 100 %wt)", value=B_used, disabled=True, format="%.2f", key="Bcalc")

    C_cao = st.number_input(
        "Catalyst, CaO (6.5 – 23 %wt)",
        min_value=6.5, max_value=23.0, value=6.5, step=0.1, format="%.2f",
        key="C", on_change=reset_calc
    )

    if st.button("Calculate", type="primary"):
        st.session_state.calc = True

    st.markdown('</div>', unsafe_allow_html=True)

with right:
    # วางหัวข้อ Outputs นอกกรอบ -> ทำให้เส้นบรรทัดเสมอกับ Inputs
    st.markdown('<h2 class="section-title">Outputs</h2>', unsafe_allow_html=True)

    # กรอบผลลัพธ์อยู่ใต้หัวข้อ (ไม่มี padding ดันหัวข้อ)
    st.markdown('<div class="output-pane">', unsafe_allow_html=True)

    def metric_card(label, value, unit="", primary=False):
        cls = "metric-card primary" if primary else "metric-card"
        val = value if value is not None else "&nbsp;"
        unit_html = f"<span class='metric-unit'>{unit}</span>" if unit else ""
        return f"""
        <div class="{cls}">
          <div class="metric-label">{label}</div>
          <div class="metric-main">
            <div class="metric-value">{val}</div>{unit_html}
          </div>
          <div class="metric-bar"></div>
        </div>
        """

    if st.session_state.calc:
        r = compute_properties(A, B_used, C_cao)
        out_html = f"""
        <div class="metrics-grid">
          {metric_card("% Oil yield",   fmt(r['oil_yield'],2), "%",    primary=True)}
          {metric_card("Cetane index",  fmt(r['cetane'],2),    "",     primary=True)}
          {metric_card("SG (@15.6 °C)", fmt(r['sg'],4))}
          {metric_card("Density (@15.6 °C)", f"{fmt(r['density'],4)}", "g/ml")}
          {metric_card("Viscosity @40 °C",   fmt(r['viscosity'],3), "cSt")}
          {metric_card("Chlorine",           fmt(r['chlorine'],2), "ppm")}
          {metric_card("Sulphur",            fmt(r['sulphur'],3),  "%wt")}
        </div>
        """
    else:
        blank = "&nbsp;"
        out_html = f"""
        <div class="metrics-grid">
          {metric_card("% Oil yield",   blank, "%", primary=True)}
          {metric_card("Cetane index",  blank, "",  primary=True)}
          {metric_card("SG (@15.6 °C)", blank)}
          {metric_card("Density (@15.6 °C)", blank, "g/ml")}
          {metric_card("Viscosity @40 °C",   blank, "cSt")}
          {metric_card("Chlorine",           blank, "ppm")}
          {metric_card("Sulphur",            blank, "%wt")}
        </div>
        """

    st.markdown(out_html, unsafe_allow_html=True)
    st.markdown('</div>', unsafe_allow_html=True)  # end output-pane
