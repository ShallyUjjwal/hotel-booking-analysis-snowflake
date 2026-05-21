import streamlit as st
import os

st.set_page_config(
    page_title="Hotel Analytics Dashboard",
    page_icon="🏨",
    layout="wide"
)

conn = st.connection("snowflake", ttl=os.getenv("SNOWFLAKE_CONNECTION_TTL"))

def run_query(query):
    return conn.query(query)

st.title("🏨 Hotel Analytics Dashboard")
st.markdown("Real-Time Hotel Booking Insights using Snowflake + Streamlit")

avg_booking = run_query("SELECT AVG(total_amount) as avg_booking_value FROM HOTEL_DB.PUBLIC.GOLD_BOOKING_CLEAN").iloc[0, 0]
total_guests = run_query("SELECT SUM(num_guests) AS total_guests FROM HOTEL_DB.PUBLIC.GOLD_BOOKING_CLEAN").iloc[0, 0]
total_bookings = run_query("SELECT COUNT(*) as total_bookings FROM HOTEL_DB.PUBLIC.GOLD_BOOKING_CLEAN").iloc[0, 0]
total_revenue = run_query("SELECT SUM(total_amount) AS total_revenue FROM HOTEL_DB.PUBLIC.GOLD_BOOKING_CLEAN").iloc[0, 0]

st.subheader("📌 Key Performance Indicators")

col1, col2, col3, col4 = st.columns(4)

with col1:
    st.metric(label="💰 Total Revenue", value=f"${total_revenue:,.0f}")

with col2:
    st.metric(label="📘 Total Bookings", value=f"{total_bookings:,}")

with col3:
    st.metric(label="👥 Total Guests", value=f"{total_guests:,}")

with col4:
    st.metric(label="🏷️ Avg Booking Value", value=f"${avg_booking:,.0f}")

st.divider()

monthly_revenue_df = run_query("""
    SELECT date, total_revenue
    FROM HOTEL_DB.PUBLIC.GOLD_AGG_DAILY_BOOKING
    ORDER BY date
""")

monthly_booking_df = run_query("""
    SELECT date, total_booking
    FROM HOTEL_DB.PUBLIC.GOLD_AGG_DAILY_BOOKING
    ORDER BY date
""")

col5, col6 = st.columns(2)

with col5:
    st.subheader("Monthly Revenue Trend")
    st.area_chart(monthly_revenue_df, x="DATE", y="TOTAL_REVENUE")

with col6:
    st.subheader("Monthly Booking Trend")
    st.area_chart(monthly_booking_df, x="DATE", y="TOTAL_BOOKING")

st.divider()

city_revenue_df = run_query("""
    SELECT hotel_city, total_revenue
    FROM HOTEL_DB.PUBLIC.GOLD_AGG_HOTEL_CITY_SALES
    WHERE total_revenue IS NOT NULL
    ORDER BY total_revenue DESC
    LIMIT 5
""")

booking_status_df = run_query("""
    SELECT booking_status, COUNT(*) AS total
    FROM HOTEL_DB.PUBLIC.GOLD_BOOKING_CLEAN
    WHERE booking_status IS NOT NULL
    GROUP BY booking_status
""")

col7, col8 = st.columns(2)

with col7:
    st.subheader("Top Cities by Revenue")
    st.bar_chart(city_revenue_df, x="HOTEL_CITY", y="TOTAL_REVENUE")

with col8:
    st.subheader("Bookings by Status")
    st.bar_chart(booking_status_df, x="BOOKING_STATUS", y="TOTAL")

st.divider()

booking_type_df = run_query("""
    SELECT room_type, COUNT(*) AS total_bookings
    FROM HOTEL_DB.PUBLIC.GOLD_BOOKING_CLEAN
    WHERE room_type IS NOT NULL
    GROUP BY room_type
    ORDER BY total_bookings DESC
""")

st.subheader("Bookings by Room Type")
st.bar_chart(booking_type_df, x="ROOM_TYPE", y="TOTAL_BOOKINGS")

st.divider()
st.caption("Built using Streamlit + Snowflake")
