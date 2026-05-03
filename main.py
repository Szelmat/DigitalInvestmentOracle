import streamlit as st
from market import lookup
from market.ticker_table import display_ticker_chart, display_ticker_info
from news.headlines import get_headlines
from config import get_finnhub_key
from gui.sidebar import render_sidebar
from agents.agents import run_analysis, run_analysis_streaming

PERIOD_MAP = {
    "Last Week": "7d",
    "Last Month": "1mo",
    "Last Year": "1y",
}

N_DAYS_MAP = {
    "Last Week": 7,
    "Last Month": 30,
    "Last Year": 365,
}


def lookup_and_store():
    if st.session_state.ticker:
        period = PERIOD_MAP.get(st.session_state.n_days, "1y")
        result = lookup.lookup_ticker(st.session_state.ticker, period=period)
        st.session_state.selected_ticker = result


if __name__ == "__main__":
    if "selected_ticker" not in st.session_state:
        st.session_state.selected_ticker = {}
    if "n_days" not in st.session_state:
        st.session_state.n_days = "Last Year"
    if "finnhub_key" not in st.session_state:
        st.session_state.finnhub_key = get_finnhub_key() or ""
    if "headlines" not in st.session_state:
        st.session_state.headlines = None
    if "analysis" not in st.session_state:
        st.session_state.analysis = None

    render_sidebar()

    st.title("Digital Investment Oracle")

    col1, col2 = st.columns((5, 1))

    ticker = st.text_input(
        "Stock Ticker:", key="ticker", placeholder="NVDA", on_change=lookup_and_store
    )

    if st.session_state.selected_ticker:
        display_ticker_info(st.session_state.selected_ticker)

        n_days = st.selectbox(
            "Chart time range:",
            options=list(PERIOD_MAP.keys()),
            index=list(PERIOD_MAP.keys()).index(st.session_state.n_days),
            key="n_days",
            on_change=lookup_and_store,
        )

        display_ticker_chart(st.session_state.selected_ticker.get("history", []))

        st.markdown(
            f"<div style='font-size:20px;font-weight:bold;color:red;'>Ticker: {st.session_state.ticker.upper()}</div>",
            unsafe_allow_html=True,
        )

        analyze_clicked = st.button(
            "Analyze",
            type="primary",
            key="analyze_button",
        )

        if analyze_clicked:
            period = PERIOD_MAP.get(st.session_state.n_days, "1y")
            n_days_val = N_DAYS_MAP.get(st.session_state.n_days, 5)
            
            st.session_state.headlines = get_headlines(
                st.session_state.ticker, st.session_state.finnhub_key, n_days=n_days_val, per_day=2
            )
            
            placeholders = {
                "macro": st.empty(),
                "technical": st.empty(),
                "financial": st.empty(),
                "sentiment": st.empty(),
                "final": st.empty(),
            }
            
            analysis_results = {}
            
            for analysis_type, chunk in run_analysis_streaming(st.session_state.ticker, period):
                if analysis_type == "error":
                    st.error(chunk)
                    st.session_state.analysis = {"error": chunk}
                    break
                
                if analysis_type not in analysis_results:
                    analysis_results[analysis_type] = ""
                analysis_results[analysis_type] += chunk
                
                if analysis_type in placeholders:
                    with placeholders[analysis_type].container():
                        if analysis_type == "macro":
                            st.markdown("#### 📊 Macro Analysis")
                            st.write(analysis_results[analysis_type])
                        elif analysis_type == "technical":
                            st.markdown("#### 📈 Technical Analysis")
                            st.write(analysis_results[analysis_type])
                        elif analysis_type == "financial":
                            st.markdown("#### 💰 Fundamental Analysis")
                            st.write(analysis_results[analysis_type])
                        elif analysis_type == "sentiment":
                            st.markdown("#### 📰 Sentiment Analysis")
                            st.write(analysis_results[analysis_type])
                        elif analysis_type == "final":
                            st.markdown("#### 🎯 Final Decision")
                            final_text = analysis_results[analysis_type]
                            
                            color = "black"
                            if "BUY" in final_text.upper():
                                color = "green"
                            elif "SELL" in final_text.upper():
                                color = "red"
                            elif "HOLD" in final_text.upper():
                                color = "orange"
                                
                            st.markdown(
                                f"<div style='font-size:16px;font-weight:bold;color:{color};'>{final_text}</div>",
                                unsafe_allow_html=True,
                            )
            
            st.session_state.analysis = {
                "macro": analysis_results.get("macro", ""),
                "technical": analysis_results.get("technical", ""),
                "financial": analysis_results.get("financial", ""),
                "sentiment": analysis_results.get("sentiment", ""),
                "final": analysis_results.get("final", ""),
            }

        if st.session_state.get("analysis") and not analyze_clicked:
            analysis = st.session_state.analysis

            if not analysis.get("error"):
                st.divider()
                with st.expander("📊 View Complete Analysis", expanded=False):
                    if analysis.get("macro"):
                        st.markdown("**Macro Analysis**")
                        st.write(analysis["macro"])
                    if analysis.get("technical"):
                        st.markdown("**Technical Analysis**")
                        st.write(analysis["technical"])
                    if analysis.get("financial"):
                        st.markdown("**Financial Analysis**")
                        st.write(analysis["financial"])
                    if analysis.get("sentiment"):
                        st.markdown("**Sentiment Analysis**")
                        st.write(analysis["sentiment"])
                    if analysis.get("final"):
                        st.markdown("**Final Decision**")
                        st.write(analysis["final"])

        if st.session_state.headlines:
            st.subheader("📰 Recent Headlines")
            for headline in st.session_state.headlines:
                if headline.get("url"):
                    st.markdown(f"[{headline['headline']}]({headline['url']})")
                else:
                    st.write(headline["headline"])
                st.caption(
                    f"📌 {headline.get('source', 'Unknown')} | {headline.get('datetime', 'N/A')}"
                )
                st.divider()
    else:
        st.button(
            "Analyze",
            type="primary",
            disabled=True,
        )