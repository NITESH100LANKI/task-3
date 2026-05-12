import streamlit as st
import pandas as pd
import sqlite3
import plotly.express as px
import os

# Page Config
st.set_page_config(
    page_title="Headline Harvester Dashboard",
    page_icon="🗞️",
    layout="wide"
)

st.title("🗞️ Headline Harvester Pro Dashboard")
st.markdown("### Real-time News Analysis & Sentiment Tracking")

# Load Data from SQLite
def load_data():
    db_path = "data/output/headlines.db"
    if not os.path.exists(db_path):
        return pd.DataFrame()
    
    conn = sqlite3.connect(db_path)
    df = pd.read_sql("SELECT * FROM headlines", conn)
    conn.close()
    return df

df = load_data()

if df.empty:
    st.warning("No data found. Please run the scraper first using `python main.py`")
else:
    # Sidebar Filters
    st.sidebar.header("Filters")
    source_filter = st.sidebar.multiselect("Source", options=df['source'].unique(), default=df['source'].unique())
    sentiment_filter = st.sidebar.multiselect("Sentiment", options=df['sentiment_label'].unique(), default=df['sentiment_label'].unique())
    
    filtered_df = df[df['source'].isin(source_filter) & df['sentiment_label'].isin(sentiment_filter)]

    # Metrics
    m1, m2, m3, m4 = st.columns(4)
    m1.metric("Total Headlines", len(filtered_df))
    m2.metric("Avg Sentiment", round(filtered_df['sentiment_score'].mean(), 2))
    m3.metric("Positive", len(filtered_df[filtered_df['sentiment_label'] == "Positive"]))
    m4.metric("Negative", len(filtered_df[filtered_df['sentiment_label'] == "Negative"]))

    # Charts
    c1, c2 = st.columns(2)
    
    with c1:
        st.subheader("Sentiment Distribution")
        fig = px.pie(filtered_df, names='sentiment_label', color='sentiment_label',
                     color_discrete_map={'Positive':'#00CC96','Neutral':'#FECB52','Negative':'#EF553B'})
        st.plotly_chart(fig, use_container_width=True)
        
    with c2:
        st.subheader("Headlines by Source")
        source_counts = filtered_df['source'].value_counts().reset_index()
        fig = px.bar(source_counts, x='source', y='count', color='source')
        st.plotly_chart(fig, use_container_width=True)

    # Data Table
    st.subheader("Latest Headlines")
    st.dataframe(
        filtered_df[['source', 'title', 'sentiment_label', 'url']].sort_index(ascending=False),
        column_config={
            "url": st.column_config.LinkColumn("Article Link")
        },
        use_container_width=True
    )

# Footer
st.divider()
st.caption("SyntecxHub Python Internship — Task 3 | Pro Version")
