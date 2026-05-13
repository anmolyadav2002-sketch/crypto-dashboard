import streamlit as st
from streamlit_autorefresh import st_autorefresh
import requests
import pandas as pd
import plotly.express as px

st.set_page_config(
    page_title="Crypto Dashboard",
    layout="wide"
)

st.title("🚀 Real-Time Crypto Dashboard")
st_autorefresh(interval=60000, key="refresh")

url = "https://api.coingecko.com/api/v3/coins/markets"

params = {
    "vs_currency": "usd",
    "order": "market_cap_desc",
    "per_page": 10,
    "page": 1,
    "sparkline": False,
    "price_change_percentage": "24h"
}

response = requests.get(url, params=params)

data = response.json()

df = pd.DataFrame(data)
# Sidebar

st.sidebar.title("📌 Crypto Controls")

coin = st.sidebar.selectbox(
    "Select Cryptocurrency",
    df['name']
)

selected_coin = df[df['name'] == coin]

# KPIs
col1, col2, col3 = st.columns(3)

col1.metric(
    "Bitcoin Price",
    f"${df.iloc[0]['current_price']}"
)

col2.metric(
    "Ethereum Price",
    f"${df.iloc[1]['current_price']}"
)

col3.metric(
    "Top Coin 24h Change",
    f"{df.iloc[0]['price_change_percentage_24h']:.2f}%"
)
st.subheader(f"🪙 Selected Coin: {coin}")

st.dataframe(
    selected_coin[['name',
                   'symbol',
                   'current_price',
                   'market_cap',
                   'price_change_percentage_24h']]
)
st.subheader("📊 Top 10 Cryptocurrencies")

st.dataframe(
    df[['name', 'symbol', 'current_price',
        'market_cap',
        'price_change_percentage_24h']]
)

# Chart
fig = px.bar(
    df,
    x='name',
    y='current_price',
    title='Current Crypto Prices'
)

st.plotly_chart(fig, use_container_width=True)

# Top Gainers
st.subheader("🔥 Top Gainers")

gainers = df.sort_values(
    by='price_change_percentage_24h',
    ascending=False
)

st.dataframe(
    gainers[['name',
              'price_change_percentage_24h']].head(5)
)
st.subheader("📈 Bitcoin vs Ethereum Prices")

chart_data = df[['name', 'current_price']]

fig2 = px.line(
    chart_data,
    x='name',
    y='current_price',
    markers=True,
    title='Crypto Price Comparison'
)

st.plotly_chart(fig2, use_container_width=True)
# Historical Bitcoin Data

st.subheader("📈 Bitcoin Price Trend (Last 7 Days)")

btc_url = "https://api.coingecko.com/api/v3/coins/bitcoin/market_chart"

btc_params = {
    "vs_currency": "usd",
    "days": 7
}

btc_response = requests.get(
    btc_url,
    params=btc_params
)

btc_data = btc_response.json()

prices = btc_data['prices']

btc_df = pd.DataFrame(
    prices,
    columns=['timestamp', 'price']
)

btc_df['timestamp'] = pd.to_datetime(
    btc_df['timestamp'],
    unit='ms'
)

fig3 = px.line(
    btc_df,
    x='timestamp',
    y='price',
    title='Bitcoin Price Over Last 7 Days'
)

st.plotly_chart(
    fig3,
    use_container_width=True
)
# Portfolio Tracker

st.subheader("💰 Crypto Portfolio Tracker")

investment = st.number_input(
    "Enter Investment Amount ($)",
    min_value=0.0,
    value=1000.0
)

purchase_price = st.number_input(
    "Enter Purchase Price",
    min_value=0.0,
    value=float(selected_coin['current_price'].values[0])
)

current_price = float(
    selected_coin['current_price'].values[0]
)

coins_bought = investment / purchase_price

current_value = coins_bought * current_price

profit_loss = current_value - investment

roi = (profit_loss / investment) * 100

# Metrics

col1, col2, col3 = st.columns(3)

col1.metric(
    "Current Value",
    f"${current_value:,.2f}"
)

col2.metric(
    "Profit / Loss",
    f"${profit_loss:,.2f}"
)

col3.metric(
    "ROI %",
    f"{roi:.2f}%"
)