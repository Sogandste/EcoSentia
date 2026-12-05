"""Streamlit entry point for EcoSentia Checkpoint."""

import os
from pathlib import Path

import streamlit as st
from dotenv import load_dotenv

from UI.Pages.dashboard import dashboard
from UI.Pages.onboarding import onboarding
from UI.Style.checkpoint import style


def main() -> None:
    load_dotenv()
    st.set_page_config(page_title="EcoSentia Checkpoint", layout="wide")
    workspace = st.session_state.setdefault("reviews_workspace", {})
    with st.sidebar:
        st.markdown("### Workspace")
        theme = st.radio("Appearance", ["Light", "Dark"], horizontal=True)
        comparison = st.toggle("Compare two claims")
        bundle = os.getenv("ECOSENTIA_PREVIEW_BUNDLE")
        if bundle and Path(bundle).is_file():
            st.download_button("Download revised source code", Path(bundle).read_bytes(),
                               "ecosentia-review-revision.zip", "application/zip")
    style(theme)
    onboarding()
    dashboard(workspace, comparison)


if __name__ == "__main__":
    main()
