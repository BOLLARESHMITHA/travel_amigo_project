from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()

class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password = db.Column(db.String(128), nullable=False)

    itineraries = db.relationship('Itinerary', backref='user', lazy=True)
    emergency_services = db.relationship('EmergencyService', backref='user', lazy=True)
    pass

    def __repr__(self):
        return f"<User {self.username}>"

class Contact(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100))
    email = db.Column(db.String(100))
    message = db.Column(db.Text)

    def __repr__(self):
        return f"<Contact {self.name} - {self.email}>"

class Itinerary(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    place = db.Column(db.String(100), nullable=False)
    date = db.Column(db.String(20), nullable=False)
    notes = db.Column(db.Text)
    latitude = db.Column(db.Float)
    longitude = db.Column(db.Float)
    pass

    def __repr__(self):
        return f"<Itinerary {self.place} on {self.date}>"

class EmergencyService(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    name = db.Column(db.String(200))
    address = db.Column(db.String(200))
    rating = db.Column(db.Float)
    lat = db.Column(db.Float)
    lng = db.Column(db.Float)
    service_type = db.Column(db.String(50))
    photo_url = db.Column(db.String(255))
    date = db.Column(db.String(20))
    pass

    def __repr__(self):
        return f"<EmergencyService {self.name} ({self.service_type})>"

class PlaceInfo(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    description = db.Column(db.String(500))
    image_url = db.Column(db.String(500))
    latitude = db.Column(db.Float)
    longitude = db.Column(db.Float)
    nearby_hotels = db.Column(db.String(500))
    nearby_restaurants = db.Column(db.String(500))
    best_time_to_visit = db.Column(db.String(100))
    why_visit = db.Column(db.String(500))
    location = db.Column(db.String(100))
    pass

    def __repr__(self):
        return f'<PlaceInfo {self.name}>'

def init_db(app):
    db.init_app(app)
    with app.app_context():
        db.create_all()
        populate_db(db)

def populate_db(current_db):
    if PlaceInfo.query.first() is None:
        print("Populating the database with place data...")
        places = [
            PlaceInfo(
                name="Jammu & Kashmir",
                description="Jammu and Kashmir is known for its stunning valleys, snow-capped mountains, and serene lakes.",
                image_url="https://cdn.britannica.com/74/144674-050-D5755E4F/Jhelum-River-Srinagar-India-Jammu-and-Kashmir.jpg",
                latitude=33.7782,
                longitude=76.5762,
                nearby_hotels="The Lalit Srinagar, Hotel Grand Mahal",
                nearby_restaurants="Ahdoos, Mughal Darbar",
                best_time_to_visit="March to October",
                why_visit="Scenic beauty, adventure activities, cultural heritage",
                location="Northern India"
            ),
            PlaceInfo(
                name="Uttarakhand",
                description="Known as the 'Land of Gods,' Uttarakhand is famous for spiritual sites and stunning Himalayan views.",
                image_url="https://captureatrip-cms-storage.s3.ap-south-1.amazonaws.com/Agastmuni_in_kedernath_197ed294e3.webp",
                latitude=30.0668,
                longitude=79.0193,
                nearby_hotels="The Roseate Ganges, JW Marriott Mussoorie Walnut Grove Resort & Spa",
                nearby_restaurants="Chotiwala, Kalsang Friends Corner",
                best_time_to_visit="March to June, September to November",
                why_visit="Pilgrimage, yoga retreats, adventure sports, scenic landscapes",
                location="Northern India"
            ),
            PlaceInfo(
                name="Punjab",
                description="Punjab is a state in northern India known for its rich culture, fertile lands, and the Golden Temple in Amritsar, the holiest shrine of Sikhism.",
                image_url="https://t4.ftcdn.net/jpg/09/97/91/33/360_F_997913375_3mUkVMEFILMpySg9oI4wwyptUnAI2JeX.jpg",
                latitude=31.1471,
                longitude=75.3412,
                nearby_hotels="Hyatt Regency Ludhiana, Radisson Blu Hotel Jalandhar",
                nearby_restaurants="Bharawan Da Dhaba, Kesar Da Dhaba",
                best_time_to_visit="October to March",
                why_visit="Religious sites, vibrant culture, delicious cuisine, historical significance",
                location="Northern India"
            ),
            PlaceInfo(
                name="Haryana",
                description="Haryana is a state in northern India, known for its agriculture and proximity to Delhi. It offers a mix of rural and urban experiences.",
                image_url="https://images.travelandleisureasia.com/wp-content/uploads/sites/2/2024/06/26153624/Brahma-Sarovar-Kurukshetra-Sourabh-Patiyal-Designs-Shutterstock.jpg",
                latitude=29.0588,
                longitude=76.0856,
                nearby_hotels="The Oberoi Gurgaon, Trident Gurgaon",
                nearby_restaurants="Gulshan Dhaba, The Pal Dhaba",
                best_time_to_visit="October to April",
                why_visit="Industrial hubs, agricultural landscapes, historical sites near Delhi",
                location="Northern India"
            ),
            PlaceInfo(
                name="Rajasthan",
                description="Rajasthan, the 'Land of Kings,' is famous for its majestic forts, palaces, vibrant culture, and desert landscapes. Cities like Jaipur, Udaipur, and Jodhpur are major tourist attractions.",
                image_url="https://upload.wikimedia.org/wikipedia/commons/thumb/3/35/Hawa_Mahal_Jaipur%2C_Rajasthan.jpg/2560px-Hawa_Mahal_Jaipur%2C_Rajasthan.jpg",
                latitude=27.0238,
                longitude=74.2179,
                nearby_hotels="Umaid Bhawan Palace Jodhpur, Taj Lake Palace Udaipur",
                nearby_restaurants="Laxmi Misthan Bhandar, Niros",
                best_time_to_visit="October to March",
                why_visit="Historical forts and palaces, colorful culture, desert safaris",
                location="Western India"
            ),
            PlaceInfo(
                name="Delhi",
                description="Delhi, the capital of India, is a bustling metropolis with a rich history, diverse culture, and numerous historical monuments, from the Mughal era to modern times.",
                image_url="https://www.revv.co.in/blogs/wp-content/uploads/2020/06/Safdarjung-Tomb.jpg",
                latitude=28.7041,
                longitude=77.1025,
                nearby_hotels="The Leela Palace New Delhi, ITC Maurya, a Luxury Collection Hotel, New Delhi",
                nearby_restaurants="Karim's, Indian Accent",
                best_time_to_visit="October to March",
                why_visit="Historical monuments, diverse cuisine, shopping, cultural experiences",
                location="Northern India"
            ),
	    PlaceInfo(
    name="Madhya Pradesh",
    description="Madhya Pradesh is home to rich history, ancient temples, and famous wildlife sanctuaries like Kanha and Bandhavgarh.",
    image_url="https://www.namasteindiatrip.com/wp-content/uploads/2019/08/Madhya-Pradesh-Travel-HD.jpg",
    latitude=23.4732,
    longitude=77.9470,
    nearby_hotels="Taj Lake Palace Udaipur, Radisson Blu Hotel Indore",
    nearby_restaurants="Sarafa Bazar, Chai Sutta Bar",
    best_time_to_visit="October to March",
    why_visit="Historic temples, wildlife safaris, ancient monuments",
    location="Central India"
),
PlaceInfo(
    name="Gujarat",
    description="Gujarat is known for its unique culture, the Rann of Kutch, Gir National Park, and the Somnath Temple.",
    image_url="https://imgcld.yatra.com/ytimages/image/upload/t_yt_blog_w_800_c_fill_g_auto_q_auto:good_f_jpg/v1543910417/StatueofUnity_1543908981.jpg",
    latitude=22.2587,
    longitude=71.1924,
    nearby_hotels="The Leela Gandhinagar, Novotel Ahmedabad",
    nearby_restaurants="Agashiye, Vishalla",
    best_time_to_visit="November to February",
    why_visit="Unique culture, historical landmarks, wildlife and desert landscapes",
    location="Western India"
),
PlaceInfo(
    name="Maharashtra",
    description="Maharashtra is known for its coastal cities like Mumbai, historic sites such as Ajanta and Ellora Caves, and lush hill stations.",
    image_url="https://maharashtratourism.gov.in/wp-content/uploads/2023/10/getway-of-india.webp",
    latitude=19.7515,
    longitude=75.7139,
    nearby_hotels="Taj Mahal Palace Mumbai, The St. Regis Mumbai",
    nearby_restaurants="Bademiya, Britannia & Co.",
    best_time_to_visit="November to March",
    why_visit="Vibrant culture, historical sites, scenic beaches",
    location="Western India"
),
PlaceInfo(
    name="Tamil Nadu",
    description="Tamil Nadu is known for its magnificent temples, rich cultural heritage, and beautiful coastal cities like Chennai and Pondicherry.",
    image_url="https://s7ap1.scene7.com/is/image/incredibleindia/1-meenakshi-amman-temple-madurai-tamil-nadu-attr-hero?qlt=82&ts=1726654442664",
    latitude=11.1276,
    longitude=78.6569,
    nearby_hotels="The Park Chennai, Taj Coromandel",
    nearby_restaurants="Sangeetha, Murugan Idli Shop",
    best_time_to_visit="November to February",
    why_visit="Historical temples, beaches, rich culture and cuisine",
    location="Southern India"
),
PlaceInfo(
    name="Kerala",
    description="Kerala, known as 'God's Own Country,' is famous for its backwaters, pristine beaches, and rich cultural heritage.",
    image_url="https://www.ekeralatourism.net/wp-content/uploads/2018/03/Alleppey.jpg",
    latitude=10.8505,
    longitude=76.2711,
    nearby_hotels="Leela Kovalam, The Zuri Kumarakom",
    nearby_restaurants="Bait, Kashi Art Café",
    best_time_to_visit="November to March",
    why_visit="Backwaters, beaches, cultural heritage, Ayurveda",
    location="Southern India"
),
PlaceInfo(
    name="Andhra Pradesh",
    description="Andhra Pradesh is famous for its temples like Tirumala Venkateswara, beautiful beaches, and historical sites like Amaravati.",
    image_url="https://www.travelviewpoint.com/wp-content/uploads/2019/11/Venkateswara-Temple-Tirumala-01-1.jpg",
    latitude=17.3616,
    longitude=78.4747,
    nearby_hotels="Novotel Visakhapatnam, Taj Gateway Hotel",
    nearby_restaurants="Sri Sairam, The Restaurant",
    best_time_to_visit="October to March",
    why_visit="Pilgrimage sites, historical landmarks, beaches",
    location="Southern India"
),
PlaceInfo(
    name="Telangana",
    description="Telangana is known for its rich history, architectural marvels like Charminar, and delicious Hyderabadi cuisine.",
    image_url="https://media.istockphoto.com/id/2168524178/photo/group-of-people-in-front-of-building.jpg?s=612x612&w=0&k=20&c=zhIMeFy0MdJHZ17bhv3LqvcdRsJ1w_uIQ3i1Nv5s82c=",
    latitude=18.1124,
    longitude=79.0193,
    nearby_hotels="Taj Krishna, ITC Kohenur",
    nearby_restaurants="Paradise Biryani, Bawarchi",
    best_time_to_visit="November to February",
    why_visit="Historical monuments, Hyderabadi biryani, IT hubs",
    location="Southern India"
),
PlaceInfo(
    name="Assam",
    description="Assam is famous for its tea plantations, Kaziranga National Park, and the mighty Brahmaputra River.",
    image_url="https://assets.traveltriangle.com/blog/wp-content/uploads/2018/02/Tocklai-Tea-Research-Centre.jpg",
    latitude=26.2006,
    longitude=92.9376,
    nearby_hotels="Radisson Blu Guwahati, Vivanta Guwahati",
    nearby_restaurants="Paradise, Terra Mayaa",
    best_time_to_visit="November to April",
    why_visit="Wildlife safaris, tea gardens, river cruises",
    location="Northeastern India"
),
PlaceInfo(
    name="Meghalaya",
    description="Meghalaya, the 'Abode of Clouds,' is known for its waterfalls, living root bridges, and lush green hills.",
    image_url="https://travellersescape.com/wp-content/uploads/2022/09/Bruised-PAssports-Meghalaya-Trip-Itinerary-5.jpg",
    latitude=25.4670,
    longitude=91.3662,
    nearby_hotels="Hotel Polo Towers, Ri Kynjai",
    nearby_restaurants="Café Shillong, Dylan's Café",
    best_time_to_visit="March to June",
    why_visit="Scenic landscapes, waterfalls, caves, cultural festivals",
    location="Northeastern India"
)

        ]
        current_db.session.add_all(places)
        current_db.session.commit()
        print("Database populated with places.")
    else:
        print("Database already contains place data.")
