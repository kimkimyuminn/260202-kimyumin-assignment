"""태블릿에서 읽고 누르기 쉬운 밝은 화면을 꾸밉니다."""

import streamlit as st


def apply_style() -> None:
    st.markdown(
        """
        <style>
        :root { color-scheme: light; }
        .stApp { background: linear-gradient(180deg, #fffaf0 0%, #f5fbff 100%); }
        [data-testid="stHeader"] { background: transparent; }
        h1, h2, h3 { color: #3c3262; }
        p, label, .stCaption { font-size: 1.08rem; }
        .stButton > button, .stFormSubmitButton > button {
          min-height: 52px; border-radius: 16px; font-size: 1.08rem;
          font-weight: 700; border: 2px solid #e6ddfa; color: #3c3262;
          background: #fff;
        }
        .stButton > button:hover { border-color: #bca8ee; background: #f6f1ff; }
        .speech { border-radius: 20px; background: #fff; border: 2px solid #ffe1a8;
          padding: 18px; font-size: 1.12rem; line-height: 1.65; margin: 12px 0 20px; }
        [data-testid="stRadio"] label { min-height: 48px; }
        @media (max-width: 700px) {
          .block-container { padding: 1rem 0.8rem 3rem; }
          h1 { font-size: 1.8rem; }
        }
        </style>
        """,
        unsafe_allow_html=True,
    )
