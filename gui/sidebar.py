import streamlit as st


def render_sidebar():
    with st.sidebar:
        st.header("⚙️ Configuration")

        st.subheader("finnhub API Key")
        finnhub_key_input = st.text_input(
            "Enter your finnhub API key (optional)",
            value=st.session_state.finnhub_key,
            type="password",
            help="Get a free API key from https://finnhub.io/. Without this, fallback headlines will be used.",
        )

        if finnhub_key_input != st.session_state.finnhub_key:
            st.session_state.finnhub_key = finnhub_key_input

        if st.session_state.finnhub_key:
            st.success("✓ finnhub key configured")
        else:
            st.info("ℹ️ Using fallback headlines (no API key configured)")
