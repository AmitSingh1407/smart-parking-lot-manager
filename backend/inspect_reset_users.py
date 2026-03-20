# Script to inspect and reset users in MongoDB for Smart Parking Lot Manager
from pymongo import MongoClient
from werkzeug.security import check_password_hash

MONGO_URI = 'mongodb://localhost:27017/'
DATABASE_NAME = 'smart_parking'

client = MongoClient(MONGO_URI)
db = client[DATABASE_NAME]
users = db['users']

print('Current users:')
for user in users.find():
    print(f"Username: {user['username']}, Password Hash: {user['password']}")

reset = input('Do you want to delete all users? (y/n): ')
if reset.lower() == 'y':
    users.delete_many({})
    print('All users deleted. You can now sign up again from the app.')
else:
    print('No changes made.')
