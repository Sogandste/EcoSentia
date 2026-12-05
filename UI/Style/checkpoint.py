import streamlit as st


def style(theme: str) -> None:
    dark = theme == "Dark"
    colors = (
        ("#111a19", "#1a2926", "#eef6f2", "#b6c8c0", "#8ce0bb", "#415c53")
        if dark else
        ("#f6f9f6", "#ffffff", "#172522", "#425d54", "#146346", "#a9bcb4")
    )
    bg, panel, fg, muted, link, border = colors
    st.markdown(f"""
    <style>
    .stApp, [data-testid="stHeader"] {{background: {bg}; color: {fg};}}
    [data-testid="stSidebar"], [data-testid="stExpander"] details,
    [data-testid="stVerticalBlockBorderWrapper"] {{background: {panel};}}
    .stApp :is(h1,h2,h3,h4,label,p,li,summary,th,td), [data-testid="stWidgetLabel"] p {{color: {fg};}}
    .stApp [data-testid="stCaptionContainer"], .stApp [data-testid="stCaptionContainer"] p, .es-muted {{color: {muted}; opacity: 1;}}
    .stApp a, .stApp a:visited, .stApp [data-testid="stMarkdownContainer"] a {{color: {link}; text-decoration: underline;}}
    .stApp input, .stApp textarea, [data-baseweb="select"] > div, [data-baseweb="popover"] ul,
    [role="option"], [data-testid="stCodeBlock"] pre {{
      background: {panel}; color: {fg}; border-color: {border};
    }}
    [data-baseweb="textarea"], [data-baseweb="input"], [data-baseweb="select"] {{background: {panel}; border-radius: .5rem;}}
    .stApp textarea::placeholder, .stApp input::placeholder {{color: {muted};}}
    .stApp button:not([kind="primary"]) {{color: {fg}; border-color: {border}; background-color: {panel};}}
    .stApp button[kind="primary"] {{background: {link}; border-color: {link}; color: {bg};}}
    .stApp button[kind="primary"] p {{color: {bg};}}
    [data-testid="stMain"] :focus-visible {{outline: 2px solid {link}; outline-offset: 3px;}}
    .stApp [data-testid="stAlert"] p {{color: #193027;}}
    .es-flow {{display: flex; flex-wrap: wrap; gap: .55rem; margin: .4rem 0 1.15rem;}}
    .es-flow span {{border: 1px solid {border}; border-radius: .45rem; padding: .5rem .75rem; background: {panel};}}
    .es-flow b {{color: {link}; align-self: center;}}
    .es-table {{width: 100%; border-collapse: collapse; font-size: .92rem;}}
    .es-table th, .es-table td {{border: 1px solid {border}; padding: .55rem .65rem; vertical-align: top;}}
    .es-table th {{background: {panel}; text-align: left;}}
    .es-scroll {{overflow-x: auto;}}
    .block-container {{max-width: 1160px; padding-top: 3rem; padding-bottom: 4rem;}}
    </style>
    """, unsafe_allow_html=True)
