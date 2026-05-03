import altair as alt
import pandas as pd
import streamlit as st


def display_ticker_info(ticker_data: dict) -> None:
    if not ticker_data:
        return

    data = ticker_data

    st.markdown(f"### {data.get('long_name', 'Unknown Company')}")
    st.divider()

    col1, col2, col3 = st.columns(3)

    current_price = float(data.get("current_price", 0))
    ma_50 = float(data.get("50_day_moving_average", 0))

    with col1:
        st.metric("Current Price", f"${current_price:.2f}", delta=None)

    with col2:
        st.metric("50-Day MA", f"${ma_50:.2f}", delta=None)

    with col3:
        if ma_50 > 0:
            diff_pct = ((current_price - ma_50) / ma_50) * 100
            st.metric(
                "vs 50-Day MA",
                f"{diff_pct:+.2f}%",
                delta=f"{current_price - ma_50:+.2f}",
            )
        else:
            st.metric("vs 50-Day MA", "N/A")


def display_ticker_chart(history) -> None:
    if history is None:
        return

    if isinstance(history, pd.DataFrame) and not history.empty:
        chart_data = history.reset_index()
        date_col = chart_data.columns[0]
        if "Close" not in chart_data.columns:
            return

        chart = (
            alt.Chart(chart_data)
            .mark_line(color="red")
            .encode(
                x=alt.X(date_col, title="Date"),
                y=alt.Y("Close", title="Close Price"),
                tooltip=[date_col, "Close"],
            )
            .properties(height=320, width=700)
        )
        st.altair_chart(chart, use_container_width=True)
