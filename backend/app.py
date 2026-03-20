from flask import Flask, request, jsonify, send_from_directory, session
from flask_cors import CORS
from datetime import datetime
import os
import random
from db import connect_to_mongodb, close_connection, get_database

# Get the path to the frontend directory
frontend_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'frontend')

app = Flask(__name__, static_folder=frontend_dir, static_url_path='/')
CORS(app)
app.secret_key = 'smart-parking-secret-key'

# Initialize MongoDB connection
try:
    connect_to_mongodb()
except Exception as e:
    print(f"Warning: MongoDB connection failed. Running in in-memory mode.")
    print(f"Error: {e}")

# Print startup info
print("\n" + "="*60)
print("Smart Parking Lot Manager - Backend Server")
print("="*60)

from werkzeug.security import generate_password_hash, check_password_hash
users_db = {}  # Deprecated: now using MongoDB

class ParkingLot:
    """In-memory parking lot manager"""
    def __init__(self, capacity=10):
        self.capacity = capacity
        self.parked_vehicles = {}  # {vehicle_number: entry_time}
        self.spaces = [f"Space-{i+1}" for i in range(capacity)]  # Space names
        self.history = []  # Track all entries/exits
        print(f"[+] Parking lot initialized with capacity: {capacity}")
    
    def enter_vehicle(self, vehicle_number, username=None, vehicle_type=None):
        """Attempt to park a vehicle"""
        vehicle_number = vehicle_number.upper().strip()
        
        # Check if vehicle is already parked
        if vehicle_number in self.parked_vehicles:
            return False, f"Vehicle {vehicle_number} is already parked in the lot."
        
        # Check if lot is full
        if len(self.parked_vehicles) >= self.capacity:
            return False, "Parking lot is full. No spaces available."
        
        # Randomly allocate a space
        available_spaces = [s for s in self.spaces if s not in self.parked_vehicles.values()]
        if not available_spaces:
            return False, "No available spaces."
        allocated_space = random.choice(available_spaces)
        entry_time = datetime.now().isoformat()
        self.parked_vehicles[vehicle_number] = allocated_space
        self.history.append({
            'vehicle': vehicle_number,
            'action': 'entered',
            'time': entry_time,
            'space': allocated_space,
            'type': vehicle_type,
            'user': username
        })
        # Track user activity
        if username and username in users_db:
            users_db[username].setdefault('history', []).append({
                'vehicle': vehicle_number,
                'action': 'entered',
                'time': entry_time,
                'space': allocated_space,
                'type': vehicle_type
            })
        return True, f"Vehicle {vehicle_number} parked in {allocated_space}."
    
    def exit_vehicle(self, vehicle_number, username=None):
        """Attempt to remove a vehicle from the lot"""
        vehicle_number = vehicle_number.upper().strip()
        
        # Check if vehicle is in the lot
        if vehicle_number not in self.parked_vehicles:
            return False, f"Vehicle {vehicle_number} is not in the parking lot."
        
        # Remove the vehicle
        space = self.parked_vehicles[vehicle_number]
        del self.parked_vehicles[vehicle_number]
        exit_time = datetime.now().isoformat()
        self.history.append({
            'vehicle': vehicle_number,
            'action': 'exited',
            'time': exit_time,
            'space': space,
            'user': username
        })
        if username and username in users_db:
            users_db[username].setdefault('history', []).append({
                'vehicle': vehicle_number,
                'action': 'exited',
                'time': exit_time,
                'space': space
            })
        return True, f"Vehicle {vehicle_number} has exited from {space}. Spot is now available."
    
    def get_available_spaces(self):
        """Get number of available parking spaces"""
        return self.capacity - len(self.parked_vehicles)
    
    def get_parked_vehicles(self):
        """Get list of all currently parked vehicles and their spaces"""
        return [{'vehicle': v, 'space': s} for v, s in self.parked_vehicles.items()]
    
    def get_status(self):
        """Get current status of the parking lot"""
        occupied = len(self.parked_vehicles)
        return {
            'total_capacity': self.capacity,
            'occupied_spaces': occupied,
            'available_spaces': self.get_available_spaces(),
            'parked_vehicles': self.get_parked_vehicles(),
            'spaces': self.spaces,
            'occupancy_rate': round((occupied / self.capacity) * 100, 2)
        }
    
    def get_history(self, limit=100):
        """Get history of all vehicle entries and exits"""
        return self.history[-limit:] if self.history else []
    
    def clear_all_data(self):
        """Clear all parking data"""
        self.parked_vehicles = {}
        self.history = []
        return True

# Initialize parking lot
parking_lot = ParkingLot(capacity=10)

# ========================= API Routes =========================

@app.route('/api/status', methods=['GET'])
def get_status():
    """Get current parking lot status"""
    return jsonify(parking_lot.get_status())

@app.route('/api/enter', methods=['POST'])
def enter_vehicle():
    """Park a vehicle"""
    try:
        data = request.get_json()
        if not data or 'vehicle_number' not in data:
            return jsonify({'success': False, 'message': 'Vehicle number is required.'}), 400
        username = data.get('username')
        vehicle_type = data.get('vehicle_type')
        success, message = parking_lot.enter_vehicle(data['vehicle_number'], username=username, vehicle_type=vehicle_type)
        return jsonify({
            'success': success,
            'message': message,
            'status': parking_lot.get_status()
        })
    except Exception as e:
        return jsonify({'success': False, 'message': f'Error: {str(e)}'}), 500

@app.route('/api/exit', methods=['POST'])
def exit_vehicle():
    """Remove a vehicle from the lot"""
    try:
        data = request.get_json()
        if not data or 'vehicle_number' not in data:
            return jsonify({'success': False, 'message': 'Vehicle number is required.'}), 400
        username = data.get('username')
        success, message = parking_lot.exit_vehicle(data['vehicle_number'], username=username)
        return jsonify({
            'success': success,
            'message': message,
            'status': parking_lot.get_status()
        })
    except Exception as e:
        return jsonify({'success': False, 'message': f'Error: {str(e)}'}), 500

@app.route('/api/vehicles', methods=['GET'])
def get_vehicles():
    """Get list of parked vehicles and their spaces"""
    vehicles = parking_lot.get_parked_vehicles()
    return jsonify({
        'parked_vehicles': vehicles,
        'count': len(vehicles)
    })

@app.route('/api/history', methods=['GET'])
def get_history():
    """Get history of all entries and exits"""
    username = request.args.get('username')
    if username and username in users_db:
        return jsonify({'history': users_db[username].get('history', [])})
    return jsonify({'history': parking_lot.get_history()})

from pymongo.errors import DuplicateKeyError

# MongoDB user authentication
@app.route('/api/signup', methods=['POST'])
def signup():
    data = request.get_json()
    username = data.get('username')
    email = data.get('email')
    password = data.get('password')
    if not username or not password:
        return jsonify({'success': False, 'message': 'Username and password required.'}), 400
    db = get_database()
    users = db['users']
    # first check that username is not already taken
    if users.find_one({'username': username}):
        return jsonify({'success': False, 'message': 'Username already exists.'}), 400
    # first check that email is not already taken
    if users.find_one({'email': email}):
        return jsonify({'success': False, 'message': 'Email already exists.'}), 400
    try:
        users.insert_one({
            'username': username,
            'password': generate_password_hash(password),
            'email': email,
            'history': []
        })
        # Store user info in localStorage for frontend
        user_info = {'username': username, 'email': email}
        return jsonify({'success': True, 'message': 'Signup successful.', 'user': user_info})
    except DuplicateKeyError:
        return jsonify({'success': False, 'message': 'Username already exists.'}), 400

@app.route('/api/login', methods=['POST'])
def login():
    data = request.get_json()

    email = data.get('email')
    password = data.get('password')

    if not email or not password:
        return jsonify({'success': False, 'message': 'Email and password are required.'}), 400

    db = get_database()

    users = db['users']
    user = users.find_one({'email': email})

    # Check if user exists and password is correct
    if not user or not check_password_hash(user['password'], password):
        return jsonify({'success': False, 'message': 'Invalid email or password.'}), 401

    # Return username and email so frontend can store both
    user_info = {'username': user.get('username'), 'email': user.get('email')}
    return jsonify({'success': True, 'message': 'Login successful.', 'user': user_info})

@app.route('/api/reset', methods=['POST'])
def reset_parking_lot():
    """Reset all parking data"""
    parking_lot.clear_all_data()
    return jsonify({
        'success': True,
        'message': 'Parking lot data has been reset.',
        'status': parking_lot.get_status()
    })

@app.route('/api/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({
        'status': 'healthy',
        'server': 'running',
        'parked_vehicles': len(parking_lot.get_parked_vehicles()),
        'available_spaces': parking_lot.get_available_spaces()
    })

# ========================= Static File Routes =========================

@app.route('/')
def serve_index():
    """Serve the main index.html file"""
    return send_from_directory(frontend_dir, 'index.html')

@app.route('/<path:filename>')
def serve_static(filename):
    """Serve static files (CSS, JS, etc.)"""
    return send_from_directory(frontend_dir, filename)

# ========================= Error Handlers =========================

@app.errorhandler(404)
def not_found(error):
    """Handle 404 errors"""
    return jsonify({'error': 'Resource not found'}), 404

@app.errorhandler(500)
def server_error(error):
    """Handle 500 errors"""
    return jsonify({'error': 'Internal server error'}), 500

# ========================= Main =========================

if __name__ == '__main__':
    print(f"Frontend path: {frontend_dir}")
    print(f"Server: http://127.0.0.1:5000")
    print("Debug mode: ON")
    print("="*60 + "\n")
    app.run(debug=True, host='127.0.0.1', port=5000)
