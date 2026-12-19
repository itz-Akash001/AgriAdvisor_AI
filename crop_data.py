# crop_data.py
# General educational crop information for Indian agriculture.
# Confirm variety, sowing dates, fertilizer and plant-protection advice locally.

crop_data = {
    "Rice": {
        "emoji": "🌾", "category": "Cereal",
        "season": "Kharif (Aman); also Aus and irrigated Boro in suitable areas",
        "soil": "Clayey and loamy soils that retain moisture can be suitable. Good drainage is important where flooding occurs.",
        "climate": "Warm and humid conditions are generally suitable. Excessive flooding or prolonged submergence can damage many varieties.",
        "water": "Water needs depend on season, variety and establishment method. Manage field water and provide drainage during excessive rainfall.",
        "sowing": "Sowing and transplanting dates vary by rice season, district and variety. Follow the current local agricultural calendar.",
        "steps": [
            "Choose a variety suited to the field's water and soil conditions.",
            "Use healthy, quality seed from a reliable source.",
            "Prepare a nursery or use a suitable direct-seeding method.",
            "Transplant or sow at locally recommended spacing.",
            "Manage weeds and nutrients using local recommendations.",
            "Monitor regularly for pests, diseases and water stress.",
            "Harvest when the crop reaches the recommended maturity stage."
        ],
        "problems": ["Stem borer", "Leaf folder", "Rice blast", "Bacterial leaf blight", "Flooding and poor drainage"],
        "tips": ["Choose varieties according to upland, medium-land or lowland conditions.", "Consider locally recommended submergence-tolerant varieties in flood-prone fields.", "Use soil-test-based nutrient management."],
        "varieties": "Variety choice must match the district, season, land type and water conditions. Ask the local KVK or agriculture office for current recommendations."
    },
    "Wheat": {
        "emoji": "🌿", "category": "Cereal",
        "season": "Rabi / winter",
        "soil": "Well-drained loam to clay-loam soils are generally suitable.",
        "climate": "Cool conditions during early growth and relatively dry weather near grain maturity are generally favourable.",
        "water": "Irrigation needs depend on rainfall, soil and crop stage. Avoid waterlogging.",
        "sowing": "The suitable sowing window varies by district and the timing of the preceding crop.",
        "steps": ["Prepare a level, well-drained seedbed.", "Use certified seed of a locally recommended variety.", "Sow at the recommended seed rate and row spacing.", "Apply nutrients according to soil-test recommendations.", "Monitor weeds, rust symptoms and insect activity.", "Harvest when grains are mature and sufficiently dry."],
        "problems": ["Yellow, brown or black rust", "Aphids", "Termites", "Weed competition", "Heat stress during grain filling"],
        "tips": ["Avoid unnecessarily delayed sowing.", "Use clean seed and monitor the crop regularly.", "Plan irrigation according to soil moisture and crop stage."],
        "varieties": "Choose a variety recommended by the local agricultural university or district agriculture office."
    },
    "Potato": {
        "emoji": "🥔", "category": "Vegetable",
        "season": "Mainly Rabi / winter in West Bengal",
        "soil": "Loose, fertile, well-drained sandy-loam to loam soil is generally suitable.",
        "climate": "A cool growing period is favourable. High temperatures can affect tuber development.",
        "water": "Maintain adequate soil moisture, especially during tuber formation. Avoid waterlogging.",
        "sowing": "Planting time depends on local temperature, variety and district recommendations.",
        "steps": ["Select healthy, disease-free seed tubers from a reliable source.", "Prepare loose soil with good drainage.", "Plant at locally recommended spacing and depth.", "Earth up the plants when required.", "Monitor foliage for disease symptoms, especially during humid weather.", "Harvest at maturity and cure tubers appropriately."],
        "problems": ["Late blight", "Early blight", "Aphids", "Tuber rot", "Waterlogging"],
        "tips": ["Use healthy seed tubers.", "Ensure good drainage.", "Inspect leaves regularly for unusual spots or rapid drying."],
        "varieties": "Use varieties recommended for your district and intended market or storage purpose."
    },
    "Jute": {
        "emoji": "🌱", "category": "Fibre",
        "season": "Summer / pre-monsoon crop",
        "soil": "Fertile, well-drained alluvial soils are commonly suitable.",
        "climate": "Warm, humid conditions with adequate rainfall support growth.",
        "water": "Adequate moisture is important. Water availability for retting after harvest also affects fibre quality.",
        "sowing": "Sowing time depends on rainfall, soil moisture and local recommendations.",
        "steps": ["Prepare a fine and level seedbed.", "Use quality seed of a locally recommended variety.", "Maintain suitable plant spacing and thin excess plants when needed.", "Control weeds during early growth.", "Monitor plants for stem and leaf damage.", "Harvest at the recommended stage and use suitable retting practices."],
        "problems": ["Jute semilooper", "Stem weevil", "Yellow mite", "Root-knot nematode", "Stem rot and wilt"],
        "tips": ["Plan retting water availability before harvest.", "Remove severely affected plant material where appropriate.", "Use recommended retting practices to improve fibre quality."],
        "varieties": "Select varieties recommended by ICAR-CRIJAF or the local agricultural extension service for your area."
    },
    "Maize": {
        "emoji": "🌽", "category": "Cereal",
        "season": "Kharif and Rabi, depending on location and irrigation",
        "soil": "Well-drained fertile loam soils are generally suitable.",
        "climate": "Warm conditions support growth. Waterlogging and severe moisture stress can reduce performance.",
        "water": "Water is especially important around flowering and grain development. Avoid standing water.",
        "sowing": "The sowing window depends on season, rainfall, variety and irrigation availability.",
        "steps": ["Select a locally recommended hybrid or variety.", "Prepare a well-drained field.", "Sow in rows at locally recommended spacing.", "Manage weeds during early growth.", "Monitor the whorl and leaves for insect damage.", "Harvest when cobs and grains reach suitable maturity."],
        "problems": ["Fall armyworm", "Stem borer", "Leaf blight", "Turcicum leaf blight", "Waterlogging"],
        "tips": ["Inspect young plants for damage inside the leaf whorl.", "Use integrated pest management.", "Maintain field drainage."],
        "varieties": "Select a variety or hybrid suited to the season, purpose and district recommendation."
    },
    "Mustard": {
        "emoji": "🌼", "category": "Oilseed",
        "season": "Rabi / winter",
        "soil": "Well-drained loam to clay-loam soil.",
        "climate": "Cool and relatively dry weather is generally suitable.",
        "water": "Avoid waterlogging. Irrigation needs depend on rainfall and soil moisture.",
        "sowing": "Follow the locally recommended Rabi sowing window.",
        "steps": ["Prepare a fine, well-drained seedbed.", "Use quality seed of a locally recommended variety.", "Maintain recommended row spacing.", "Control weeds during early growth.", "Monitor plants for aphids and disease symptoms.", "Harvest when pods mature."],
        "problems": ["Mustard aphid", "Alternaria blight", "White rust", "Downy mildew"],
        "tips": ["Use locally recommended varieties.", "Monitor aphids regularly.", "Avoid excessive irrigation."],
        "varieties": "Choose varieties recommended for your district and sowing window."
    },
    "Lentil": {
        "emoji": "🫘", "category": "Pulse",
        "season": "Rabi / winter",
        "soil": "Well-drained loam to clay-loam soil.",
        "climate": "Cool conditions during growth and dry weather near maturity are generally favourable.",
        "water": "Usually requires less water than many other field crops. Avoid waterlogging.",
        "sowing": "Follow the local Rabi sowing calendar.",
        "steps": ["Prepare a well-drained field.", "Use healthy, certified seed.", "Sow at locally recommended spacing.", "Control weeds during early growth.", "Monitor for wilt and pod damage.", "Harvest when most pods are mature."],
        "problems": ["Wilt", "Rust", "Pod borer", "Aphids"],
        "tips": ["Avoid fields with prolonged standing water.", "Use suitable crop rotation.", "Select locally recommended varieties."],
        "varieties": "Choose lentil varieties recommended by the local agricultural university or KVK."
    },
    "Green Gram": {
        "emoji": "🫘", "category": "Pulse",
        "season": "Summer / pre-Kharif; other seasons where suitable",
        "soil": "Well-drained sandy-loam to loam soil.",
        "climate": "Warm conditions are generally suitable.",
        "water": "Avoid waterlogging and moisture stress during flowering and pod formation.",
        "sowing": "Choose the sowing period according to season and district advice.",
        "steps": ["Prepare a clean and well-drained field.", "Use quality seed of a recommended variety.", "Maintain suitable plant spacing.", "Remove weeds during early growth.", "Monitor leaves and pods for insect damage.", "Harvest when pods mature."],
        "problems": ["Yellow mosaic disease", "Aphids", "Whitefly", "Pod borer"],
        "tips": ["Use healthy seed.", "Monitor for yellow mosaic symptoms.", "Avoid excessive irrigation."],
        "varieties": "Select varieties recommended for the season and district."
    },
    "Chickpea": {
        "emoji": "🫘", "category": "Pulse",
        "season": "Rabi / winter",
        "soil": "Well-drained loam to sandy-loam soil.",
        "climate": "Cool, relatively dry conditions are generally favourable.",
        "water": "Avoid waterlogging. Water needs depend on soil and rainfall.",
        "sowing": "Follow district-specific Rabi recommendations.",
        "steps": ["Prepare a well-drained seedbed.", "Use certified and healthy seed.", "Sow at locally recommended spacing.", "Manage weeds during early growth.", "Monitor for wilt and pod borer.", "Harvest when plants and pods become dry."],
        "problems": ["Fusarium wilt", "Dry root rot", "Pod borer", "Ascochyta blight"],
        "tips": ["Use disease-free seed.", "Practise crop rotation.", "Avoid excessive irrigation."],
        "varieties": "Choose chickpea varieties recommended for your district and season."
    },
    "Tomato": {
        "emoji": "🍅", "category": "Vegetable",
        "season": "Mainly Rabi / winter; other seasons depend on location and variety",
        "soil": "Well-drained fertile loam soil.",
        "climate": "Moderate temperatures are generally favourable.",
        "water": "Maintain consistent soil moisture. Avoid waterlogging and irregular watering.",
        "sowing": "Nursery and transplanting times depend on season and local conditions.",
        "steps": ["Prepare a nursery using healthy seed.", "Select healthy seedlings for transplanting.", "Prepare beds with good drainage.", "Provide suitable plant support where needed.", "Monitor leaves and fruits regularly.", "Harvest at the maturity stage required by the market."],
        "problems": ["Early blight", "Late blight", "Leaf curl virus", "Fruit borer", "Bacterial wilt"],
        "tips": ["Use healthy seedlings.", "Remove severely diseased plant material appropriately.", "Avoid waterlogging and monitor leaf symptoms."],
        "varieties": "Select varieties suited to the season, district and market requirement."
    },
    "Brinjal": {
        "emoji": "🍆", "category": "Vegetable",
        "season": "Different seasons depending on local conditions",
        "soil": "Fertile, well-drained loam soil.",
        "climate": "Warm conditions are generally suitable.",
        "water": "Maintain adequate moisture and ensure good drainage.",
        "sowing": "Nursery and transplanting schedules vary by season.",
        "steps": ["Raise healthy seedlings in a nursery.", "Transplant healthy seedlings into prepared beds.", "Maintain recommended spacing.", "Remove weeds and monitor plant growth.", "Inspect shoots and fruits for damage.", "Harvest fruits at suitable market maturity."],
        "problems": ["Shoot and fruit borer", "Bacterial wilt", "Little leaf disease", "Aphids"],
        "tips": ["Inspect shoots and fruits regularly.", "Remove affected plant parts where appropriate.", "Use integrated pest management."],
        "varieties": "Select varieties suited to local conditions and market demand."
    },
    "Chilli": {
        "emoji": "🌶️", "category": "Vegetable",
        "season": "Season varies by production system and location",
        "soil": "Well-drained fertile loam soil.",
        "climate": "Warm conditions are generally suitable.",
        "water": "Maintain consistent moisture, particularly during flowering and fruit development.",
        "sowing": "Follow local nursery and transplanting recommendations.",
        "steps": ["Use healthy seed from a reliable source.", "Raise seedlings in a suitable nursery.", "Transplant healthy seedlings.", "Control weeds and maintain drainage.", "Monitor leaves for curling and unusual symptoms.", "Harvest according to the fresh or dry market."],
        "problems": ["Anthracnose", "Thrips", "Mites", "Leaf curl virus", "Fruit rot"],
        "tips": ["Use healthy seedlings.", "Monitor for sucking pests.", "Remove severely affected plants when appropriate."],
        "varieties": "Choose varieties according to local conditions and fresh or dry chilli market needs."
    },
    "Cauliflower": {
        "emoji": "🥦", "category": "Vegetable",
        "season": "Cool-season vegetable; variety determines suitable planting time",
        "soil": "Fertile, well-drained loam soil.",
        "climate": "Temperature requirements vary considerably by variety.",
        "water": "Maintain even soil moisture and avoid waterlogging.",
        "sowing": "Choose early, mid-season or late varieties according to the local planting calendar.",
        "steps": ["Raise healthy seedlings in a nursery.", "Prepare fertile, well-drained beds.", "Transplant seedlings at suitable spacing.", "Maintain regular moisture.", "Monitor for caterpillars and leaf damage.", "Harvest when the curd is compact."],
        "problems": ["Diamondback moth", "Cabbage butterfly", "Black rot", "Downy mildew"],
        "tips": ["Select a variety suitable for the season.", "Inspect leaves regularly.", "Harvest before the curd becomes loose."],
        "varieties": "Use varieties recommended for the planting season by your local agricultural university or extension office."
    }
}
