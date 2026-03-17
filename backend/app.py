from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS
from datetime import datetime
import os
from db import connect_to_mongodb, close_connection, get_database

# Get the path to the frontend directory
frontend_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'frontend')

# Create Flask app with static file serving
app = Flask(__name__, static_folder=frontend_dir, static_url_path='/')
CORS(app)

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

class ParkingLot:
    """In-memory parking lot manager"""
    def __init__(self, capacity=10):
        self.capacity = capacity
        self.parked_vehicles = {}  # {vehicle_number: entry_time}
        self.history = []  # Track all entries/exits
        print(f"[+] Parking lot initialized with capacity: {capacity}")
    
    def enter_vehicle(self, vehicle_number):
        """Attempt to park a vehicle"""
        vehicle_number = vehicle_number.upper().strip()
        
        # Check if vehicle is already parked
        if vehicle_number in self.parked_vehicles:
            return False, f"Vehicle {vehicle_number} is already parked in the lot."
        
        # Check if lot is full
        if len(self.parked_vehicles) >= self.capacity:
            return False, "Parking lot is full. No spaces available."
        
        # Park the vehicle
        entry_time = datetime.now().isoformat()
        self.parked_vehicles[vehicle_number] = entry_time
        self.history.append({
            'vehicle': vehicle_number,
            'action': 'entered',
            'time': entry_time
        })
        
        return True, f"Vehicle {vehicle_number} parked successfully."
    
    def exit_vehicle(self, vehicle_number):
        """Attempt to remove a vehicle from the lot"""
        vehicle_number = vehicle_number.upper().strip()
        
        # Check if vehicle is in the lot
        if vehicle_number not in self.parked_vehicles:
            return False, f"Vehicle {vehicle_number} is not in the parking lot."
        
        # Remove the vehicle
        del self.parked_vehicles[vehicle_number]
        
        # Record in history
        exit_time = datetime.now().isoformat()
        self.history.append({
            'vehicle': vehicle_number,
            'action': 'exited',
            'time': exit_time
        })
        
        return True, f"Vehicle {vehicle_number} has exited. Spot is now available."
    
    def get_available_spaces(self):
        """Get number of available parking spaces"""
        return self.capacity - len(self.parked_vehicles)
    
    def get_parked_vehicles(self):
        """Get list of all currently parked vehicles"""
        return list(self.parked_vehicles.keys())
    
    def get_status(self):
        """Get current status of the parking lot"""
        occupied = len(self.parked_vehicles)
        return {
            'total_capacity': self.capacity,
            'occupied_spaces': occupied,
            'available_spaces': self.get_available_spaces(),
            'parked_vehicles': self.get_parked_vehicles(),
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
        
        success, message = parking_lot.enter_vehicle(data['vehicle_number'])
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
        
        success, message = parking_lot.exit_vehicle(data['vehicle_number'])
        return jsonify({
            'success': success,
            'message': message,
            'status': parking_lot.get_status()
        })
    except Exception as e:
        return jsonify({'success': False, 'message': f'Error: {str(e)}'}), 500

@app.route('/api/vehicles', methods=['GET'])
def get_vehicles():
    """Get list of parked vehicles"""
    vehicles = parking_lot.get_parked_vehicles()
    return jsonify({
        'parked_vehicles': vehicles,
        'count': len(vehicles)
    })

@app.route('/api/history', methods=['GET'])
def get_history():
    """Get history of all entries and exits"""
    return jsonify({
        'history': parking_lot.get_history()
    })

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
