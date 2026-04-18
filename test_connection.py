import asyncio
import logging
from pymongo import MongoClient
from pymongo.errors import ServerSelectionTimeoutError

logging.basicConfig(level=logging.INFO)

# Connection string from environment or placeholder
import os
uri = os.getenv('MONGODB_URI', 'mongodb://localhost:27017')

print("=" * 60)
print("MongoDB Atlas Connection Test")
print("=" * 60)
print(f"URI: {uri[:60]}...")
print()

try:
    print("Step 1: Creating MongoDB client...")
    client = MongoClient(
        uri,
        serverSelectionTimeoutMS=180000,
        connectTimeoutMS=180000,
        socketTimeoutMS=180000
    )
    
    print("Step 2: Attempting to ping server...")
    result = client.admin.command('ping', timeoutMS=60000)
    
    print("\n" + "=" * 60)
    print("✓ SUCCESS - Connection Established!")
    print("=" * 60)
    print(f"Ping Result: {result}")
    
    # Get database info
    db = client['shopping_db']
    print(f"\nDatabase: {db.name}")
    print(f"Available Collections: {db.list_collection_names()}")
    
    client.close()
    print("\nConnection closed successfully.")
    
except ServerSelectionTimeoutError as e:
    print("\n" + "=" * 60)
    print("✗ FAILED - Server Selection Timeout")
    print("=" * 60)
    print("This could be due to:")
    print("  1. Network/Firewall blocking MongoDB Atlas")
    print("  2. Invalid credentials")
    print("  3. Connection string format issue")
    print("\nError Details:")
    print(str(e)[:500])
    
except Exception as e:
    print("\n" + "=" * 60)
    print(f"✗ FAILED - {type(e).__name__}")
    print("=" * 60)
    print(f"Error: {str(e)[:500]}")
