def format_trip_data(
    place_name,
    attractions,
    hotels,
    budget,
    luxury,
    itinerary,
    weather,
    best_time,
    lat,
    lon
):

    return {
        "destination": place_name,
        "attractions": attractions,
        "hotels": hotels,
        "budget": budget,
        "luxury": luxury,
        "itinerary": itinerary,
        "weather": weather,
        "best_time": best_time,
        "lat": lat,
        "lon": lon
    }