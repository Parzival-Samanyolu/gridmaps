"""Arizona taxonomy: city lists and category -> subcategory search terms.

Copied verbatim (translated to English docstrings) from the original
Arizona-specific scraper's data files. Bare city names here; the registry maps
each to "City, AZ" for the location presets.
"""
from __future__ import annotations

# Phoenix metro + large cities (by population) -- a fast, focused sweep.
TIER1 = [
    "Phoenix", "Tucson", "Mesa", "Chandler", "Gilbert", "Glendale", "Scottsdale",
    "Peoria", "Tempe", "Surprise", "Goodyear", "Buckeye", "Yuma", "Avondale",
    "Flagstaff", "Maricopa", "Casa Grande", "Lake Havasu City", "Marana", "Prescott",
]

# Mid/small cities and towns.
TIER2 = [
    "Apache Junction", "Bullhead City", "Prescott Valley", "Oro Valley", "San Luis",
    "Sierra Vista", "Queen Creek", "Kingman", "El Mirage", "Sahuarita", "Florence",
    "Fountain Hills", "Nogales", "Douglas", "Eloy", "Payson", "Somerton",
    "Paradise Valley", "Coolidge", "Cottonwood", "Camp Verde", "Chino Valley",
    "Show Low", "Sedona", "Safford", "Globe", "Tolleson", "Wickenburg", "Page",
    "Bisbee", "Litchfield Park", "Guadalupe", "Star Valley", "Snowflake",
    "Winslow", "Holbrook", "Benson", "Willcox", "Thatcher", "Pinetop-Lakeside",
    "Clarkdale", "Dewey-Humboldt", "Kearny", "Mammoth", "Superior", "Miami",
    "Clifton", "Springerville", "Eagar", "St. Johns", "Taylor", "Parker",
    "Quartzsite", "Wellton", "Colorado City", "Fredonia", "Jerome", "Patagonia",
    "Tombstone", "Huachuca City", "Hayden", "Duncan", "Pima", "Gila Bend",
    "Carefree", "Cave Creek", "Youngtown",
]

ALL_CITIES = TIER1 + TIER2

# category -> list of (human label, Google Maps search term)
SUBCATEGORIES: dict[str, list[tuple[str, str]]] = {
    'Shopping & Retail': [
        ('Clothing Store', 'clothing store'), ('Grocery Store', 'grocery store'),
        ('Electronics Store', 'electronics store'), ('Pharmacy', 'pharmacy'),
        ('Shoe Store', 'shoe store'),
    ],
    'Hotels & Lodging': [
        ('Hotel', 'hotel'), ('Motel', 'motel'), ('Resort Hotel', 'resort hotel'),
        ('Bed And Breakfast', 'bed and breakfast'), ('Rv Park', 'rv park'),
    ],
    'Fitness & Recreation': [
        ('Gym', 'gym'), ('Yoga Studio', 'yoga studio'), ('Golf Course', 'golf course'),
        ('Swimming Pool', 'swimming pool'), ('Tennis Court', 'tennis court'),
    ],
    'Entertainment': [
        ('Movie Theater', 'movie theater'), ('Bowling Alley', 'bowling alley'),
        ('Casino', 'casino'), ('Night Club', 'night club'),
        ('Amusement Park', 'amusement park'),
    ],
    'Transportation & Moving': [
        ('Moving Company', 'moving company'), ('Taxi Service', 'taxi service'),
        ('Limousine Service', 'limousine service'), ('Freight Company', 'freight company'),
    ],
    'Events & Weddings': [
        ('Event Venue', 'event venue'), ('Wedding Venue', 'wedding venue'),
        ('Caterer', 'caterer'), ('Photographer', 'photographer'),
    ],
    'Tourism & Attractions': [
        ('Tourist Attraction', 'tourist attraction'), ('Museum', 'museum'),
        ('National Park', 'national park'), ('Tour Operator', 'tour operator'),
    ],
    'Childcare & Preschool': [
        ('Child Care Agency', 'child care agency'), ('Preschool', 'preschool'),
        ('Daycare Center', 'daycare center'),
    ],
    'Solar & Energy': [
        ('Solar Panel Installation', 'solar energy company'),
        ('Battery Storage Systems', 'battery store'), ('Energy Audits', 'energy auditor'),
        ('Electric Contractors', 'electrician'), ('Generator Installation', 'generator shop'),
        ('EV Charger Installation', 'electric vehicle charging station'),
    ],
    'Religious Organizations': [
        ('Church', 'church'), ('Mosque', 'mosque'), ('Synagogue', 'synagogue'),
        ('Hindu Temple', 'hindu temple'),
    ],
    'Government & Community': [
        ('City Hall', 'city hall'), ('Post Office', 'post office'), ('Library', 'library'),
        ('Fire Station', 'fire station'), ('Police', 'police'),
    ],
    'Agriculture & Nurseries': [
        ('Plant Nursery', 'plant nursery'), ('Farm', 'farm'),
        ('Garden Center', 'garden center'),
    ],
    'Funeral Services': [
        ('Funeral Home', 'funeral home'), ('Cemetery', 'cemetery'),
        ('Cremation Service', 'cremation service'),
    ],
    'Home Services': [
        ('Landscaping', 'landscaper'), ('Window & Door', 'window supplier'),
        ('Appliance Repair', 'appliance repair service'),
        ('Carpet Cleaning', 'carpet cleaning service'), ('Tree Service', 'tree service'),
        ('Irrigation Systems', 'irrigation system store'),
        ('Security Systems', 'security system supplier'),
        ('Septic Services', 'septic system service'),
        ('Foundation Repair', 'foundation repair service'),
        ('Insulation', 'insulation contractor'), ('Drywall', 'drywall contractor'),
        ('Tile & Grout', 'tiling contractor'),
    ],
    'Health & Medical': [
        ('Doctors & Physicians', 'doctor'), ('Physical Therapy', 'physiotherapist'),
        ('Eye Care & Optometrists', 'optician'), ('Veterinarians', 'veterinary care'),
        ('Dermatologists', 'dermatologist'), ('Orthopedic Surgeons', 'orthopedic surgeon'),
        ('Pediatricians', 'pediatrician'), ('Cardiologists', 'cardiologist'),
        ('Medical Labs', 'medical lab'), ('Imaging & Radiology', 'medical imaging center'),
        ('Acupuncture', 'acupuncturist'), ('Hearing Aids', 'audiologist'),
        ('Weight Loss Centers', 'weight loss service'),
        ('Home Health Care', 'home health care service'),
    ],
    'Restaurants & Food': [
        ('Restaurants', 'restaurant'), ('Cafes & Coffee Shops', 'cafe'),
        ('Chinese Restaurant', 'chinese restaurant'),
        ('Japanese & Sushi', 'japanese restaurant'),
        ('American Restaurant', 'american restaurant'),
        ('Indian Restaurant', 'indian restaurant'), ('Thai Restaurant', 'thai restaurant'),
        ('Mediterranean', 'mediterranean restaurant'), ('Steakhouse', 'steak house'),
        ('Seafood Restaurant', 'seafood restaurant'),
        ('Breakfast & Brunch', 'breakfast restaurant'),
        ('Ice Cream & Desserts', 'ice cream shop'), ('Food Trucks', 'meal takeaway'),
        ('Sandwich Shops', 'sandwich shop'), ('Buffet', 'buffet restaurant'),
        ('Vegetarian & Vegan', 'vegan restaurant'), ('Night Clubs', 'night club'),
        ('Wineries & Breweries', 'winery'), ('Grocery & Markets', 'grocery store'),
    ],
    'Automotive': [
        ('Gas Stations', 'gas station'), ('Motorcycle Dealers', 'motorcycle dealer'),
        ('RV Dealers', 'rv dealer'), ('Car Rental', 'car rental'),
        ('Transmission Repair', 'transmission shop'), ('Brake Services', 'brake shop'),
        ('Smog & Emissions', 'vehicle inspection station'),
        ('EV Charging Stations', 'electric vehicle charging station'),
    ],
    'Beauty & Personal Care': [
        ('Massage Therapy', 'massage therapist'), ('Tanning Salons', 'tanning studio'),
        ('Eyebrow & Lash', 'eyebrow bar'), ('Makeup Artists', 'makeup artist'),
        ('Cosmetic Surgery', 'plastic surgeon'), ('Dry Cleaning', 'laundry'),
    ],
    'Construction & Contractors': [
        ('Home Builders', 'home builder'), ('Decks & Patios', 'deck builder'),
        ('Kitchen Remodeling', 'kitchen remodeler'),
        ('Bathroom Remodeling', 'bathroom remodeler'),
        ('Commercial Construction', 'commercial builder'),
    ],
    'IT & Technology': [
        ('Computer Repair', 'computer repair'), ('Phone Repair', 'mobile phone repair shop'),
        ('IT Support & Services', 'computer support and services'),
        ('Digital Marketing', 'internet marketing service'),
        ('Cybersecurity', 'security service'), ('Printing Services', 'print shop'),
    ],
}

CATEGORIES = list(SUBCATEGORIES.keys())
