import sys
import os
from datetime import datetime

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '../../backend')))

from app.database import engine, Base, SessionLocal
from app.models.models import (
    User, UserPreference, Destination, Place, Trip, TripPreference,
    Itinerary, ItineraryItem, Dependency
)
from app.security import hash_password
try:
    from extra_places import EXTRA_PLACES
except ImportError:
    EXTRA_PLACES = {}

DESTINATIONS_DATA = [
    # --- MORE TAMIL NADU DESTINATIONS ---
    {
        "name": "Kodaikanal",
        "country": "India",
        "state": "Tamil Nadu",
        "description": "Princess of Hill Stations famed for misty pine forests, star-shaped lake, Pillar Rocks, and waterfalls.",
        "latitude": 10.2381, "longitude": 77.4892,
        "destination_type": "DOMESTIC", "average_cost": 4200.0,
        "tags": ["hill_station", "nature", "peaceful", "cool", "budget", "mid_range", "nearby"],
        "places": [
            ("Kodaikanal Lake & Cycling", "ATTRACTION", "Peaceful 5km star-shaped lake with rowing boats and bicycle loop", 10.2337, 77.4898, 120, 200.0, 4.7, ["nature", "peaceful"]),
            ("Coaker's Walk", "ATTRACTION", "Cliffside pedestrian promenade offering sweeping misty valley vistas", 10.2300, 77.4930, 60, 20.0, 4.7, ["scenic", "view"]),
            ("Pillar Rocks & Guna Caves", "ATTRACTION", "Towering 400ft granite rock spires and shola forest caverns", 10.2102, 77.4682, 90, 30.0, 4.6, ["nature", "adventure"]),
            ("Pine Forest & Silver Cascade Falls", "ATTRACTION", "Shaded century-old pine grove and dramatic 180ft highway waterfall", 10.2286, 77.4562, 90, 0.0, 4.7, ["nature", "scenic"]),
            ("Dolphin's Nose Viewpoint", "ATTRACTION", "Iconic cliff ledge trail jutting above emerald canyon drops", 10.2170, 77.4900, 120, 0.0, 4.8, ["adventure", "view"]),
            ("Bryant Park & Kurinji Temple", "ATTRACTION", "Colourful hilltop botanical park and tranquil temple overlook", 10.2314, 77.4910, 75, 40.0, 4.5, ["nature"]),
            ("Altaf's Café", "RESTAURANT", "Beloved hillside café offering shawarma, falafel, and hot coffee", 10.2275, 77.4905, 60, 320.0, 4.6, ["food", "cafe"]),
            ("Cloud Street Café", "RESTAURANT", "Cozy wood-fired pizza and freshly baked chocolate desserts", 10.2360, 77.4895, 60, 400.0, 4.7, ["food", "cafe"]),
            ("Astoria Veg Restaurant", "RESTAURANT", "Reliable South Indian meals, dosas, and hot filter coffee", 10.2375, 77.4885, 60, 240.0, 4.4, ["food", "budget"]),
        ]
    },
    {
        "name": "Madurai",
        "country": "India",
        "state": "Tamil Nadu",
        "description": "Historic temple city celebrated for towering Meenakshi Amman gopurams, royal palaces, and legendary street food.",
        "latitude": 9.9252, "longitude": 78.1198,
        "destination_type": "NEARBY", "average_cost": 2100.0,
        "tags": ["heritage", "spirituality", "food", "culture", "nearby", "budget", "ultra_budget"],
        "places": [
            ("Meenakshi Amman Temple", "ATTRACTION", "Dazzling Dravidian temple complex with 14 colourful sculpted towers", 9.9195, 78.1193, 120, 0.0, 4.9, ["heritage", "spirituality"]),
            ("Thirumalai Nayakkar Palace", "ATTRACTION", "17th-century Indo-Saracenic royal palace with giant pillars", 9.9152, 78.1238, 75, 50.0, 4.6, ["heritage", "palace"]),
            ("Gandhi Memorial Museum", "ATTRACTION", "Historic palace museum chronicling India's freedom movement", 9.9296, 78.1387, 90, 0.0, 4.7, ["culture", "heritage"]),
            ("Alagar Kovil & Pazhamudhir Cholai", "ATTRACTION", "Scenic forested hill shrine set 21km northeast of Madurai", 10.0745, 78.2130, 120, 0.0, 4.7, ["nature", "spirituality"]),
            ("Vandiyur Mariamman Teppakulam", "ATTRACTION", "Massive historic stepped temple tank with serene island shrine", 9.9082, 78.1483, 60, 0.0, 4.6, ["heritage", "peaceful"]),
            ("Samanar Hills (Keelakuyilkudi)", "ATTRACTION", "Ancient Jain rock beds and sunset hilltop views over paddy fields", 9.9140, 78.0410, 90, 0.0, 4.7, ["scenic", "adventure"]),
            ("Murugan Idli Shop", "RESTAURANT", "Iconic Madurai tiffin stop famed for fluffy idlis and four chutneys", 9.9210, 78.1180, 45, 180.0, 4.7, ["food", "budget"]),
            ("Famous Jigarthanda", "RESTAURANT", "Legendary cold almond-gum milk dessert exclusive to Madurai", 9.9182, 78.1220, 30, 120.0, 4.9, ["food", "budget"]),
            ("Amma Mess / Konar Mess", "RESTAURANT", "Authentic Chettinad and Madurai homestyle banana-leaf meals", 9.9240, 78.1250, 60, 320.0, 4.7, ["food"]),
        ]
    },
    {
        "name": "Rameshwaram",
        "country": "India",
        "state": "Tamil Nadu",
        "description": "Sacred island town connected by the iconic Pamban sea bridge, turquoise shores, and serene Dhanushkodi.",
        "latitude": 9.2876, "longitude": 79.3129,
        "destination_type": "DOMESTIC", "average_cost": 2600.0,
        "tags": ["spirituality", "beach", "heritage", "peaceful", "budget", "nearby"],
        "places": [
            ("Ramanathaswamy Temple", "ATTRACTION", "Famed for the world's longest intricately carved temple corridors", 9.2881, 79.3174, 120, 0.0, 4.9, ["spirituality", "heritage"]),
            ("Dhanushkodi Ghost Town & Beach", "ATTRACTION", "Dramatic sandbar where Bay of Bengal meets the Indian Ocean", 9.1790, 79.4180, 150, 0.0, 4.9, ["beach", "scenic"]),
            ("Pamban Sea Bridge Viewpoint", "ATTRACTION", "Iconic railway sea bridge spanning emerald coastal straits", 9.2810, 79.2220, 60, 0.0, 4.8, ["scenic", "heritage"]),
            ("Dr. APJ Abdul Kalam Memorial", "ATTRACTION", "Inspiring museum honouring India's beloved People's President", 9.2849, 79.2662, 75, 0.0, 4.8, ["culture", "heritage"]),
            ("Agni Theertham Beach", "ATTRACTION", "Calm sunrise shoreline adjacent to the main temple entrance", 9.2882, 79.3198, 60, 0.0, 4.6, ["beach", "peaceful"]),
            ("Kothandaramaswamy Temple", "ATTRACTION", "Tranquil coastal shrine ringed by turquoise lagoon flats", 9.2230, 79.3735, 60, 0.0, 4.7, ["peaceful", "spirituality"]),
            ("Ahaan Restaurant", "RESTAURANT", "Popular clean spot serving South Indian thalis and coastal snacks", 9.2890, 79.3140, 60, 280.0, 4.5, ["food"]),
            ("Sri Saravana Bhavan Rameshwaram", "RESTAURANT", "Classic vegetarian tiffin and rice meals near the temple", 9.2865, 79.3160, 45, 220.0, 4.5, ["food", "budget"]),
            ("Tamil Nadu Hotel Sea View", "RESTAURANT", "Breezy coastal dining overlooking Pamban waters", 9.2870, 79.3100, 60, 320.0, 4.4, ["food"]),
        ]
    },
    {
        "name": "Kanyakumari",
        "country": "India",
        "state": "Tamil Nadu",
        "description": "India's southernmost tip famous for dramatic sunrise-sunset horizons, Vivekananda Rock, and coastal forts.",
        "latitude": 8.0883, "longitude": 77.5385,
        "destination_type": "DOMESTIC", "average_cost": 2500.0,
        "tags": ["beach", "heritage", "spirituality", "scenic", "peaceful", "budget", "nearby"],
        "places": [
            ("Vivekananda Rock Memorial", "ATTRACTION", "Iconic granite island monument reached by ferry across three seas", 8.0781, 77.5554, 120, 100.0, 4.9, ["heritage", "scenic"]),
            ("Thiruvalluvar Statue", "ATTRACTION", "Towering 133ft stone statue celebrating the classical Tamil poet", 8.0778, 77.5540, 60, 50.0, 4.8, ["heritage", "culture"]),
            ("Sunset Viewpoint & Triveni Sangam", "ATTRACTION", "Rare coastal meeting point of three oceans glowing at dusk", 8.0785, 77.5500, 60, 0.0, 4.8, ["scenic", "peaceful"]),
            ("Vattakottai Sea Fort", "ATTRACTION", "18th-century granite fort backed by hills and ocean surf", 8.1260, 77.5653, 90, 0.0, 4.7, ["heritage", "beach"]),
            ("Padmanabhapuram Palace", "ATTRACTION", "Asia's largest preserved carved wooden royal palace nearby", 8.2508, 77.3267, 120, 50.0, 4.9, ["heritage", "palace"]),
            ("Thirparappu Waterfalls", "ATTRACTION", "Scenic cascading river fall framed by lush Kanyakumari hills", 8.3917, 77.2602, 90, 30.0, 4.6, ["nature"]),
            ("Saravana Veg Kanyakumari", "RESTAURANT", "Trusted stop for crispy dosas, idlis, and South Indian meals", 8.0835, 77.5475, 45, 220.0, 4.5, ["food", "budget"]),
            ("The Ocean Restaurant", "RESTAURANT", "Relaxed seafront dining serving regional curries and fresh fish", 8.0810, 77.5515, 60, 380.0, 4.5, ["food"]),
            ("Triveni Café", "RESTAURANT", "Calm coastal tea and snack stop near the ferry jetty", 8.0800, 77.5505, 45, 190.0, 4.4, ["food", "cafe"]),
        ]
    },
    {
        "name": "Thanjavur",
        "country": "India",
        "state": "Tamil Nadu",
        "description": "Cultural cradle of Chola art, home to the UNESCO Brihadeeswarar Big Temple and bronze crafts.",
        "latitude": 10.7870, "longitude": 79.1378,
        "destination_type": "NEARBY", "average_cost": 1700.0,
        "tags": ["heritage", "culture", "spirituality", "peaceful", "nearby", "budget", "ultra_budget"],
        "places": [
            ("Brihadeeswarar Big Temple", "ATTRACTION", "UNESCO 11th-century Chola masterpiece with a 216ft granite vimana", 10.7828, 79.1318, 120, 0.0, 4.9, ["heritage", "spirituality"]),
            ("Thanjavur Maratha Palace & Library", "ATTRACTION", "Historic royal complex housing rare palm-leaf manuscripts", 10.7918, 79.1370, 90, 50.0, 4.6, ["heritage", "culture"]),
            ("Art Gallery & Bronze Museum", "ATTRACTION", "World-renowned Chola bronze sculpture collection inside the palace", 10.7924, 79.1365, 75, 40.0, 4.7, ["culture", "heritage"]),
            ("Sivaganga Park & Tank", "ATTRACTION", "Quiet landscaped garden moat perfect for evening walks", 10.7860, 79.1325, 60, 0.0, 4.4, ["peaceful", "nature"]),
            ("Airavatesvara Temple (Darasuram)", "ATTRACTION", "Intricate UNESCO Chola chariot temple near Kumbakonam", 10.9483, 79.3566, 90, 0.0, 4.8, ["heritage", "monuments"]),
            ("Kallanai Grand Anicut Dam", "ATTRACTION", "2,000-year-old ancient stone river dam built by Karikala Chola", 10.8313, 78.8186, 90, 0.0, 4.7, ["heritage", "scenic"]),
            ("Sathars Restaurant", "RESTAURANT", "Beloved local eatery famed for Thanjavur biryani and meals", 10.7865, 79.1385, 60, 260.0, 4.6, ["food"]),
            ("Vasantha Bhavan Thanjavur", "RESTAURANT", "Classic vegetarian tiffin, pongal, and filter coffee", 10.7850, 79.1390, 45, 200.0, 4.5, ["food", "budget"]),
            ("Thillana Dining Hall", "RESTAURANT", "Traditional banana-leaf regional lunch experience", 10.7890, 79.1410, 60, 290.0, 4.5, ["food"]),
        ]
    },
    {
        "name": "Yercaud",
        "country": "India",
        "state": "Tamil Nadu",
        "description": "Jewel of the South nestled in the Shevaroy Hills above Salem with coffee plantations and misty lake views.",
        "latitude": 11.7753, "longitude": 78.2093,
        "destination_type": "NEARBY", "average_cost": 2200.0,
        "tags": ["hill_station", "hills", "nature", "peaceful", "nearby", "budget", "cool"],
        "places": [
            ("Emerald Lake & Boathouse", "ATTRACTION", "Tranquil natural hill lake shaded by towering silk-oak trees", 11.7801, 78.2089, 90, 150.0, 4.6, ["nature", "peaceful"]),
            ("Lady's Seat & Pagoda Point", "ATTRACTION", "Cliff viewpoints overlooking Salem city lights and hairpin loops", 11.7705, 78.2030, 75, 0.0, 4.7, ["scenic", "view"]),
            ("Kiliyur Falls", "ATTRACTION", "Scenic 300ft waterfall reached via a forested stone-step trail", 11.7722, 78.2008, 120, 0.0, 4.7, ["nature", "adventure"]),
            ("Botanical Garden & Orchidarium", "ATTRACTION", "Rare mountain orchids and cool shaded hillside walkways", 11.7765, 78.2065, 75, 30.0, 4.5, ["nature"]),
            ("Shevaroy Hills Temple Peak", "ATTRACTION", "Highest ridge summit in Yercaud offering cloud-level panoramas", 11.8322, 78.2111, 90, 0.0, 4.6, ["scenic", "spirituality"]),
            ("32km Loop Road Coffee Estate Drive", "ATTRACTION", "Quiet scenic circuit past pepper vines and Arabica estates", 11.8050, 78.2180, 120, 0.0, 4.7, ["nature", "scenic"]),
            ("Sweet Rascal Café", "RESTAURANT", "Popular hillside café serving hot coffee, burgers, and desserts", 11.7780, 78.2105, 60, 320.0, 4.5, ["food", "cafe"]),
            ("Sri Saravana Bhavan Yercaud", "RESTAURANT", "Clean vegetarian breakfasts and warm hill-station meals", 11.7795, 78.2112, 45, 220.0, 4.4, ["food", "budget"]),
            ("The Brook Restaurant", "RESTAURANT", "Cozy courtyard dining overlooking green coffee slopes", 11.7820, 78.2140, 75, 420.0, 4.5, ["food"]),
        ]
    },
    # --- SOUTH INDIA (NEARBY MICRO / BUDGET / MID-RANGE) ---
    {
        "name": "Pondicherry",
        "country": "India",
        "state": "Puducherry",
        "description": "Former French colony offering cobblestone streets, mustard-yellow villas, peaceful beaches, and artisanal bakeries.",
        "latitude": 11.9416, "longitude": 79.8083,
        "destination_type": "NEARBY", "average_cost": 1800.0,
        "tags": ["peaceful", "beach", "french_quarter", "heritage", "food", "nearby", "budget", "cafe"],
        "places": [
            ("Baker Street Café", "RESTAURANT", "Famous French bakery with fresh croissants and coffee", 11.9338, 79.8335, 60, 250.0, 4.7, ["food", "cafe"]),
            ("Promenade Rock Beach", "ATTRACTION", "Iconic 1.2km seafront boardwalk in White Town", 11.9340, 79.8350, 90, 0.0, 4.8, ["beach", "peaceful"]),
            ("Villa Shanti", "RESTAURANT", "Courtyard dining with classic Franco-Tamil fusion cuisine", 11.9320, 79.8328, 75, 500.0, 4.7, ["food"]),
            ("Auroville Matrimandir", "ATTRACTION", "Experimental township dedicated to human unity and tranquility", 11.9900, 79.8100, 120, 100.0, 4.6, ["peaceful", "culture"]),
            ("Paradise Beach", "ATTRACTION", "Secluded sandy beach reached by a scenic boat ride", 11.8780, 79.8210, 120, 300.0, 4.7, ["beach", "nature"])
        ]
    },
    {
        "name": "Mahabalipuram",
        "country": "India",
        "state": "Tamil Nadu",
        "description": "Ancient coastal town renowned for 7th-century UNESCO rock-cut Shore Temples and stone carvings along ECR.",
        "latitude": 12.6269, "longitude": 80.1927,
        "destination_type": "NEARBY", "average_cost": 1100.0,
        "tags": ["heritage", "beach", "monuments", "peaceful", "nearby", "budget", "ultra_budget"],
        "places": [
            ("Shore Temple", "ATTRACTION", "7th-century Dravidian granite temple overlooking the Bay of Bengal", 12.6167, 80.1994, 90, 40.0, 4.8, ["heritage", "beach"]),
            ("Pancha Rathas", "ATTRACTION", "Monolithic rock-cut chariot structures from the Pallava era", 12.6133, 80.1925, 60, 40.0, 4.7, ["heritage", "monuments"]),
            ("Arjuna's Penance & Butterball", "ATTRACTION", "Giant open-air rock relief and balancing boulder park", 12.6194, 80.1930, 60, 0.0, 4.8, ["monuments", "peaceful"]),
            ("Moonrakers Seafood Shack", "RESTAURANT", "Popular laid-back café serving fresh coastal seafood", 12.6202, 80.1965, 75, 350.0, 4.5, ["food", "beach"])
        ]
    },
    {
        "name": "Kanchipuram",
        "country": "India",
        "state": "Tamil Nadu",
        "description": "City of a Thousand Temples celebrated for ancient Pallava architecture and world-famous silk sarees.",
        "latitude": 12.8342, "longitude": 79.7036,
        "destination_type": "NEARBY", "average_cost": 900.0,
        "tags": ["heritage", "spirituality", "culture", "shopping", "nearby", "ultra_budget", "budget"],
        "places": [
            ("Kailasanathar Temple", "ATTRACTION", "Oldest sandstone temple in Kanchipuram with intricate carvings", 12.8422, 79.6897, 75, 0.0, 4.8, ["heritage", "peaceful"]),
            ("Ekambareswarar Temple", "ATTRACTION", "Grand temple featuring one of India's tallest gopurams", 12.8476, 79.6997, 90, 20.0, 4.7, ["spirituality", "heritage"]),
            ("Saravana Bhavan / Local Mess", "RESTAURANT", "Authentic South Indian idli, dosa, and filter coffee", 12.8350, 79.7050, 45, 180.0, 4.5, ["food", "budget"]),
            ("Kanchipuram Silk Weaving Cluster", "ATTRACTION", "Watch master weavers craft traditional handloom silk sarees", 12.8310, 79.7010, 60, 0.0, 4.6, ["shopping", "culture"])
        ]
    },
    {
        "name": "Yelagiri",
        "country": "India",
        "state": "Tamil Nadu",
        "description": "Quiet Eastern Ghats hill retreat ideal for quick weekend escapes, lake boating, and easy forest treks.",
        "latitude": 12.5786, "longitude": 78.6384,
        "destination_type": "NEARBY", "average_cost": 1600.0,
        "tags": ["hills", "nature", "peaceful", "adventure", "nearby", "budget"],
        "places": [
            ("Punganoor Lake & Park", "ATTRACTION", "Calm artificial lake with pedal boating and gardens", 12.5831, 78.6416, 75, 100.0, 4.4, ["nature", "peaceful"]),
            ("Swamimalai Hill Trek", "ATTRACTION", "Scenic 3km trail to the highest viewpoint in Yelagiri", 12.5670, 78.6225, 120, 0.0, 4.6, ["adventure", "nature"]),
            ("Nilavoor Viewpoint Café", "RESTAURANT", "Simple hillside eatery serving hot bajji, tea, and local meals", 12.5860, 78.6480, 60, 220.0, 4.3, ["food", "view"])
        ]
    },
    {
        "name": "Nandi Hills",
        "country": "India",
        "state": "Karnataka",
        "description": "Misty sunrise fortress perched 1,478m above sea level near Bangalore with sweeping cloud-line views.",
        "latitude": 13.3702, "longitude": 77.6835,
        "destination_type": "NEARBY", "average_cost": 1000.0,
        "tags": ["hills", "nature", "peaceful", "adventure", "nearby", "ultra_budget", "budget"],
        "places": [
            ("Tipu's Drop Viewpoint", "ATTRACTION", "Dramatic cliff-edge sunrise vista overlooking green plains", 13.3705, 77.6820, 75, 20.0, 4.8, ["nature", "scenic"]),
            ("Bhoga Nandeeshwara Temple", "ATTRACTION", "9th-century stone temple complex at the hill base", 13.3863, 77.6942, 60, 0.0, 4.7, ["heritage", "peaceful"]),
            ("Nandi Upachar / Indian Paratha Co.", "RESTAURANT", "Popular highway breakfast stop famous for stuffed parathas", 13.3200, 77.6800, 60, 250.0, 4.6, ["food"])
        ]
    },
    {
        "name": "Mysore",
        "country": "India",
        "state": "Karnataka",
        "description": "Royal heritage city famed for its illuminated palace, silk markets, sandalwood crafts, and iconic Mysore pak.",
        "latitude": 12.2958, "longitude": 76.6394,
        "destination_type": "NEARBY", "average_cost": 2600.0,
        "tags": ["heritage", "culture", "food", "peaceful", "nearby", "budget", "mid_range"],
        "places": [
            ("Mysore Palace", "ATTRACTION", "Opulent Indo-Saracenic royal residence with evening illumination", 12.3051, 76.6551, 120, 100.0, 4.9, ["heritage", "palace"]),
            ("Chamundi Hill Temple", "ATTRACTION", "Hilltop shrine reached via 1,000 stone steps with city panorama", 12.2724, 76.6701, 90, 50.0, 4.7, ["spirituality", "view"]),
            ("Mylari Dosa", "RESTAURANT", "Legendary eatery famous for butter-soft Mysore masala dosa", 12.3130, 76.6630, 45, 160.0, 4.7, ["food", "budget"]),
            ("Brindavan Gardens", "ATTRACTION", "Terraced garden known for musical fountain shows", 12.4215, 76.5728, 90, 50.0, 4.5, ["nature", "fun"])
        ]
    },
    {
        "name": "Coorg",
        "country": "India",
        "state": "Karnataka",
        "description": "Scotland of India blanketed in coffee estates, misty Western Ghats peaks, and cascading waterfalls.",
        "latitude": 12.3375, "longitude": 75.8069,
        "destination_type": "DOMESTIC", "average_cost": 5500.0,
        "tags": ["hill_station", "nature", "peaceful", "adventure", "coffee", "mid_range"],
        "places": [
            ("Abbey Falls", "ATTRACTION", "Scenic waterfall tucked inside spice and coffee plantations", 12.4566, 75.7166, 75, 50.0, 4.6, ["nature", "scenic"]),
            ("Raja's Seat", "ATTRACTION", "Sunset pavilion offering sweeping views of green valleys", 12.4150, 75.7365, 60, 20.0, 4.7, ["peaceful", "view"]),
            ("Coffee Estate Plantation Walk", "ATTRACTION", "Guided tour through shade-grown Arabica coffee farms", 12.3600, 75.7800, 120, 450.0, 4.8, ["nature", "food"]),
            ("Coorg Cuisine Restaurant", "RESTAURANT", "Authentic Kodagu home-style meals and fresh estate coffee", 12.4210, 75.7385, 75, 450.0, 4.6, ["food", "local"])
        ]
    },
    {
        "name": "Chikmagalur",
        "country": "India",
        "state": "Karnataka",
        "description": "Serene coffee country home to Karnataka's highest peak Mullayanagiri and quiet homestays.",
        "latitude": 13.3161, "longitude": 75.7720,
        "destination_type": "DOMESTIC", "average_cost": 4800.0,
        "tags": ["hill_station", "nature", "peaceful", "adventure", "trekking", "mid_range"],
        "places": [
            ("Mullayanagiri Peak", "ATTRACTION", "Highest peak in Karnataka with breathtaking ridge trails", 13.3909, 75.7213, 150, 0.0, 4.8, ["adventure", "nature"]),
            ("Hebbe Falls", "ATTRACTION", "Two-tiered forest waterfall surrounded by coffee estates", 13.5419, 75.7253, 120, 500.0, 4.7, ["nature"]),
            ("Town Canteen / Siri Café", "RESTAURANT", "Cozy café serving local malnad food and filter coffee", 13.3175, 75.7750, 60, 350.0, 4.6, ["food", "cafe"])
        ]
    },
    {
        "name": "Gokarna",
        "country": "India",
        "state": "Karnataka",
        "description": "Laid-back coastal escape combining crescent cliff beaches, sunset treks, and bohemian cafés.",
        "latitude": 14.5479, "longitude": 74.3188,
        "destination_type": "DOMESTIC", "average_cost": 3800.0,
        "tags": ["beach", "peaceful", "nature", "adventure", "fun", "budget", "mid_range"],
        "places": [
            ("Om Beach", "ATTRACTION", "Distinctive Om-shaped beach ideal for kayaking and sunsets", 14.5194, 74.3219, 150, 0.0, 4.8, ["beach", "peaceful"]),
            ("Kudle Beach Trail", "ATTRACTION", "Scenic cliffside walk linking Gokarna's quiet coves", 14.5284, 74.3159, 90, 0.0, 4.8, ["adventure", "beach"]),
            ("Namaste Café", "RESTAURANT", "Beachfront café known for wood-fired pizzas and smoothies", 14.5189, 74.3228, 75, 450.0, 4.6, ["food", "beach"])
        ]
    },
    {
        "name": "Ooty",
        "country": "India",
        "state": "Tamil Nadu",
        "description": "Nilgiri hill station surrounded by misty tea plantations, heritage toy train rides, and cool climate.",
        "latitude": 11.4102, "longitude": 76.6950,
        "destination_type": "DOMESTIC", "average_cost": 6500.0,
        "tags": ["hill_station", "nature", "tea_gardens", "peaceful", "cool", "mid_range"],
        "places": [
            ("Doddabetta Peak", "ATTRACTION", "Highest mountain peak in the Nilgiris with telescope house", 11.4005, 76.7347, 90, 50.0, 4.6, ["scenic", "nature"]),
            ("Ooty Botanical Gardens", "ATTRACTION", "Lush 55-acre terraced garden with rare flora and fossil tree", 11.4170, 76.7130, 90, 50.0, 4.5, ["nature", "peaceful"]),
            ("Nilgiri Mountain Toy Train", "ATTRACTION", "UNESCO heritage steam/rack rail journey through pine hills", 11.4070, 76.6915, 120, 300.0, 4.9, ["heritage", "scenic"]),
            ("Earl's Secret", "RESTAURANT", "Glasshouse dining serving continental and Nilgiri tea pairings", 11.4140, 76.6990, 75, 650.0, 4.6, ["food"])
        ]
    },
    {
        "name": "Munnar",
        "country": "India",
        "state": "Kerala",
        "description": "Lush green hill station in Kerala's Western Ghats famous for emerald tea estates and waterfalls.",
        "latitude": 10.0889, "longitude": 77.0595,
        "destination_type": "DOMESTIC", "average_cost": 7500.0,
        "tags": ["nature", "hill_station", "tea_gardens", "peaceful", "hills", "scenic", "mid_range"],
        "places": [
            ("Tata Tea Museum & Estate", "ATTRACTION", "Guided tea processing tour and fresh hill-tea tasting", 10.0950, 77.0650, 90, 150.0, 4.7, ["culture", "nature"]),
            ("Eravikulam National Park", "ATTRACTION", "Rolling grasslands home to the endangered Nilgiri Tahr", 10.1746, 77.0528, 150, 200.0, 4.8, ["nature", "adventure"]),
            ("Top Station Viewpoint", "ATTRACTION", "High-altitude vista overlooking Tamil Nadu valleys", 10.1257, 77.2463, 90, 0.0, 4.8, ["scenic", "peaceful"]),
            ("Rapsy Restaurant", "RESTAURANT", "Beloved local eatery for Kerala parotta and spicy curries", 10.0880, 77.0600, 60, 300.0, 4.5, ["food"])
        ]
    },
    {
        "name": "Kochi",
        "country": "India",
        "state": "Kerala",
        "description": "Historic port city blending Portuguese heritage, iconic Chinese fishing nets, cafés, and contemporary art.",
        "latitude": 9.9312, "longitude": 76.2673,
        "destination_type": "DOMESTIC", "average_cost": 5200.0,
        "tags": ["heritage", "food", "culture", "beach", "peaceful", "mid_range"],
        "places": [
            ("Fort Kochi Chinese Fishing Nets", "ATTRACTION", "Centuries-old cantilevered fishing nets at sunset", 9.9679, 76.2422, 60, 0.0, 4.7, ["heritage", "scenic"]),
            ("Jew Town & Mattancherry Palace", "ATTRACTION", "Spice markets, antique lanes, and historic Kerala murals", 9.9577, 76.2594, 120, 50.0, 4.6, ["heritage", "shopping"]),
            ("Kashi Art Café", "RESTAURANT", "Courtyard art gallery café serving artisanal breakfasts", 9.9652, 76.2435, 75, 450.0, 4.7, ["food", "cafe"])
        ]
    },
    {
        "name": "Alleppey",
        "country": "India",
        "state": "Kerala",
        "description": "Venice of the East famed for tranquil emerald backwaters, palm-fringed lagoons, and houseboat cruises.",
        "latitude": 9.4981, "longitude": 76.3388,
        "destination_type": "DOMESTIC", "average_cost": 6800.0,
        "tags": ["peaceful", "nature", "backwaters", "relaxation", "mid_range", "luxury"],
        "places": [
            ("Alleppey Backwater Shikara Cruise", "ATTRACTION", "Peaceful canoe or houseboat glide through narrow canals", 9.4930, 76.3420, 180, 900.0, 4.9, ["peaceful", "nature"]),
            ("Marari Beach", "ATTRACTION", "Calm golden beach framed by swaying coconut groves", 9.6010, 76.2980, 120, 0.0, 4.7, ["beach", "relaxation"]),
            ("Thaff Delicacy", "RESTAURANT", "Popular spot serving Kerala sadya and pearl spot fish", 9.4960, 76.3330, 60, 350.0, 4.5, ["food"])
        ]
    },
    {
        "name": "Varkala",
        "country": "India",
        "state": "Kerala",
        "description": "Dramatic red laterite cliffs overlooking the Arabian Sea with cliffside cafés, yoga, and surf.",
        "latitude": 8.7379, "longitude": 76.7163,
        "destination_type": "DOMESTIC", "average_cost": 4500.0,
        "tags": ["beach", "peaceful", "relaxation", "cafe", "nature", "budget", "mid_range"],
        "places": [
            ("Varkala Cliff Promenade", "ATTRACTION", "Panoramic ocean-view cliff walkway lined with boho shops", 8.7355, 76.7032, 120, 0.0, 4.9, ["beach", "scenic"]),
            ("Janardanaswamy Temple", "ATTRACTION", "2,000-year-old coastal temple overlooking Papanasam beach", 8.7324, 76.7082, 60, 0.0, 4.7, ["heritage", "spirituality"]),
            ("Darjeeling Café", "RESTAURANT", "Oceanfront cliff café famous for seafood platters and sunsets", 8.7365, 76.7026, 75, 450.0, 4.7, ["food", "cafe"])
        ]
    },
    {
        "name": "Wayanad",
        "country": "India",
        "state": "Kerala",
        "description": "Forested highland district known for misty peaks, Edakkal prehistoric caves, spice gardens, and wildlife.",
        "latitude": 11.6854, "longitude": 76.1320,
        "destination_type": "DOMESTIC", "average_cost": 5400.0,
        "tags": ["nature", "hill_station", "adventure", "peaceful", "mid_range"],
        "places": [
            ("Edakkal Caves", "ATTRACTION", "Hilltop natural caves containing 6,000-year-old petroglyphs", 11.6263, 76.2345, 120, 50.0, 4.7, ["heritage", "adventure"]),
            ("Banasura Sagar Dam", "ATTRACTION", "India's largest earthen dam ringed by misty mountain peaks", 11.6708, 75.9570, 90, 60.0, 4.7, ["nature", "scenic"]),
            ("Wilton Restaurant", "RESTAURANT", "Hearty Kerala Malabar biryani and homestyle dishes", 11.6085, 76.0825, 60, 350.0, 4.5, ["food"])
        ]
    },
    {
        "name": "Hampi",
        "country": "India",
        "state": "Karnataka",
        "description": "Surreal UNESCO landscape of giant boulders and ruined 14th-century Vijayanagara empire temples.",
        "latitude": 15.3350, "longitude": 76.4600,
        "destination_type": "DOMESTIC", "average_cost": 3200.0,
        "tags": ["heritage", "monuments", "peaceful", "adventure", "budget", "mid_range"],
        "places": [
            ("Virupaksha Temple & Stone Chariot", "ATTRACTION", "Iconic Vijayanagara temple complex and carved Vittala chariot", 15.3350, 76.4600, 150, 40.0, 4.9, ["heritage", "monuments"]),
            ("Matanga Hill Sunrise", "ATTRACTION", "Best panoramic sunrise vantage over the entire boulder valley", 15.3340, 76.4690, 90, 0.0, 4.9, ["adventure", "scenic"]),
            ("Mango Tree Restaurant", "RESTAURANT", "Relaxed garden café serving South Indian thalis and pancakes", 15.3370, 76.4615, 60, 280.0, 4.6, ["food"])
        ]
    },
    {
        "name": "Hyderabad",
        "country": "India",
        "state": "Telangana",
        "description": "City of Pearls celebrated for Charminar, Golconda Fort, Hussain Sagar, and legendary Hyderabadi biryani.",
        "latitude": 17.3850, "longitude": 78.4867,
        "destination_type": "DOMESTIC", "average_cost": 4800.0,
        "tags": ["heritage", "food", "culture", "shopping", "mid_range", "budget"],
        "places": [
            ("Charminar & Laad Bazaar", "ATTRACTION", "Iconic 1591 four-minaret monument and bangle market", 17.3616, 78.4747, 90, 25.0, 4.7, ["heritage", "shopping"]),
            ("Golconda Fort", "ATTRACTION", "Acoustic medieval fortress offering sunset light-and-sound shows", 17.3833, 78.4011, 150, 50.0, 4.8, ["heritage", "monuments"]),
            ("Paradise / Bawarchi Biryani", "RESTAURANT", "Authentic slow-cooked Hyderabadi dum biryani and Irani chai", 17.4062, 78.4971, 75, 400.0, 4.7, ["food"])
        ]
    },

    # --- NORTH INDIA ---
    {
        "name": "Delhi",
        "country": "India",
        "state": "Delhi NCR",
        "description": "India's historic capital combining Mughal monuments, vibrant bazaars, and modern metropolis.",
        "latitude": 28.6139, "longitude": 77.2090,
        "destination_type": "DOMESTIC", "average_cost": 16000.0,
        "tags": ["heritage", "monuments", "food", "culture", "flight_destination", "mid_range", "luxury"],
        "places": [
            ("Qutub Minar & Mehrauli Complex", "ATTRACTION", "UNESCO World Heritage 73m victory tower", 28.5245, 77.1855, 120, 40.0, 4.7, ["heritage", "monuments"]),
            ("Humayun's Tomb & Lodhi Garden", "ATTRACTION", "Mughal garden tomb that inspired the Taj Mahal", 28.5933, 77.2507, 120, 40.0, 4.8, ["heritage", "peaceful"]),
            ("Chandni Chowk Street Food Walk", "RESTAURANT", "Old Delhi heritage lanes serving paranthas, chaat, and jalebi", 28.6506, 77.2303, 90, 350.0, 4.8, ["food", "culture"]),
            ("Bukhara Restaurant", "RESTAURANT", "Iconic North Indian tandoori dining experience at ITC Maurya", 28.5975, 77.1735, 120, 1800.0, 4.9, ["food", "luxury"])
        ]
    },
    {
        "name": "Agra",
        "country": "India",
        "state": "Uttar Pradesh",
        "description": "Home to the world-famous Taj Mahal and majestic Agra Fort along the Yamuna River.",
        "latitude": 27.1767, "longitude": 78.0081,
        "destination_type": "NEARBY", "average_cost": 3200.0,
        "tags": ["heritage", "monuments", "culture", "nearby", "budget", "mid_range"],
        "places": [
            ("Taj Mahal", "ATTRACTION", "Ivory-white marble mausoleum and UNESCO Wonder of the World", 27.1751, 78.0421, 150, 50.0, 4.9, ["heritage", "monuments"]),
            ("Agra Fort", "ATTRACTION", "Massive red sandstone imperial fortress facing the Taj", 27.1795, 78.0211, 120, 50.0, 4.8, ["heritage"]),
            ("Mehtab Bagh Sunset Point", "ATTRACTION", "Charbagh garden across the Yamuna with serene Taj reflections", 27.1800, 78.0420, 60, 25.0, 4.7, ["peaceful", "view"]),
            ("Pinch of Spice", "RESTAURANT", "Popular dining spot for rich Mughlai curries and kebabs", 27.1620, 78.0450, 75, 650.0, 4.6, ["food"])
        ]
    },
    {
        "name": "Jaipur",
        "country": "India",
        "state": "Rajasthan",
        "description": "The Pink City of Rajasthan known for majestic forts, Amber Palace, vibrant bazaars, and royal heritage.",
        "latitude": 26.9124, "longitude": 75.7873,
        "destination_type": "DOMESTIC", "average_cost": 8500.0,
        "tags": ["heritage", "palaces", "culture", "shopping", "food", "mid_range", "luxury"],
        "places": [
            ("Amber Palace", "ATTRACTION", "Hilltop Rajput fort palace with intricate mirror-work Sheesh Mahal", 26.9855, 75.8513, 150, 100.0, 4.9, ["heritage", "palace"]),
            ("Hawa Mahal & City Palace", "ATTRACTION", "Iconic pink honeycomb facade and royal courtyard museums", 26.9239, 75.8267, 120, 250.0, 4.8, ["heritage", "culture"]),
            ("Nahargarh Fort Sunset View", "ATTRACTION", "Aravalli ridge fort overlooking the entire illuminated Pink City", 26.9373, 75.8155, 90, 50.0, 4.8, ["scenic", "view"]),
            ("Laxmi Misthan Bhandar (LMB)", "RESTAURANT", "Classic Johari Bazaar eatery famous for Dal Baati Churma", 26.9212, 75.8264, 75, 450.0, 4.6, ["food"])
        ]
    },
    {
        "name": "Udaipur",
        "country": "India",
        "state": "Rajasthan",
        "description": "City of Lakes renowned for marble palaces, romantic sunset boat rides, and serene Aravalli backdrops.",
        "latitude": 24.5854, "longitude": 73.7125,
        "destination_type": "DOMESTIC", "average_cost": 11500.0,
        "tags": ["heritage", "palaces", "peaceful", "luxury", "mid_range", "culture"],
        "places": [
            ("City Palace Udaipur", "ATTRACTION", "Expansive lakeside royal palace complex with glittering courtyards", 24.5764, 73.6835, 150, 350.0, 4.9, ["heritage", "palace"]),
            ("Lake Pichola Sunset Boat Ride", "ATTRACTION", "Tranquil boat cruise past Taj Lake Palace and Jag Mandir", 24.5714, 73.6808, 60, 450.0, 4.9, ["peaceful", "scenic"]),
            ("Ambrai Restaurant", "RESTAURANT", "Lakeside candlelit dining with panoramic palace views", 24.5784, 73.6802, 90, 1200.0, 4.8, ["food", "luxury"])
        ]
    },
    {
        "name": "Rishikesh",
        "country": "India",
        "state": "Uttarakhand",
        "description": "Yoga capital of the world set against the Himalayan foothills, river rafting, and sacred Ganga Aarti.",
        "latitude": 30.0869, "longitude": 78.2676,
        "destination_type": "DOMESTIC", "average_cost": 3800.0,
        "tags": ["peaceful", "spirituality", "adventure", "nature", "budget", "mid_range"],
        "places": [
            ("Triveni Ghat Ganga Aarti", "ATTRACTION", "Peaceful sunset river prayer ceremony with oil lamps and chants", 30.1049, 78.2995, 75, 0.0, 4.9, ["spirituality", "peaceful"]),
            ("White Water River Rafting", "ATTRACTION", "Thrilling 16km Ganges rapid stretch from Shivpuri to Ram Jhula", 30.1350, 78.3850, 180, 900.0, 4.8, ["adventure", "nature"]),
            ("Beatles Ashram", "ATTRACTION", "Tranquil forested meditation domes covered in vibrant murals", 30.1145, 78.3130, 90, 150.0, 4.7, ["peaceful", "culture"]),
            ("Little Buddha Café", "RESTAURANT", "River-view café serving wholesome bowls, pizzas, and herbal teas", 30.1292, 78.3228, 60, 350.0, 4.6, ["food", "cafe"])
        ]
    },
    {
        "name": "Shimla",
        "country": "India",
        "state": "Himachal Pradesh",
        "description": "Classic Himalayan hill station featuring colonial Mall Road, cedar forests, and Kalka–Shimla rail views.",
        "latitude": 31.1048, "longitude": 77.1734,
        "destination_type": "DOMESTIC", "average_cost": 7200.0,
        "tags": ["hill_station", "nature", "heritage", "peaceful", "cool", "mid_range"],
        "places": [
            ("The Ridge & Mall Road", "ATTRACTION", "Pedestrian promenade lined with colonial buildings and mountain vistas", 31.1048, 77.1734, 120, 0.0, 4.6, ["heritage", "shopping"]),
            ("Jakhoo Temple Hill", "ATTRACTION", "Short ropeway or trek to the highest viewpoint in Shimla", 31.1008, 77.1845, 90, 400.0, 4.6, ["view", "spirituality"]),
            ("Café Simla Times", "RESTAURANT", "Cozy café overlooking the valley serving wood-fired pizzas and coffee", 31.1042, 77.1710, 75, 550.0, 4.7, ["food", "cafe"])
        ]
    },
    {
        "name": "Manali",
        "country": "India",
        "state": "Himachal Pradesh",
        "description": "Alpine valley paradise in the Kullu Himalayas known for snow peaks, Solang adventure sports, and cafés.",
        "latitude": 32.2432, "longitude": 77.1892,
        "destination_type": "DOMESTIC", "average_cost": 9200.0,
        "tags": ["hill_station", "adventure", "nature", "cool", "fun", "mid_range"],
        "places": [
            ("Solang Valley", "ATTRACTION", "Snow sports valley offering paragliding, cable car, and mountain views", 32.3161, 77.1570, 180, 1200.0, 4.8, ["adventure", "nature"]),
            ("Hadimba Devi Temple", "ATTRACTION", "16th-century cedar pagoda temple inside serene Dhungiri forest", 32.2484, 77.1806, 60, 0.0, 4.7, ["heritage", "peaceful"]),
            ("Café 1947", "RESTAURANT", "Riverside café in Old Manali famous for live music and Italian fare", 32.2560, 77.1835, 75, 600.0, 4.7, ["food", "cafe"])
        ]
    },
    {
        "name": "Varanasi",
        "country": "India",
        "state": "Uttar Pradesh",
        "description": "One of the world's oldest living cities offering timeless sunrise boat rides and atmospheric Ganga ghats.",
        "latitude": 25.3176, "longitude": 82.9739,
        "destination_type": "DOMESTIC", "average_cost": 4600.0,
        "tags": ["spirituality", "heritage", "culture", "food", "budget", "mid_range"],
        "places": [
            ("Dashashwamedh Ghat Aarti", "ATTRACTION", "Grand evening fire ceremony along the sacred Ganges riverfront", 25.3068, 83.0104, 90, 0.0, 4.9, ["spirituality", "culture"]),
            ("Sunrise Boat Ride", "ATTRACTION", "Serene dawn row past historic ghats and temples", 25.3000, 83.0080, 90, 300.0, 4.9, ["peaceful", "scenic"]),
            ("Blue Lassi & Kashi Chaat Bhandar", "RESTAURANT", "Iconic street food classics: saffron lassi, tamatar chaat, and kachori", 25.3110, 83.0100, 60, 200.0, 4.7, ["food", "budget"])
        ]
    },

    # --- WEST & CENTRAL INDIA ---
    {
        "name": "Goa",
        "country": "India",
        "state": "Goa",
        "description": "Coastal tropical paradise with golden palm-lined beaches, Portuguese quarters, seafood shacks, and nightlife.",
        "latitude": 15.2993, "longitude": 74.1240,
        "destination_type": "DOMESTIC", "average_cost": 14000.0,
        "tags": ["beach", "party", "relaxation", "food", "fun", "mid_range", "luxury"],
        "places": [
            ("Palolem Beach", "ATTRACTION", "Crescent-shaped serene beach in South Goa for swimming and sunsets", 15.0100, 74.0200, 180, 0.0, 4.8, ["beach", "peaceful"]),
            ("Fontainhas Latin Quarter", "ATTRACTION", "Colorful Portuguese heritage neighborhood with art cafés", 15.4950, 73.8310, 90, 0.0, 4.7, ["heritage", "culture"]),
            ("Fort Aguada", "ATTRACTION", "17th-century sea-facing Portuguese fortress and lighthouse", 15.4926, 73.7736, 90, 50.0, 4.6, ["heritage", "scenic"]),
            ("Curlies / Martin's Corner", "RESTAURANT", "Goan seafood institution serving prawn balchão and vindaloo", 15.5736, 73.7396, 90, 850.0, 4.7, ["food", "fun"])
        ]
    },
    {
        "name": "Lonavala",
        "country": "India",
        "state": "Maharashtra",
        "description": "Picturesque Sahyadri hill station near Mumbai & Pune with misty cliffs, caves, and waterfalls.",
        "latitude": 18.7557, "longitude": 73.4091,
        "destination_type": "NEARBY", "average_cost": 2400.0,
        "tags": ["nearby", "hills", "nature", "peaceful", "budget", "adventure"],
        "places": [
            ("Tiger's Leap Viewpoint", "ATTRACTION", "Cliff edge overlooking lush valleys and seasonal waterfalls", 18.7300, 73.4200, 75, 0.0, 4.6, ["nature", "view"]),
            ("Karla & Bhaja Caves", "ATTRACTION", "Ancient rock-cut Buddhist prayer halls dating back 2,000 years", 18.7829, 73.4706, 120, 40.0, 4.7, ["heritage", "adventure"]),
            ("Kinara Village Dhaba", "RESTAURANT", "Vibrant rustic highway eatery serving hearty North Indian food", 18.7530, 73.4430, 75, 450.0, 4.5, ["food"])
        ]
    },
    {
        "name": "Alibaug",
        "country": "India",
        "state": "Maharashtra",
        "description": "Breezy coastal town reachable by ferry from Mumbai offering quiet beaches and sea-fort adventures.",
        "latitude": 18.6414, "longitude": 72.8722,
        "destination_type": "NEARBY", "average_cost": 2600.0,
        "tags": ["nearby", "beach", "peaceful", "relaxation", "budget", "mid_range"],
        "places": [
            ("Kolaba Sea Fort", "ATTRACTION", "Historic island fortress accessible on foot during low tide", 18.6345, 72.8634, 90, 50.0, 4.6, ["heritage", "beach"]),
            ("Varsoli & Kashid Beach", "ATTRACTION", "Clean sandy stretch perfect for quiet walks and water sports", 18.6512, 72.8618, 120, 0.0, 4.5, ["beach", "peaceful"]),
            ("Sanman Restaurant", "RESTAURANT", "Famous local spot for authentic Konkani seafood thali", 18.6470, 72.8780, 60, 400.0, 4.6, ["food"])
        ]
    },
    {
        "name": "Mahabaleshwar",
        "country": "India",
        "state": "Maharashtra",
        "description": "Strawberry capital of India set high in the Western Ghats with cliff vistas and Venna Lake.",
        "latitude": 17.9237, "longitude": 73.6586,
        "destination_type": "NEARBY", "average_cost": 4500.0,
        "tags": ["hills", "nature", "peaceful", "food", "nearby", "mid_range"],
        "places": [
            ("Arthur's Seat Point", "ATTRACTION", "Dramatic canyon ridge offering sweeping Konkan valley views", 17.9431, 73.6352, 75, 0.0, 4.8, ["scenic", "nature"]),
            ("Mapro Garden", "RESTAURANT", "Famous strawberry farm café known for shakes, jams, and sandwiches", 17.9277, 73.7393, 60, 350.0, 4.6, ["food", "fun"]),
            ("Venna Lake Boating", "ATTRACTION", "Calm hill lake ideal for evening boating and horseback walks", 17.9344, 73.6615, 75, 250.0, 4.5, ["nature", "relaxation"])
        ]
    },
    {
        "name": "Mumbai",
        "country": "India",
        "state": "Maharashtra",
        "description": "India's dynamic coastal metropolis blending Art Deco promenades, colonial landmarks, and legendary street food.",
        "latitude": 19.0760, "longitude": 72.8777,
        "destination_type": "DOMESTIC", "average_cost": 12000.0,
        "tags": ["culture", "food", "heritage", "fun", "nightlife", "mid_range", "luxury"],
        "places": [
            ("Gateway of India & Marine Drive", "ATTRACTION", "Iconic waterfront arch and Queen's Necklace sea promenade", 18.9220, 72.8347, 120, 0.0, 4.8, ["heritage", "scenic"]),
            ("Kala Ghoda Art Precinct", "ATTRACTION", "Leafy heritage district packed with galleries, cafés, and boutiques", 18.9281, 72.8321, 90, 0.0, 4.7, ["culture", "cafe"]),
            ("Leopold Café / Britannia & Co.", "RESTAURANT", "Historic Irani café renowned for berry pulao and classic vibe", 18.9351, 72.8394, 75, 750.0, 4.6, ["food"])
        ]
    },

    # --- EAST & NORTH-EAST INDIA ---
    {
        "name": "Digha",
        "country": "India",
        "state": "West Bengal",
        "description": "Accessible coastal getaway from Kolkata known for wide sunrise beaches and breezy seaside walks.",
        "latitude": 21.6266, "longitude": 87.5074,
        "destination_type": "NEARBY", "average_cost": 2200.0,
        "tags": ["nearby", "beach", "budget", "peaceful", "fun"],
        "places": [
            ("New Digha Sea Beach", "ATTRACTION", "Wide flat shoreline ideal for morning strolls and ocean dips", 21.6260, 87.4990, 120, 0.0, 4.4, ["beach"]),
            ("Marine Aquarium & Research Centre", "ATTRACTION", "Coastal biodiversity exhibit showcasing Bay of Bengal marine life", 21.6290, 87.5040, 60, 30.0, 4.3, ["nature"]),
            ("Local Sea-Fish Fry Shacks", "RESTAURANT", "Fresh Bengali fish thalis and crispy beachside pomfret fry", 21.6245, 87.5085, 60, 260.0, 4.4, ["food", "budget"])
        ]
    },
    {
        "name": "Darjeeling",
        "country": "India",
        "state": "West Bengal",
        "description": "Queen of the Hills famous for Kanchenjunga sunrises, heritage toy trains, and aromatic tea estates.",
        "latitude": 27.0410, "longitude": 88.2663,
        "destination_type": "DOMESTIC", "average_cost": 7800.0,
        "tags": ["hill_station", "nature", "peaceful", "tea_gardens", "cool", "mid_range"],
        "places": [
            ("Tiger Hill Sunrise Point", "ATTRACTION", "Iconic golden sunrise lighting up Mt. Kanchenjunga and Everest", 26.9935, 88.2845, 90, 40.0, 4.9, ["scenic", "nature"]),
            ("Batasia Loop & Toy Train", "ATTRACTION", "Scenic spiral railway garden with Himalayan mountain backdrop", 27.0183, 88.2478, 90, 350.0, 4.8, ["heritage", "scenic"]),
            ("Glenary's Bakery & Café", "RESTAURANT", "Historic colonial tea room famed for Darjeeling tea and pastries", 27.0422, 88.2654, 60, 400.0, 4.7, ["food", "cafe"])
        ]
    },

    # --- INTERNATIONAL (MID-RANGE TO LUXURY) ---
    {
        "name": "Colombo",
        "country": "Sri Lanka",
        "state": "Western Province",
        "description": "Short-hop island getaway combining oceanfront promenades, colonial heritage, markets, and coastal cuisine.",
        "latitude": 6.9271, "longitude": 79.8612,
        "destination_type": "INTERNATIONAL", "average_cost": 26000.0,
        "tags": ["international", "beach", "culture", "food", "mid_range", "peaceful"],
        "places": [
            ("Galle Face Green Promenade", "ATTRACTION", "Breezy sunset ocean park filled with street kites and food carts", 6.9234, 79.8449, 90, 0.0, 4.7, ["beach", "scenic"]),
            ("Gangaramaya Temple", "ATTRACTION", "Ornate lakeside Buddhist temple and cultural museum", 6.9167, 79.8566, 75, 250.0, 4.7, ["heritage", "peaceful"]),
            ("Ministry of Crab / Dutch Hospital", "RESTAURANT", "Iconic heritage courtyard dining famed for Sri Lankan lagoon crab", 6.9333, 79.8434, 90, 1800.0, 4.8, ["food", "luxury"])
        ]
    },
    {
        "name": "Bangkok",
        "country": "Thailand",
        "state": "Bangkok Province",
        "description": "Vibrant South-East Asian hub famous for ornate shrines, river cruises, floating markets, and street food.",
        "latitude": 13.7563, "longitude": 100.5018,
        "destination_type": "INTERNATIONAL", "average_cost": 38000.0,
        "tags": ["international", "street_food", "food", "shopping", "culture", "fun", "mid_range", "luxury"],
        "places": [
            ("Grand Palace & Wat Phra Kaew", "ATTRACTION", "Dazzling royal palace complex housing the Emerald Buddha", 13.7500, 100.4913, 150, 1200.0, 4.8, ["heritage", "culture"]),
            ("Wat Arun Sunset Ferry", "ATTRACTION", "Riverside Temple of Dawn sparkling across the Chao Phraya", 13.7437, 100.4889, 90, 300.0, 4.8, ["scenic", "peaceful"]),
            ("Chinatown (Yaowarat) Street Food", "RESTAURANT", "World-famous neon night market for noodles, mango sticky rice & satay", 13.7412, 100.5082, 90, 700.0, 4.9, ["food", "fun"])
        ]
    },
    {
        "name": "Singapore",
        "country": "Singapore",
        "state": "Central Region",
        "description": "Futuristic garden city featuring iconic Supertrees, world-class hawker food, Sentosa beaches, and spotless transit.",
        "latitude": 1.3521, "longitude": 103.8198,
        "destination_type": "INTERNATIONAL", "average_cost": 55000.0,
        "tags": ["international", "modern", "food", "luxury", "shopping", "fun"],
        "places": [
            ("Gardens by the Bay & Supertree Grove", "ATTRACTION", "Soaring bio-domes and evening light-and-sound spectacle", 1.2816, 103.8636, 150, 1800.0, 4.9, ["modern", "nature"]),
            ("Sentosa Island & Siloso Beach", "ATTRACTION", "Tropical island playground with coastal cable cars and beaches", 1.2540, 103.8126, 180, 1500.0, 4.7, ["beach", "fun"]),
            ("Maxwell Food Centre", "RESTAURANT", "Legendary hawker centre serving Michelin-loved chicken rice", 1.2803, 103.8448, 60, 500.0, 4.8, ["food"])
        ]
    },
    {
        "name": "Bali",
        "country": "Indonesia",
        "state": "Bali",
        "description": "Island of the Gods combining lush Ubud rice terraces, cliffside sea temples, wellness retreats, and beaches.",
        "latitude": -8.4095, "longitude": 115.1889,
        "destination_type": "INTERNATIONAL", "average_cost": 52000.0,
        "tags": ["international", "beach", "peaceful", "nature", "luxury", "relaxation"],
        "places": [
            ("Tegallalang Rice Terraces", "ATTRACTION", "Iconic stepped emerald rice paddies near Ubud", -8.4312, 115.2793, 120, 300.0, 4.8, ["nature", "scenic"]),
            ("Uluwatu Cliff Temple", "ATTRACTION", "Dramatic oceanfront temple famous for sunset Kecak fire dance", -8.8291, 115.0849, 120, 600.0, 4.9, ["heritage", "scenic"]),
            ("Seminyak Beach Clubs & Café", "RESTAURANT", "Vibrant beachfront dining and tropical sunset lounges", -8.6913, 115.1682, 120, 1500.0, 4.7, ["food", "beach"])
        ]
    },
    {
        "name": "Dubai",
        "country": "United Arab Emirates",
        "state": "Dubai",
        "description": "Global luxury destination featuring futuristic skyscrapers, desert safaris, and ultra-modern shopping.",
        "latitude": 25.2048, "longitude": 55.2708,
        "destination_type": "INTERNATIONAL", "average_cost": 80000.0,
        "tags": ["international", "luxury", "shopping", "modern", "desert", "fun"],
        "places": [
            ("Burj Khalifa Observatory", "ATTRACTION", "Observation deck atop the world's tallest tower", 25.1972, 55.2744, 120, 3800.0, 4.9, ["modern", "view"]),
            ("Red Dunes Desert Safari", "ATTRACTION", "Dune bashing, camel ride, sunset photos, and BBQ camp dinner", 24.9500, 55.5500, 240, 4200.0, 4.8, ["adventure", "desert"]),
            ("Old Dubai Creek & Souks", "ATTRACTION", "Traditional abra boat ride past spice and gold souks", 25.2697, 55.2981, 90, 200.0, 4.7, ["heritage", "shopping"])
        ]
    }
]


def _create_sample_trip(db, user, title, origin, destination, start_date, end_date, traveler_count, budget, trip_type, primary_goal, items_spec, deps_idx):
    existing = db.query(Trip).filter(Trip.title == title).first()
    if existing:
        return existing

    trip = Trip(
        user_id=user.id,
        title=title,
        origin=origin,
        destination=destination,
        start_date=start_date,
        end_date=end_date,
        traveler_count=traveler_count,
        budget=budget,
        currency="INR",
        trip_type=trip_type,
        status="PLANNED",
        primary_goal=primary_goal
    )
    db.add(trip)
    db.commit()
    db.refresh(trip)

    db.add(TripPreference(trip_id=trip.id, budget_weight=0.35, comfort_weight=0.25, time_weight=0.20, experience_weight=0.20))

    total_cost = sum(x["estimated_cost"] for x in items_spec)
    itin = Itinerary(
        trip_id=trip.id,
        version=1,
        status="ACTIVE",
        total_estimated_cost=total_cost,
        generated_by="Autonomous Planner Agent"
    )
    db.add(itin)
    db.commit()
    db.refresh(itin)

    created_items = []
    for order, spec in enumerate(items_spec, start=1):
        it = ItineraryItem(
            itinerary_id=itin.id,
            sequence_order=order,
            status="SCHEDULED",
            **spec
        )
        db.add(it)
        created_items.append(it)
    db.commit()
    for it in created_items:
        db.refresh(it)

    for src_i, dst_i, dep_type, sev in deps_idx:
        db.add(Dependency(
            trip_id=trip.id,
            source_item_id=created_items[src_i].id,
            dependent_item_id=created_items[dst_i].id,
            dependency_type=dep_type,
            severity_if_broken=sev
        ))
    db.commit()
    return trip


def seed_database():
    print("[SEED] Seeding database with expanded multi-region, multi-budget catalog...")
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()

    try:
        # 1. Create Demo User
        demo_user = db.query(User).filter(User.email == "demo@travelintel.ai").first()
        if not demo_user:
            demo_user = User(
                email="demo@travelintel.ai",
                password_hash=hash_password("password123"),
                full_name="Alex Mercer",
                role="USER"
            )
            db.add(demo_user)
            db.commit()
            db.refresh(demo_user)

            db.add(UserPreference(
                user_id=demo_user.id,
                budget_preference="BALANCED",
                travel_style="PEACEFUL",
                food_preferences=["VEGETARIAN", "LOCAL_STREET_FOOD"],
                activity_preferences=["HERITAGE", "BEACH", "NATURE"]
            ))
            db.commit()

        # 2. Seed Destinations & Curated Places (idempotent)
        added_count = 0
        for d_data in DESTINATIONS_DATA:
            existing = db.query(Destination).filter(Destination.name == d_data["name"]).first()
            if not existing:
                dest = Destination(
                    name=d_data["name"],
                    country=d_data["country"],
                    state=d_data["state"],
                    description=d_data["description"],
                    latitude=d_data["latitude"],
                    longitude=d_data["longitude"],
                    destination_type=d_data["destination_type"],
                    average_cost=d_data["average_cost"],
                    tags=d_data["tags"]
                )
                db.add(dest)
                db.commit()
                db.refresh(dest)
                added_count += 1

                for p_tuple in list(d_data.get("places", [])) + list(EXTRA_PLACES.get(d_data["name"], [])):
                    db.add(Place(
                        destination_id=dest.id,
                        name=p_tuple[0],
                        category=p_tuple[1],
                        description=p_tuple[2],
                        latitude=p_tuple[3],
                        longitude=p_tuple[4],
                        average_duration=p_tuple[5],
                        estimated_cost=p_tuple[6],
                        rating=p_tuple[7],
                        tags=p_tuple[8]
                    ))
                db.commit()
            else:
                # Backfill any missing places for existing destinations
                existing_names = {p.name for p in existing.places}
                for p_tuple in list(d_data.get("places", [])) + list(EXTRA_PLACES.get(d_data["name"], [])):
                    if p_tuple[0] not in existing_names:
                        db.add(Place(
                            destination_id=existing.id,
                            name=p_tuple[0],
                            category=p_tuple[1],
                            description=p_tuple[2],
                            latitude=p_tuple[3],
                            longitude=p_tuple[4],
                            average_duration=p_tuple[5],
                            estimated_cost=p_tuple[6],
                            rating=p_tuple[7],
                            tags=p_tuple[8]
                        ))
                db.commit()

        # 3. Seed Sample Trips across Budget Tiers
        _create_sample_trip(
            db, demo_user,
            title="Delhi Heritage & Culinary Tour",
            origin="Chennai", destination="Delhi",
            start_date="2026-09-15", end_date="2026-09-18",
            traveler_count=1, budget=25000.0, trip_type="DOMESTIC",
            primary_goal="Explore historic monuments and experience authentic Mughlai cuisine.",
            items_spec=[
                {"item_type": "FLIGHT", "title": "Flight AI-502 from Chennai to Delhi", "description": "Non-stop morning flight on Air India.", "start_time": "2026-09-15T08:00:00", "end_time": "2026-09-15T10:45:00", "location": "Chennai Airport (MAA)", "latitude": 12.9941, "longitude": 80.1709, "estimated_cost": 4500.0, "provider": "Air India", "external_reference": "AI-502"},
                {"item_type": "TAXI", "title": "Airport Transfer Cab to Connaught Place", "description": "Pre-booked sedan cab waiting at Terminal 3.", "start_time": "2026-09-15T11:15:00", "end_time": "2026-09-15T12:15:00", "location": "Indira Gandhi International Airport (DEL)", "latitude": 28.5562, "longitude": 77.1000, "estimated_cost": 800.0, "provider": "Uber Airport Fleet", "external_reference": "TAX-UBER-1115"},
                {"item_type": "HOTEL", "title": "Check-in at The Grand Heritage Hotel", "description": "Executive Room with breakfast included.", "start_time": "2026-09-15T12:30:00", "end_time": "2026-09-18T11:00:00", "location": "Connaught Place, New Delhi", "latitude": 28.6315, "longitude": 77.2167, "estimated_cost": 4000.0, "provider": "The Grand Heritage Hotel", "external_reference": "HTL-CP-2026"},
                {"item_type": "ACTIVITY", "title": "Guided Heritage Tour of Qutub Minar", "description": "Private guided tour of UNESCO victory tower complex.", "start_time": "2026-09-15T15:30:00", "end_time": "2026-09-15T18:00:00", "location": "Mehrauli, New Delhi", "latitude": 28.5245, "longitude": 77.1855, "estimated_cost": 300.0, "provider": "Delhi Heritage Walk", "external_reference": "ACT-QUTUB-1530"},
                {"item_type": "RESTAURANT", "title": "Mughlai Dinner at Bukhara", "description": "Famous North Indian tandoori dining experience.", "start_time": "2026-09-15T19:30:00", "end_time": "2026-09-15T21:30:00", "location": "ITC Maurya, Chanakyapuri", "latitude": 28.5975, "longitude": 77.1735, "estimated_cost": 1500.0, "provider": "Bukhara Restaurant", "external_reference": "RES-BUK-1930"}
            ],
            deps_idx=[
                (0, 1, "SCHEDULE_AFTER", "CRITICAL"),
                (1, 2, "CHECKIN_CHECKOUT", "CRITICAL"),
                (2, 3, "LOCATION_TRANSFER", "MEDIUM"),
                (3, 4, "SCHEDULE_AFTER", "LOW")
            ]
        )

        _create_sample_trip(
            db, demo_user,
            title="Pondicherry Peaceful Day Escape",
            origin="Chennai", destination="Pondicherry",
            start_date="2026-09-12", end_date="2026-09-12",
            traveler_count=3, budget=3000.0, trip_type="DAY_TRIP",
            primary_goal="Peaceful Saturday day trip with two friends on a tight budget.",
            items_spec=[
                {"item_type": "BUS", "title": "ECR Express Bus from Chennai to Pondicherry", "description": "Morning coastal bus ride along East Coast Road.", "start_time": "2026-09-12T06:30:00", "end_time": "2026-09-12T09:30:00", "location": "Chennai ECR Toll Gate", "latitude": 12.9010, "longitude": 80.2279, "estimated_cost": 600.0, "provider": "TNSTC / PRTC Express", "external_reference": "BUS-ECR-0630"},
                {"item_type": "RESTAURANT", "title": "French Bakery Breakfast at Baker Street", "description": "Fresh croissants, quiche, and coffee in White Town.", "start_time": "2026-09-12T09:45:00", "end_time": "2026-09-12T10:45:00", "location": "Bussy Street, White Town, Pondicherry", "latitude": 11.9338, "longitude": 79.8335, "estimated_cost": 600.0, "provider": "Baker Street Café", "external_reference": "RES-BK-0945"},
                {"item_type": "ACTIVITY", "title": "Promenade Beach & French Quarter Walk", "description": "Stroll past mustard-yellow villas and Rock Beach.", "start_time": "2026-09-12T11:00:00", "end_time": "2026-09-12T13:30:00", "location": "Rock Beach Promenade, Pondicherry", "latitude": 11.9340, "longitude": 79.8350, "estimated_cost": 150.0, "provider": "Self-Guided Walk", "external_reference": "ACT-WALK-1100"},
                {"item_type": "ACTIVITY", "title": "Auroville Matrimandir Visit", "description": "Peaceful viewing point and shaded botanical walkways.", "start_time": "2026-09-12T15:00:00", "end_time": "2026-09-12T17:30:00", "location": "Auroville Visitor Centre", "latitude": 11.9900, "longitude": 79.8100, "estimated_cost": 300.0, "provider": "Auroville Visitor Services", "external_reference": "ACT-AUR-1500"},
                {"item_type": "BUS", "title": "Evening Return Bus to Chennai", "description": "Comfortable return coastal drive back home.", "start_time": "2026-09-12T18:30:00", "end_time": "2026-09-12T21:30:00", "location": "Pondicherry Bus Stand", "latitude": 11.9300, "longitude": 79.8200, "estimated_cost": 600.0, "provider": "PRTC Express", "external_reference": "BUS-RET-1830"}
            ],
            deps_idx=[
                (0, 1, "SCHEDULE_AFTER", "CRITICAL"),
                (1, 2, "SCHEDULE_AFTER", "MEDIUM"),
                (2, 3, "LOCATION_TRANSFER", "MEDIUM"),
                (3, 4, "SCHEDULE_AFTER", "CRITICAL")
            ]
        )

        _create_sample_trip(
            db, demo_user,
            title="Jaipur Royal Weekend",
            origin="Mumbai", destination="Jaipur",
            start_date="2026-10-10", end_date="2026-10-12",
            traveler_count=2, budget=18000.0, trip_type="DOMESTIC",
            primary_goal="Mid-range cultural getaway exploring Pink City forts and Rajasthani food.",
            items_spec=[
                {"item_type": "FLIGHT", "title": "IndiGo Flight 6E-214 from Mumbai to Jaipur", "description": "Direct morning flight to Jaipur International Airport.", "start_time": "2026-10-10T07:30:00", "end_time": "2026-10-10T09:20:00", "location": "Mumbai Airport (BOM)", "latitude": 19.0896, "longitude": 72.8656, "estimated_cost": 7200.0, "provider": "IndiGo", "external_reference": "6E-214"},
                {"item_type": "TAXI", "title": "Airport Transfer to Boutique Haveli", "description": "Private AC sedan from JAI to Bani Park.", "start_time": "2026-10-10T09:50:00", "end_time": "2026-10-10T10:30:00", "location": "Jaipur Airport (JAI)", "latitude": 26.8242, "longitude": 75.8122, "estimated_cost": 650.0, "provider": "Local Airport Fleet", "external_reference": "TAX-JAI-0950"},
                {"item_type": "HOTEL", "title": "Check-in at Pearl Palace Heritage Haveli", "description": "2 nights boutique stay with courtyard rooftop.", "start_time": "2026-10-10T11:00:00", "end_time": "2026-10-12T10:00:00", "location": "Bani Park, Jaipur", "latitude": 26.9220, "longitude": 75.7920, "estimated_cost": 5400.0, "provider": "Pearl Palace Haveli", "external_reference": "HTL-JAI-2026"},
                {"item_type": "ACTIVITY", "title": "Amber Palace & Sheesh Mahal Guided Tour", "description": "Explore the hilltop Rajput fortress overlooking Maota Lake.", "start_time": "2026-10-10T14:30:00", "end_time": "2026-10-10T17:30:00", "location": "Amer, Jaipur", "latitude": 26.9855, "longitude": 75.8513, "estimated_cost": 900.0, "provider": "Rajasthan Heritage Guides", "external_reference": "ACT-AMR-1430"},
                {"item_type": "RESTAURANT", "title": "Traditional Thali at Laxmi Misthan Bhandar", "description": "Classic Dal Baati Churma, ghevar, and lassi.", "start_time": "2026-10-10T19:00:00", "end_time": "2026-10-10T21:00:00", "location": "Johari Bazaar, Jaipur", "latitude": 26.9212, "longitude": 75.8264, "estimated_cost": 1100.0, "provider": "LMB Jaipur", "external_reference": "RES-LMB-1900"}
            ],
            deps_idx=[
                (0, 1, "SCHEDULE_AFTER", "CRITICAL"),
                (1, 2, "CHECKIN_CHECKOUT", "CRITICAL"),
                (2, 3, "LOCATION_TRANSFER", "MEDIUM"),
                (3, 4, "SCHEDULE_AFTER", "LOW")
            ]
        )

        print(f"[SEED] Complete! Added {added_count} new destinations ({len(DESTINATIONS_DATA)} total in catalog). Demo: demo@travelintel.ai / password123")
    finally:
        db.close()

if __name__ == "__main__":
    seed_database()
