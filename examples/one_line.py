"""The smallest possible slopstreamlit migration: change the import.

    streamlit run examples/one_line.py
"""

import pandas as pd

import slopstreamlit as st

st.title("Quarterly sales dashboard")
st.write("Sales grew this quarter, mostly in the west region. Here are the numbers.")

c1, c2, c3 = st.columns(3)
c1.metric("Revenue", "$1.2M")
c2.metric("Deals closed", 42)
c3.metric("Win rate", "31%")

st.bar_chart(pd.DataFrame({"West": [4, 6, 5], "East": [3, 2, 4]}, index=["Jan", "Feb", "Mar"]))

if st.button("Refresh"):
    st.toast("Refreshed")
