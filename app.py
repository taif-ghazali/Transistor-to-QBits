from textwrap import dedent

import streamlit as st

from modules.logic_gates import show_logic_gates
from modules.quantum import show_quantum
from modules.transistor import show_transistor
from modules.comparison import show_comparison

st.set_page_config(
    page_title="Transistor-to-Qubit Learning Framework",
    page_icon="⚛️",
    layout="wide",
    initial_sidebar_state="expanded",
)

# A light touch only: retain Streamlit's selected theme while tightening spacing,
# improving hierarchy, and giving interactive surfaces a consistent finish.
st.markdown(
    dedent(
        """
        <style>
      @import url('https://fonts.googleapis.com/css2?family=Bricolage+Grotesque:wght@500;700;800&family=DM+Mono:wght@400;500&display=swap');
      html, body, .stApp, .stApp p, .stApp label, .stApp h1, .stApp h2, .stApp h3, .stApp h4,
      .stApp button, .stApp input, .stApp textarea, .stApp li, .stApp td, .stApp th,
      [data-testid="stMarkdownContainer"], [data-testid="stSidebar"] { font-family: 'Bricolage Grotesque', system-ui, sans-serif; }
      [data-testid="stIconMaterial"], [class*="material-symbols"], .material-icons {
        font-family: 'Material Symbols Rounded', 'Material Symbols Outlined', 'Material Icons' !important;
      }
      code, pre, [data-testid="stMetricValue"] { font-family: 'DM Mono', ui-monospace, monospace; }
      [data-testid="stSidebar"] { background: #001F14; border-right: 1px solid #1E6A4A; }
      [data-testid="stHeader"] { background: transparent; }
      [data-testid="stAppViewContainer"] h1,
      [data-testid="stAppViewContainer"] h2 { color: #C8F54A; font-weight: 800; }
      [data-testid="stCaptionContainer"], .stCaption { color: #9FCDB3; }
      .stButton > button { border-color: #1E6A4A; background: #0B4A37; color: #EEF8F1; }
      .stButton > button:hover { border-color: #C8F54A; color: #C8F54A; }
      .stButton > button[kind="primary"] { background: #C8F54A; color: #00291A; border-color: #C8F54A; }
      [data-testid="stMetric"], [data-testid="stExpander"], [data-testid="stVerticalBlockBorderWrapper"] { border-color: #1E6A4A !important; }
      .stTabs [aria-selected="true"] { color: #C8F54A; }
      .block-container {
        max-width: 1440px;
        padding-top: 2rem;
        padding-bottom: 3rem;
      }
      [data-testid="stAppViewContainer"] h1,
      [data-testid="stAppViewContainer"] h2,
      [data-testid="stAppViewContainer"] h3 {
        letter-spacing: -0.025em;
      }
      [data-testid="stVerticalBlockBorderWrapper"] {
        border-radius: 14px;
      }
      .stButton > button {
        border-radius: 10px;
        transition: border-color 120ms ease, transform 120ms ease;
      }
      .stButton > button:hover {
        transform: translateY(-1px);
      }
      [data-testid="stMetric"] {
        border: 1px solid #1E6A4A; background: #06382A;
        border-radius: 12px;
        padding: 12px 14px;
      }
      [data-testid="stExpander"] {
        border-radius: 12px;
        overflow: hidden;
      }
      div[data-testid="stDataFrame"], div[data-testid="stTable"] {
        border-radius: 10px;
        overflow: hidden;
      }
        </style>
        """
    ).strip(),
    unsafe_allow_html=True,
)

st.title("Transistor-to-Qubit Learning Framework")
st.caption("From classical transistor switching to quantum computing")


MODULES = {
    "A — Transistor": show_transistor,
    "B — Logic Gates": show_logic_gates,
    "C — Quantum Simulator": show_quantum,
    "D — Classical vs Quantum": show_comparison,
}

MODULES[st.sidebar.radio("Select module", list(MODULES), key="selected_module")]()
