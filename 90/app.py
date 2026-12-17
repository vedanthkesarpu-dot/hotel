from flask import Flask, abort, redirect, render_template, request, session, url_for
from config import Config
from urllib.parse import quote

app = Flask(__name__)
app.config.from_object(Config)
app.config["PROPERTY"] = {"phone": "+91 832 555 0142", "email": "hello@blissfulabodes.example", "address": "18 Palm Cove Road, Goa, India", "pin": "403001"}

ROOM_TEMPLATES = [
    {"type":"Suite","size":"48 m²","capacity":5,"image":"https://images.unsplash.com/photo-1611892440504-42a792e24d32?auto=format&fit=crop&w=1200&q=85","images":["https://images.unsplash.com/photo-1611892440504-42a792e24d32?auto=format&fit=crop&w=1200&q=85","https://images.unsplash.com/photo-1617104678098-de229db51175?auto=format&fit=crop&w=1200&q=85","https://images.unsplash.com/photo-1600607687939-ce8a6c25118c?auto=format&fit=crop&w=1200&q=85"],"description":"A light-filled coastal retreat with thoughtful details.","facilities":["Ocean view","Private balcony","Rain shower","High-speed Wi-Fi"]},
    {"type":"Deluxe","size":"36 m²","capacity":4,"image":"https://images.unsplash.com/photo-1617104678098-de229db51175?auto=format&fit=crop&w=1200&q=85","images":["https://images.unsplash.com/photo-1617104678098-de229db51175?auto=format&fit=crop&w=1200&q=85","https://images.unsplash.com/photo-1611892440504-42a792e24d32?auto=format&fit=crop&w=1200&q=85","https://images.unsplash.com/photo-1600210492486-724fe5c67fb0?auto=format&fit=crop&w=1200&q=85"],"description":"A calm garden hideaway for slow mornings and restorative evenings.","facilities":["Garden terrace","Queen bed","Rain shower","Breakfast included"]},
    {"type":"Classic","size":"30 m²","capacity":3,"image":"https://images.unsplash.com/photo-1618221195710-dd6b41faaea6?auto=format&fit=crop&w=1200&q=85","images":["https://images.unsplash.com/photo-1618221195710-dd6b41faaea6?auto=format&fit=crop&w=1200&q=85","https://images.unsplash.com/photo-1611892440504-42a792e24d32?auto=format&fit=crop&w=1200&q=85","https://images.unsplash.com/photo-1617104678098-de229db51175?auto=format&fit=crop&w=1200&q=85"],"description":"Natural textures and a restful king bed make an inviting island base.","facilities":["King bed","Work desk","Rain shower","Garden view"]},
]

def commons_photo(filename):
    encoded_filename = quote(filename, safe='')
    file_page = quote(filename.replace(' ', '_'), safe=':')
    return {
        "src": f"https://commons.wikimedia.org/wiki/Special:FilePath/{encoded_filename}?width=1200",
        "credit_url": f"https://commons.wikimedia.org/wiki/File:{file_page}",
    }

GOA_PLACE_DATA = [
    {
        "name": "Miramar Beach",
        "description": "A broad stretch of sand by Panaji, especially lovely for a coastal walk at sunset.",
        "photos": ["Miramar 24022016.jpg", "Miramar Beach 012016.jpg", "Miramar Beach 2.JPG", "Miramar beach goa.JPG", "Miramar Beach, Panji, Goa - panoramio.jpg"],
    },
    {
        "name": "Dona Paula",
        "description": "A seaside viewpoint and bay with sweeping views over the water.",
        "photos": ["Dona Paula (16875316054).jpg", "Dona Paula (17310281380).jpg", "Dona Paula (17497870795).jpg", "Dona Paula - panoramio (2).jpg", "Dona Paula Jetty.jpg"],
    },
    {
        "name": "Fontainhas",
        "description": "Panaji’s heritage quarter, known for colorful Portuguese-era homes and narrow lanes.",
        "photos": ["A house on the streets of Fontainhas, Panaji (02).jpg", "A house on the streets of Fontainhas, Panaji (05).jpg", "A house on the streets of Fontainhas, Panaji (07).jpg", "A Guest house on the streets of Fontainhas, Panaji.jpg", "Pathway in Fontainhas with potted plants and Transformers.jpg"],
    },
    {
        "name": "Reis Magos Fort",
        "description": "A historic riverside fort across the Mandovi from Panaji, with views over the water.",
        "photos": ["Reis Magos Fort Bardez Goa 01.jpg", "Reis Magos Fort,Goa.jpg", "Reis Magos Fort Goa vrvbgoa2k24 (10).jpg", "Reis Magos Fort Goa vrvbgoa2k24 (107).jpg", "Reis Magos Fort Goa vrvbgoa2k24 (145).jpg"],
    },
    {
        "name": "Basilica of Bom Jesus",
        "description": "Explore the baroque church and heritage precinct in Old Goa, a UNESCO World Heritage site.",
        "photos": ["Basilica de Bom Jesus.jpg", "Basilica of Bom Jesus 01.jpg", "Basilica of Bom Jesus 02.jpg", "Basilica of Bom Jesus AG001.jpg", "Basilica Of Bom Jesus 3.jpg"],
    },
    {
        "name": "Our Lady of the Immaculate Conception Church",
        "description": "Visit Panaji’s landmark church, known for its bright white façade and sweeping steps.",
        "photos": ["Church of Immaculate Conception, Panjim 1.jpg", "Church of Immaculate Conception, Panjim 2.jpg", "Church of Immaculate Conception, Panjim 4.jpg", "Our Lady of the Immaculate Conception Church Goa.jpg", "Our Lady of the Immaculate Conception Church in Night.jpg"],
    },
    {
        "name": "Goa Science Centre",
        "description": "A family-friendly science museum and planetarium in the Miramar area.",
        "photos": ["Entrance to Goa Science Center.jpg", "Goa Science Centre at Miramar 2.jpg", "Goa Science Centre at Miramar 3.jpg", "Goa Science Centre at Miramar, circa 2006.jpg", "Pipeline for sound tricks at the Goa Science Museum, Miramar. Circa 2006.jpg"],
    },
    {
        "name": "Salim Ali Bird Sanctuary",
        "description": "Explore a quiet mangrove sanctuary on Chorao Island along the Mandovi River.",
        "photos": ["Dr Salim Ali Bird Sanctuary.jpg", "Early morning in Sanctuary.jpg", "Morning Panorma.jpg", "Salim Ali Bird Sanctuary, Goa.jpg", "Salim ali sanctuary walkway.jpg"],
    },
    {
        "name": "Se Cathedral",
        "description": "See one of the great historic churches in Old Goa, with a richly detailed interior.",
        "photos": ["0471 Old Goa - Sé Cathedral 2006-02-13 17-36-03 (10543535834).jpg", "0476 Old Goa 2006-02-13 17-45-36 (10543531126).jpg", "Bell Tower on Se Cathedral.jpg", "Monument at Old Goa -- Se Cathedral 02.jpg", "Se Cathedral 1, Old Goa.jpg"],
    },
    {
        "name": "Fort Aguada",
        "description": "Walk the historic ramparts and take in wide coastal views at this seventeenth-century fort.",
        "photos": ["Aguada fort Goa vrvbgoa2k24 (1).jpg", "Aguada fort Goa vrvbgoa2k24 (10).jpg", "Fort Aguada - the seventeenth-century Portuguese fort, in Goa.jpg", "Fort Aguada Remote view 25012016.jpg", "View of Arabian Sea from Fort Aguada (2005).jpg"],
    },
]
GOA_PLACES = [
    {
        **place,
        "images": [commons_photo(photo) for photo in place["photos"]],
        "maps_url": f"https://www.google.com/maps/search/?api=1&query={quote(place['name'] + ', Goa')}",
    }
    for place in GOA_PLACE_DATA
]
PHOTO_SETS = [
    ["photo-1600607687939-ce8a6c25118c", "photo-1611892440504-42a792e24d32", "photo-1617104678098-de229db51175"],
    ["photo-1617104678098-de229db51175", "photo-1600210492486-724fe5c67fb0", "photo-1618221195710-dd6b41faaea6"],
    ["photo-1618221195710-dd6b41faaea6", "photo-1600607687939-ce8a6c25118c", "photo-1600210492486-724fe5c67fb0"],
]
for index, room_template in enumerate(ROOM_TEMPLATES):
    room_template["images"] = [f"https://images.unsplash.com/{photo}?auto=format&fit=crop&w=1500&q=90" for photo in PHOTO_SETS[index]]
    room_template["image"] = room_template["images"][0]
ROOM_IMAGE_POOLS = {'room': ['photo-1600210492486-724fe5c67fb0', 'photo-1617104678098-de229db51175', 'photo-1618221195710-dd6b41faaea6', 'photo-1600607687939-ce8a6c25118c', 'photo-1611892440504-42a792e24d32', 'photo-1616486338812-3dadae4b4ace'], 'bedroom': ['photo-1611892440504-42a792e24d32', 'photo-1600607687939-ce8a6c25118c', 'photo-1617104678098-de229db51175', 'photo-1618221195710-dd6b41faaea6', 'photo-1540518614846-7eded433c457', 'photo-1615874694520-474822394e73'], 'furniture': ['photo-1616486338812-3dadae4b4ace', 'photo-1600566753086-00f18fb6b3ea', 'photo-1600210492486-724fe5c67fb0', 'photo-1556912167-f556f1f39fdf', 'photo-1618221195710-dd6b41faaea6', 'photo-1617104678098-de229db51175']}
ROOMS = []
FURNITURE = {"102", "202", "302", "402", "502", "602", "103", "203", "303", "403", "503", "603"}
DOUBLE_ROOMS = {f"{floor}01" for floor in range(1, 7)}
CLASSIC = DOUBLE_ROOMS | {f"{floor}04" for floor in range(1, 7)}
VIEW_POINT = {f"{floor}02" for floor in range(2, 7)}
for floor in range(1, 7):
    for slot in range(1, 6):
        template = ROOM_TEMPLATES[(slot - 1) % len(ROOM_TEMPLATES)]
        premium = slot <= 2
        room_number = f"{floor}{slot:02d}"
        base_price = (12500 if slot == 1 else 10500) if premium else (8500 if slot == 3 else 6500)
        price = base_price + (floor - 1) * 500
        original = round(price * 1.15 / 500) * 500
        room = dict(template)
        room.update({"id":f"room-{room_number}","name":f"Floor {floor} {template['type']} Room {room_number}","price":price,"original_price":original,"capacity":template["capacity"],"floor":floor,"room_number":room_number,"ac":"AC" if slot % 2 else "Non-AC","tag":f"Save {round((original-price)*100/original)}% · {'Premium' if premium else 'Great value'}"})
        room_index = (floor - 1) * 5 + (slot - 1)
        room_photo_ids = [ROOM_IMAGE_POOLS[category][room_index % len(ROOM_IMAGE_POOLS[category])] for category in ("room", "bedroom", "furniture")]
        room["images"] = [f"https://images.unsplash.com/{photo}?auto=format&fit=crop&w=1500&q=90" for photo in room_photo_ids]
        room["image"] = room["images"][0]
        if room_number == "101":
            room["images"] = ["/static/images/room-101-bedroom.jpg", "/static/images/room-101-view.jpg", "/static/images/room-101-bathroom.jpg"]
            room["image"] = room["images"][0]
            room["gallery_labels"] = ["Bedroom", "Outdoor view", "Bathroom"]
        if room_number in {"105", "205", "305", "405", "505", "605"}:
            room["images"] = ["/static/images/suite-courtyard.jpg", "/static/images/suite-bathroom.jpg", "/static/images/suite-bedroom.jpg"]
            room["image"] = room["images"][0]
            room["gallery_labels"] = ["Courtyard view", "Bathroom", "Bedroom"]
        if room_number in {"101", "201", "301", "401", "501", "601"}:
            room["images"] = ["/static/images/suite-101-bathroom.jpg", "/static/images/suite-101-bedroom.jpg", "/static/images/suite-101-courtyard.jpg"]
            room["image"] = room["images"][0]
            room["gallery_labels"] = ["Bathroom", "Bedroom", "Courtyard"]
        if room_number in {"102", "202", "302", "402", "502", "602"}:
            room["images"] = ["/static/images/suite-102-lounge.jpg", "/static/images/suite-102-bedroom.jpg", "/static/images/suite-102-bathroom.jpg"]
            room["image"] = room["images"][0]
            room["gallery_labels"] = ["Lounge", "Bedroom", "Bathroom"]
        if room_number in {"104", "204", "304", "404", "504", "604"}:
            room["images"] = ["/static/images/suite-104-view.jpg", "/static/images/suite-104-bathroom.jpg", "/static/images/suite-104-bedroom.jpg"]
            room["image"] = room["images"][0]
            room["gallery_labels"] = ["Room view", "Bathroom", "Bedroom"]
        room_type_ids = ["type1"]
        if room_number in FURNITURE:
            room_type_ids.append("type2")
        if room_number in CLASSIC:
            room_type_ids.append("type3")
        if room_number in VIEW_POINT:
            room_type_ids.append("type4")
        if room_number in DOUBLE_ROOMS:
            room_type_ids.append("type5")
        room["room_types"] = room_type_ids
        category_names = {"type2": "Furniture", "type3": "Classic", "type4": "View point", "type5": "Double rooms"}
        room["category_label"] = " · ".join(category_names[item] for item in room_type_ids if item != "type1")
        room["name"] = f"Floor {floor} Room {room_number}"
        if room_number == "104":
            room["images"] = ["/static/images/room-104-bedroom.jpg", "/static/images/room-104-bathroom.jpg", "/static/images/room-104-lounge.jpg"]
            room["image"] = room["images"][0]
            room["gallery_labels"] = ["Bedroom", "Bathroom", "Lounge"]
        ROOMS.append(room)

@app.route('/')
def index():
    rooms_by_number = {room['room_number']: room for room in ROOMS}
    featured_room_types = [
        ('Type 1 — All type rooms', '601'),
        ('Type 2 — Furniture rooms', '102'),
        ('Type 3 — Classic rooms', '104'),
        ('Type 4 — View point rooms', '202'),
        ('Type 5 — Double rooms', '101'),
    ]
    featured_rooms = []
    for room_type, room_number in featured_room_types:
        room = dict(rooms_by_number[room_number])
        room['showcase_type'] = room_type
        featured_rooms.append(room)
    return render_template('index.html', rooms=featured_rooms, places=GOA_PLACES)
@app.route('/settings')
def settings(): return render_template('settings.html')
@app.route('/logout', methods=['GET','POST'])
def logout():
    session.pop('user_signed_in', None)
    session.pop('user_identity', None)
    session.pop('user_role', None)
    return render_template('login.html', logged_out=True)
@app.route('/rooms')
def rooms(): return render_template('rooms.html', rooms=ROOMS)
@app.route('/rooms/<room_id>')
def room_detail(room_id):
    room=next((x for x in ROOMS if x['id']==room_id),None)
    if not room: abort(404)
    return render_template('room_details.html',room=room)
@app.route('/about')
def about(): return render_template('about.html')
@app.route('/contact')
def contact(): return render_template('contact.html')
@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        identity = request.form.get('identity', '').strip()
        password = request.form.get('password', '')
        role = request.form.get('role', 'guest')
        if identity and role in {'guest', 'staff', 'admin'} and (len(password) >= 8 or not password):
            session['user_signed_in'] = True
            session['user_identity'] = identity
            session['user_role'] = role
            destination = {'guest': 'profile', 'staff': 'staff_dashboard', 'admin': 'admin_dashboard'}[role]
            return redirect(url_for(destination))
        return render_template('login.html', login_error='Choose a role and enter your email or phone with a password of at least 8 characters.')
    return render_template('login.html')
@app.route('/register')
def register(): return render_template('register.html')
@app.route('/booking/<room_id>', methods=['GET','POST'])
def booking(room_id):
    room=next((x for x in ROOMS if x['id']==room_id),None)
    if not room: abort(404)
    return render_template('booking.html',room=room,request_submitted=request.method=='POST')
@app.route('/dashboard')
def guest_dashboard():
    if not session.get('user_signed_in') or session.get('user_role') != 'guest':
        return redirect(url_for('login'))
    return render_template('guest_dashboard.html')
@app.route('/staff')
def staff_dashboard():
    if session.get('user_role') != 'staff':
        return redirect(url_for('login'))
    return render_template('staff_dashboard.html')
@app.route('/admin')
def admin_dashboard():
    if session.get('user_role') != 'admin':
        return redirect(url_for('login'))
    return render_template('admin_dashboard.html')
@app.route('/profile')
def profile():
    if not session.get('user_signed_in') or session.get('user_role') != 'guest':
        return redirect(url_for('login'))
    return render_template('profile.html')
@app.errorhandler(404)
def not_found(_): return render_template('errors/404.html'),404
@app.errorhandler(500)
def server_error(_): return render_template('errors/500.html'),500

if __name__=='__main__': app.run(debug=True)

