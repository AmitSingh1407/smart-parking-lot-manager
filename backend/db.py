from pymongo import MongoClient
from pymongo.errors import ConnectionFailure, ServerSelectionTimeoutError
from dotenv import load_dotenv
from datetime import datetime
import os

# Load environment variables
load_dotenv()

# MongoDB connection settings
MONGO_URI = os.getenv('MONGO_URI', 'mongodb://localhost:27017/')
DATABASE_NAME = os.getenv('DATABASE_NAME', 'smart_parking')
TIMEOUT = 5000  # milliseconds

# Global database connection
db = None
client = None


def connect_to_mongodb():
    """
    Connect to MongoDB and initialize the database
    """
    global db, client
    
    try:
        # Create MongoDB client
        client = MongoClient(
            MONGO_URI,
            serverSelectionTimeoutMS=TIMEOUT,
            connectTimeoutMS=TIMEOUT,
            retryWrites=True
        )
        
        # Verify connection
        client.admin.command('ping')
        
        # Get database
        db = client[DATABASE_NAME]
        
        # Initialize collections
        initialize_collections()
        
        print("\n" + "="*60)
        print("[+] Connected to MongoDB successfully")
        print(f"  Database: {DATABASE_NAME}")
        print(f"  URI: {MONGO_URI}")
        print("="*60 + "\n")
        
        return db
        
    except (ConnectionFailure, ServerSelectionTimeoutError) as e:
        print("\n" + "="*60)
        print("[!] MongoDB Connection Error")
        print(f"  {str(e)}")
        print("  Make sure MongoDB is running on", MONGO_URI)
        print("="*60 + "\n")
        raise


def initialize_collections():
    """
    Create collections if they don't exist and set up indexes
    """
    global db
    
    if db is None:
        raise RuntimeError("Database not connected. Call connect_to_mongodb() first.")
    
    # Create collections if they don't exist
    if 'vehicles' not in db.list_collection_names():
        db.create_collection('vehicles')
        db['vehicles'].create_index('vehicle_number', unique=True)
    
    if 'parking_history' not in db.list_collection_names():
        db.create_collection('parking_history')
        db['parking_history'].create_index('vehicle_number')
        db['parking_history'].create_index('timestamp')
    
    if 'parking_lot' not in db.list_collection_names():
        db.create_collection('parking_lot')


def get_database():
    """
    Get the database connection. Initialize if not already connected.
    """
    global db
    
    if db is None:
        connect_to_mongodb()
    
    return db


def close_connection():
    """
    Close the MongoDB connection
    """
    global client
    
    if client is not None:
        client.close()
        print("[+] MongoDB connection closed")


# Vehicle operations
def add_vehicle(vehicle_number, status='parked'):
    """
    Add a vehicle to the database
    """
    db = get_database()
    vehicles = db['vehicles']
    
    vehicle_doc = {
        'vehicle_number': vehicle_number.upper().strip(),
        'status': status,
        'entry_time': datetime.now(),
        'exit_time': None,
        'duration': None
    }
    
    result = vehicles.insert_one(vehicle_doc)
    return result.inserted_id


def remove_vehicle(vehicle_number):
    """
    Remove a vehicle from the parking lot
    """
    db = get_database()
    vehicles = db['vehicles']
    
    exit_time = datetime.now()
    
    # Get entry time to calculate duration
    vehicle = vehicles.find_one({'vehicle_number': vehicle_number.upper().strip()})
    
    if vehicle:
        entry_time = vehicle.get('entry_time')
        if entry_time:
            duration = (exit_time - entry_time).total_seconds() / 60  # in minutes
            
            # Update vehicle document
            vehicles.update_one(
                {'vehicle_number': vehicle_number.upper().strip()},
                {
                    '$set': {
                        'status': 'exited',
                        'exit_time': exit_time,
                        'duration': duration
                    }
                }
            )
            
            return duration
    
    return None


def get_vehicle(vehicle_number):
    """
    Get vehicle information from the database
    """
    db = get_database()
    vehicles = db['vehicles']
    
    return vehicles.find_one({'vehicle_number': vehicle_number.upper().strip()})


def get_all_parked_vehicles():
    """
    Get all currently parked vehicles
    """
    db = get_database()
    vehicles = db['vehicles']
    
    return list(vehicles.find({'status': 'parked'}))


def log_parking_action(vehicle_number, action, timestamp=None):
    """
    Log parking actions to history
    """
    db = get_database()
    history = db['parking_history']
    
    history_doc = {
        'vehicle_number': vehicle_number.upper().strip(),
        'action': action,
        'timestamp': timestamp or datetime.now()
    }
    
    result = history.insert_one(history_doc)
    return result.inserted_id


def get_parking_history(vehicle_number=None):
    """
    Get parking history. If vehicle_number is provided, get history for that vehicle.
    """
    db = get_database()
    history = db['parking_history']
    
    if vehicle_number:
        return list(history.find({'vehicle_number': vehicle_number.upper().strip()}))
    
    return list(history.find())


def update_lot_capacity(capacity):
    """
    Update parking lot capacity
    """
    db = get_database()
    lot = db['parking_lot']
    
    lot.update_one(
        {'_id': 'capacity'},
        {'$set': {'capacity': capacity}},
        upsert=True
    )


def get_lot_capacity():
    """
    Get parking lot capacity
    """
    db = get_database()
    lot = db['parking_lot']
    
    capacity_doc = lot.find_one({'_id': 'capacity'})
    return capacity_doc['capacity'] if capacity_doc else 10


def get_parking_stats():
    """
    Get parking lot statistics
    """
    db = get_database()
    vehicles = db['vehicles']
    
    total = vehicles.count_documents({})
    parked = vehicles.count_documents({'status': 'parked'})
    exited = vehicles.count_documents({'status': 'exited'})
    
    return {
        'total_vehicles': total,
        'currently_parked': parked,
        'total_exited': exited,
        'capacity': get_lot_capacity(),
        'available_spaces': max(0, get_lot_capacity() - parked)
    }
