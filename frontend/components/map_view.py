import folium
import streamlit as st

from streamlit_folium import st_folium



def render_map(
    latitude: float,
    longitude: float,
    destination: str,
    locations: list[dict] | None = None,
    route_geometries: list[list[list[float]]] | None = None
):
    travel_map = folium.Map(
        location=[latitude, longitude],
        zoom_start=12
    )

    # Main destination marker
    folium.Marker(
        location=[latitude, longitude],
        tooltip=destination,
        popup=destination,
        icon=folium.Icon(color="red", icon="info-sign")
    ).add_to(travel_map)

    # Attraction markers
    if locations:
        for place in locations:
            folium.Marker(
                location=[
                    place["latitude"],
                    place["longitude"],
                ],
                tooltip=place["name"],
                popup=f"Day {place["day"]}: {place["name"]}",
                icon=folium.Icon(
                    color="blue",
                    icon="map-marker"
                )
            ).add_to(travel_map)

    # Draw actual road route
    if route_geometries:
        for geometry in route_geometries:
            route_points = [
                [lat, lon]
                for lon, lat in geometry
            ]

            folium.PolyLine(
                locations=route_points,
                color="blue",
                weight=4,
                opacity=0.8,
                tooltip="Travel Route"
            ).add_to(travel_map)

    st_folium(
        travel_map,
        use_container_width=True,
        height=450
    )