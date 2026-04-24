import streamlit as st
import pandas as pd
import sqlite3
import os

# Page settings
st.set_page_config(
    page_title="Book Dashboard",
    layout="wide"
)

st.title("📚 Book Scraper Dashboard")

# Connect to database
conn = sqlite3.connect("books.db")

# Load data
df = pd.read_sql_query("SELECT * FROM books", conn)

# Sidebar filters
st.sidebar.header("Filters")

# Search by title
search = st.sidebar.text_input("Search Title")

if search:
    df = df[df["title"].str.contains(search, case=False)]

# Filter by rating
rating_filter = st.sidebar.slider(
    "Minimum Rating",
    min_value=1,
    max_value=5,
    value=1
)

df = df[df["rating"] >= rating_filter]

# Show statistics
st.subheader("📊 Statistics")

col1, col2, col3 = st.columns(3)

col1.metric("Total Books", len(df))
col2.metric("Average Rating", round(df["rating"].mean(), 2))
col3.metric("Max Rating", df["rating"].max())

# Display table
st.subheader("📋 Book List")

st.dataframe(df)

# Show images
st.subheader("🖼️ Book Images")

image_folder = "images"

cols = st.columns(5)

for i, row in df.head(10).iterrows():
    
    image_path = os.path.join(image_folder, row["image_file"])
    
    if os.path.exists(image_path):
        cols[i % 5].image(
            image_path,
            caption=row["title"],
            use_column_width=True
        )

conn.close()