"""A small bundled place index, enough to try the app with.

The plan calls for a full GeoNames dump behind `/v1/places`. This is the stopgap:
a few hundred kilobytes of major cities so the UI has a working typeahead without
a build step or a network dependency. Coordinates are the city centroid, which is
accurate enough for a chart -- moving a few kilometres shifts the ascendant by
well under an arcminute.
"""

from __future__ import annotations

# (name, region, country, latitude, longitude)
CITIES: list[tuple[str, str, str, float, float]] = [
    # --- India ---
    ("Mumbai", "Maharashtra", "IN", 19.0760, 72.8777),
    ("Delhi", "Delhi", "IN", 28.6139, 77.2090),
    ("New Delhi", "Delhi", "IN", 28.6139, 77.2090),
    ("Bengaluru", "Karnataka", "IN", 12.9716, 77.5946),
    ("Hyderabad", "Telangana", "IN", 17.3850, 78.4867),
    ("Ahmedabad", "Gujarat", "IN", 23.0225, 72.5714),
    ("Chennai", "Tamil Nadu", "IN", 13.0827, 80.2707),
    ("Kolkata", "West Bengal", "IN", 22.5726, 88.3639),
    ("Surat", "Gujarat", "IN", 21.1702, 72.8311),
    ("Pune", "Maharashtra", "IN", 18.5204, 73.8567),
    ("Jaipur", "Rajasthan", "IN", 26.9124, 75.7873),
    ("Lucknow", "Uttar Pradesh", "IN", 26.8467, 80.9462),
    ("Kanpur", "Uttar Pradesh", "IN", 26.4499, 80.3319),
    ("Nagpur", "Maharashtra", "IN", 21.1458, 79.0882),
    ("Indore", "Madhya Pradesh", "IN", 22.7196, 75.8577),
    ("Thane", "Maharashtra", "IN", 19.2183, 72.9781),
    ("Bhopal", "Madhya Pradesh", "IN", 23.2599, 77.4126),
    ("Visakhapatnam", "Andhra Pradesh", "IN", 17.6868, 83.2185),
    ("Patna", "Bihar", "IN", 25.5941, 85.1376),
    ("Vadodara", "Gujarat", "IN", 22.3072, 73.1812),
    ("Ghaziabad", "Uttar Pradesh", "IN", 28.6692, 77.4538),
    ("Ludhiana", "Punjab", "IN", 30.9010, 75.8573),
    ("Agra", "Uttar Pradesh", "IN", 27.1767, 78.0081),
    ("Nashik", "Maharashtra", "IN", 19.9975, 73.7898),
    ("Faridabad", "Haryana", "IN", 28.4089, 77.3178),
    ("Meerut", "Uttar Pradesh", "IN", 28.9845, 77.7064),
    ("Rajkot", "Gujarat", "IN", 22.3039, 70.8022),
    ("Varanasi", "Uttar Pradesh", "IN", 25.3176, 82.9739),
    ("Srinagar", "Jammu and Kashmir", "IN", 34.0837, 74.7973),
    ("Amritsar", "Punjab", "IN", 31.6340, 74.8723),
    ("Allahabad", "Uttar Pradesh", "IN", 25.4358, 81.8463),
    ("Ranchi", "Jharkhand", "IN", 23.3441, 85.3096),
    ("Coimbatore", "Tamil Nadu", "IN", 11.0168, 76.9558),
    ("Jabalpur", "Madhya Pradesh", "IN", 23.1815, 79.9864),
    ("Gwalior", "Madhya Pradesh", "IN", 26.2183, 78.1828),
    ("Vijayawada", "Andhra Pradesh", "IN", 16.5062, 80.6480),
    ("Jodhpur", "Rajasthan", "IN", 26.2389, 73.0243),
    ("Madurai", "Tamil Nadu", "IN", 9.9252, 78.1198),
    ("Raipur", "Chhattisgarh", "IN", 21.2514, 81.6296),
    ("Kota", "Rajasthan", "IN", 25.2138, 75.8648),
    ("Chandigarh", "Chandigarh", "IN", 30.7333, 76.7794),
    ("Guwahati", "Assam", "IN", 26.1445, 91.7362),
    ("Solapur", "Maharashtra", "IN", 17.6599, 75.9064),
    ("Bareilly", "Uttar Pradesh", "IN", 28.3670, 79.4304),
    ("Moradabad", "Uttar Pradesh", "IN", 28.8386, 78.7733),
    ("Mysuru", "Karnataka", "IN", 12.2958, 76.6394),
    ("Tiruchirappalli", "Tamil Nadu", "IN", 10.7905, 78.7047),
    ("Salem", "Tamil Nadu", "IN", 11.6643, 78.1460),
    ("Aligarh", "Uttar Pradesh", "IN", 27.8974, 78.0880),
    ("Bhubaneswar", "Odisha", "IN", 20.2961, 85.8245),
    ("Dehradun", "Uttarakhand", "IN", 30.3165, 78.0322),
    ("Kochi", "Kerala", "IN", 9.9312, 76.2673),
    ("Thiruvananthapuram", "Kerala", "IN", 8.5241, 76.9366),
    ("Udaipur", "Rajasthan", "IN", 24.5854, 73.7125),
    ("Ajmer", "Rajasthan", "IN", 26.4499, 74.6399),
    ("Jamshedpur", "Jharkhand", "IN", 22.8046, 86.2029),
    ("Siliguri", "West Bengal", "IN", 26.7271, 88.3953),
    ("Noida", "Uttar Pradesh", "IN", 28.5355, 77.3910),
    ("Gurugram", "Haryana", "IN", 28.4595, 77.0266),
    ("Mangaluru", "Karnataka", "IN", 12.9141, 74.8560),
    ("Shimla", "Himachal Pradesh", "IN", 31.1048, 77.1734),
    ("Panaji", "Goa", "IN", 15.4909, 73.8278),
    ("Puducherry", "Puducherry", "IN", 11.9416, 79.8083),
    ("Haridwar", "Uttarakhand", "IN", 29.9457, 78.1642),
    ("Ujjain", "Madhya Pradesh", "IN", 23.1793, 75.7849),
    ("Tirupati", "Andhra Pradesh", "IN", 13.6288, 79.4192),
    ("Imphal", "Manipur", "IN", 24.8170, 93.9368),
    ("Shillong", "Meghalaya", "IN", 25.5788, 91.8933),
    ("Gangtok", "Sikkim", "IN", 27.3389, 88.6065),
    ("Itanagar", "Arunachal Pradesh", "IN", 27.0844, 93.6053),
    ("Agartala", "Tripura", "IN", 23.8315, 91.2868),
    ("Aizawl", "Mizoram", "IN", 23.7271, 92.7176),
    ("Kohima", "Nagaland", "IN", 25.6751, 94.1086),
    ("Dispur", "Assam", "IN", 26.1433, 91.7898),
    # --- Diaspora hubs and a spread of other zones ---
    ("Kathmandu", "Bagmati", "NP", 27.7172, 85.3240),
    ("Colombo", "Western", "LK", 6.9271, 79.8612),
    ("Dhaka", "Dhaka", "BD", 23.8103, 90.4125),
    ("Karachi", "Sindh", "PK", 24.8607, 67.0011),
    ("Lahore", "Punjab", "PK", 31.5204, 74.3587),
    ("Dubai", "Dubai", "AE", 25.2048, 55.2708),
    ("Abu Dhabi", "Abu Dhabi", "AE", 24.4539, 54.3773),
    ("Doha", "Doha", "QA", 25.2854, 51.5310),
    ("Singapore", "", "SG", 1.3521, 103.8198),
    ("Kuala Lumpur", "", "MY", 3.1390, 101.6869),
    ("Bangkok", "", "TH", 13.7563, 100.5018),
    ("Hong Kong", "", "HK", 22.3193, 114.1694),
    ("Tokyo", "", "JP", 35.6762, 139.6503),
    ("Sydney", "New South Wales", "AU", -33.8688, 151.2093),
    ("Melbourne", "Victoria", "AU", -37.8136, 144.9631),
    ("Auckland", "", "NZ", -36.8485, 174.7633),
    ("London", "England", "GB", 51.5074, -0.1278),
    ("Birmingham", "England", "GB", 52.4862, -1.8904),
    ("Leicester", "England", "GB", 52.6369, -1.1398),
    ("Manchester", "England", "GB", 53.4808, -2.2426),
    ("Dublin", "", "IE", 53.3498, -6.2603),
    ("Paris", "", "FR", 48.8566, 2.3522),
    ("Frankfurt", "", "DE", 50.1109, 8.6821),
    ("Zurich", "", "CH", 47.3769, 8.5417),
    ("Nairobi", "", "KE", -1.2921, 36.8219),
    ("Johannesburg", "Gauteng", "ZA", -26.2041, 28.0473),
    ("Durban", "KwaZulu-Natal", "ZA", -29.8587, 31.0218),
    ("Port Louis", "", "MU", -20.1609, 57.5012),
    ("Toronto", "Ontario", "CA", 43.6532, -79.3832),
    ("Vancouver", "British Columbia", "CA", 49.2827, -123.1207),
    ("New York", "New York", "US", 40.7128, -74.0060),
    ("Jersey City", "New Jersey", "US", 40.7178, -74.0431),
    ("Chicago", "Illinois", "US", 41.8781, -87.6298),
    ("Houston", "Texas", "US", 29.7604, -95.3698),
    ("San Francisco", "California", "US", 37.7749, -122.4194),
    ("San Jose", "California", "US", 37.3382, -121.8863),
    ("Seattle", "Washington", "US", 47.6062, -122.3321),
    ("Los Angeles", "California", "US", 34.0522, -118.2437),
    ("Atlanta", "Georgia", "US", 33.7490, -84.3880),
    ("Boston", "Massachusetts", "US", 42.3601, -71.0589),
    ("Sao Paulo", "", "BR", -23.5505, -46.6333),
    ("Buenos Aires", "", "AR", -34.6037, -58.3816),
    ("Suva", "", "FJ", -18.1416, 178.4419),
]


def _label(name: str, region: str, country: str) -> str:
    return ", ".join(p for p in (name, region, country) if p)


def search(query: str, limit: int = 10) -> list[dict]:
    """Prefix-first substring search over the bundled cities."""
    q = query.strip().lower()
    if not q:
        return []

    starts, contains = [], []
    for name, region, country, lat, lon in CITIES:
        lowered = name.lower()
        if lowered.startswith(q):
            starts.append((name, region, country, lat, lon))
        elif q in lowered or q in region.lower():
            contains.append((name, region, country, lat, lon))

    return [
        {
            "label": _label(name, region, country),
            "name": name,
            "latitude": lat,
            "longitude": lon,
        }
        for name, region, country, lat, lon in (starts + contains)[:limit]
    ]
