import streamlit as st
import pandas as pd
from backend import get_trip_data, get_place_image, calculate_distance
from pdf_generator import generate_pdf

st.set_page_config(
    page_title="AI Trip Planner",
    page_icon="🌍",
    layout="wide"
)

# ---------------- Clean Professional CSS ----------------

st.markdown("""
<style>

/* Main Title */
.main-title{
font-size:40px;
font-weight:bold;
color:#2E86C1;
text-align:center;
}

/* Attraction Cards */
.card{
padding:20px;
border-radius:15px;
box-shadow:0 4px 10px rgba(0,0,0,0.1);
margin-bottom:20px;
background:white;
}

/* Hotel Cards */
.hotel-card{
background:#f8f9fa;
padding:15px;
border-radius:12px;
margin-bottom:10px;
}

/* Weather Card */
.weather-card{
background: linear-gradient(135deg,#74ebd5,#ACB6E5);
padding:20px;
border-radius:15px;
color:white;
}

</style>
""", unsafe_allow_html=True)

# ---------------- Header ----------------

st.markdown('<p class="main-title">🌍 AI Smart Trip Planner</p>', unsafe_allow_html=True)
st.markdown("### Plan your trip smarter with AI ✨")

# ---------------- Sidebar ----------------

st.sidebar.title("🔍 Trip Planner")

city = st.sidebar.text_input("Enter Destination")

# Budget Planner
st.sidebar.header("💰 Budget Planner")

days = st.sidebar.slider("Number of Days", 1, 10, 3)

budget_type = st.sidebar.selectbox(
    "Budget Type",
    ["Low", "Medium", "Luxury"]
)

if budget_type == "Low":
    daily = 2000
elif budget_type == "Medium":
    daily = 5000
else:
    daily = 10000

total_budget = daily * days

st.sidebar.metric("Estimated Budget", f"₹{total_budget}")

# ---------------- Main Logic ----------------

if city:

    with st.spinner("Planning your perfect trip..."):
        trip = get_trip_data(city)

    # ---------------- Weather Banner (SAFE VERSION) ----------------

    weather = trip.get("weather", {})
    temp = weather.get("temp", "N/A")
    desc = weather.get("desc", "Weather not available")

    st.markdown('<div class="weather-card">', unsafe_allow_html=True)

    col1, col2, col3 = st.columns(3)

    with col1:
        st.metric(
            "🌤 Weather",
            f"{temp}°C",
            desc
        )

    with col2:
        st.metric(
            "📅 Best Time",
            trip.get("best_time", "N/A")
        )

    with col3:
        st.metric(
            "💰 Budget",
            f"₹{total_budget}"
        )

    st.markdown('</div>', unsafe_allow_html=True)

    st.write("")

    # Tabs
    tab1, tab2, tab3, tab4, tab5 = st.tabs([
        "🌍 Attractions",
        "🏨 Hotels",
        "💰 Budget Hotels",
        "🗓 Itinerary",
        "🗺 Map"
    ])

    # ---------------- Attractions ----------------

    with tab1:

        st.header("🌍 Top Attractions")

        attractions = trip.get("attractions", [])[:9]

        for i in range(0, len(attractions), 3):

            cols = st.columns(3)

            for col, place in zip(cols, attractions[i:i+3]):

                with col:

                    st.markdown('<div class="card">', unsafe_allow_html=True)

                    st.subheader(place["name"])

                    img = get_place_image(place["name"])

                    if img:
                        st.image(img, width="stretch")
                    else:
                        st.write("📍 Beautiful tourist destination")

                    st.markdown('</div>', unsafe_allow_html=True)

        # Travel Distance
        st.header("🚗 Travel Distance")

        if len(trip.get("attractions", [])) > 1:

            for i in range(len(trip["attractions"]) - 1):

                d = calculate_distance(
                    trip["attractions"][i]["lat"],
                    trip["attractions"][i]["lon"],
                    trip["attractions"][i+1]["lat"],
                    trip["attractions"][i+1]["lon"]
                )

                st.write(
                    f"📍 {trip['attractions'][i]['name']} ➝ {trip['attractions'][i+1]['name']} : {d} km"
                )

        # Download PDF
        st.header("📄 Download Trip Plan")

        if st.button("Generate PDF"):

            file = generate_pdf(trip)

            with open(file, "rb") as f:

                st.download_button(
                    "Download PDF",
                    f,
                    file_name="TripPlan.pdf"
                )

    # ---------------- Hotels ----------------

    with tab2:

        st.header("🏨 Recommended Hotels")

        hotels = trip.get("hotels", [])

        if hotels:

            for hotel in hotels:

                st.markdown(
                    f"""
                    <div class="hotel-card">
                     🏨 {hotel['name']}
                    </div>
                    """,
                    unsafe_allow_html=True
                )

        else:
            st.write("No hotels found")

    # ---------------- Budget Hotels ----------------

    with tab3:

        st.header("💰 Budget Friendly Hotels")

        budget_hotels = trip.get("budget", [])

        if budget_hotels:

            for hotel in budget_hotels:

                st.markdown(
                    f"""
                    <div class="hotel-card">
                     💰 {hotel['name']}
                    </div>
                    """,
                    unsafe_allow_html=True
                )

        else:
            st.write("No budget hotels found")

    # ---------------- Itinerary ----------------

    with tab4:

        st.header("🗓 Travel Itinerary")

        itinerary = trip.get("itinerary", {})

        for day, places in itinerary.items():

            with st.expander(day):

                for p in places:
                    st.write("📍", p)

    # ---------------- Map ----------------

    with tab5:

        st.header("🗺 Location Map")

        df = pd.DataFrame({
            "lat": [trip.get("lat", 0)],
            "lon": [trip.get("lon", 0)]
        })

        st.map(df)

# Footer
st.markdown("---")
st.markdown("Made with ❤️ AI Smart Trip Planner")
