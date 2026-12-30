import os
from motor.motor_asyncio import AsyncIOMotorClient
from dotenv import load_dotenv
from pymongo import ASCENDING, DESCENDING
from bson import ObjectId
import re

# Load environment variables
load_dotenv()

# In-memory database fallback (when MongoDB is unavailable)
class InMemoryQuery:
    """Handles query operations with chaining support"""
    def __init__(self, collection: 'InMemoryCollection', query: dict):
        self.collection = collection
        self.query = query if query else {}
        self.skip_count = 0
        self.limit_count = None
    
    def skip(self, count: int):
        """Skip documents"""
        self.skip_count = count
        return self
    
    def limit(self, count: int):
        """Limit documents"""
        self.limit_count = count
        return self
    
    async def to_list(self, length: int = None):
        """Convert to list"""
        results = []
        skip_idx = 0
        limit_idx = 0
        
        for doc_id, doc in self.collection.data.items():
            if self.collection._matches_query(doc, self.query):
                if skip_idx >= self.skip_count:
                    doc_copy = doc.copy()
                    doc_copy["_id"] = doc_id
                    results.append(doc_copy)
                    limit_idx += 1
                    if self.limit_count and limit_idx >= self.limit_count:
                        break
                    if length and limit_idx >= length:
                        break
                skip_idx += 1
        
        return results

class InMemoryCollection:
    """Mimics MongoDB collection interface for in-memory storage"""
    def __init__(self, name: str):
        self.name = name
        self.data = {}  # ObjectId -> document
        self.counter = 1
    
    async def find_one(self, query: dict = None):
        """Find one document matching the query"""
        if query is None:
            return None
        
        for doc_id, doc in self.data.items():
            if self._matches_query(doc, query):
                doc["_id"] = doc_id
                return doc
        return None
    
    def find(self, query: dict = None):
        """Find documents matching the query (returns chainable query object)"""
        if query is None:
            query = {}
        return InMemoryQuery(self, query)
    
    async def insert_one(self, document: dict):
        """Insert a document"""
        doc_id = ObjectId()
        self.data[doc_id] = document.copy()
        
        class InsertResult:
            inserted_id = doc_id
        
        return InsertResult()
    
    async def update_one(self, query: dict, update: dict):
        """Update a document"""
        for doc_id, doc in self.data.items():
            if self._matches_query(doc, query):
                if "$set" in update:
                    doc.update(update["$set"])
                else:
                    doc.update(update)
                
                class UpdateResult:
                    modified_count = 1
                
                return UpdateResult()
        
        class UpdateResult:
            modified_count = 0
        
        return UpdateResult()
    
    async def delete_one(self, query: dict):
        """Delete a document (soft delete - mark as inactive)"""
        for doc_id, doc in self.data.items():
            if self._matches_query(doc, query):
                # Soft delete: mark as inactive
                doc["is_active"] = False
                
                class DeleteResult:
                    deleted_count = 1
                
                return DeleteResult()
        
        class DeleteResult:
            deleted_count = 0
        
        return DeleteResult()
    
    async def count_documents(self, query: dict = None):
        """Count documents matching the query"""
        if query is None:
            return len([d for d in self.data.values() if d.get("is_active", True)])
        
        count = 0
        for doc in self.data.values():
            if self._matches_query(doc, query) and doc.get("is_active", True):
                count += 1
        return count
    
    def _matches_query(self, doc: dict, query: dict) -> bool:
        """Check if document matches MongoDB query"""
        for key, value in query.items():
            if isinstance(value, dict):
                # Handle query operators like $regex
                if "$regex" in value:
                    if key not in doc:
                        return False
                    pattern = value["$regex"]
                    flags = value.get("$options", "")
                    regex_flags = re.IGNORECASE if "i" in flags else 0
                    if not re.search(pattern, str(doc[key]), regex_flags):
                        return False
            else:
                # Direct equality match
                if key not in doc or doc[key] != value:
                    return False
        return True

class InMemoryDatabase:
    """In-memory database fallback"""
    def __init__(self):
        self.collections = {}
    
    def __getitem__(self, name: str):
        """Get or create a collection"""
        if name not in self.collections:
            self.collections[name] = InMemoryCollection(name)
        return self.collections[name]
    
    async def list_collection_names(self):
        """List all collection names"""
        return list(self.collections.keys())

# Try to connect to MongoDB
MONGO_URL = os.getenv("MONGO_URL")
client = None
database = None

if not MONGO_URL:
    print("⚠ MONGO_URL not found - using in-memory database")
    database = InMemoryDatabase()
else:
    try:
        # Increased timeouts: DNS (15s) + Server selection (15s) for Atlas connections
        client = AsyncIOMotorClient(
            MONGO_URL,
            connectTimeoutMS=15000,
            serverSelectionTimeoutMS=15000,
            socketTimeoutMS=15000
        )
        database = client.get_default_database()
        print("✅ MongoDB connected successfully")
    except Exception as e:
        print(f"⚠ MongoDB connection failed - using in-memory database: {e}")
        database = InMemoryDatabase()
        client = None

# Initialize collections (access will create them in in-memory mode)
if database is not None:
    predictions_collection = database["emotion_predictions"]
    users_collection = database["users"]
    doctors_collection = database["doctors"]
    patients_collection = database["patients"]
    sessions_collection = database["sessions"]
    user_state_collection = database["user_state"]
    scheduled_sessions_collection = database["scheduled_sessions"]
else:
    predictions_collection = None
    users_collection = None
    doctors_collection = None
    patients_collection = None
    sessions_collection = None
    user_state_collection = None
    scheduled_sessions_collection = None


# -----------------------
# Collection Initialization
# -----------------------
async def init_collections():
    """
    Initialize all collections
    Works with both MongoDB and in-memory database
    """
    try:
        # For in-memory database, just create references to collections
        if isinstance(database, InMemoryDatabase):
            # Access collections to create them in in-memory mode
            _ = await database.list_collection_names()
            print("✅ In-memory collections initialized")
            return True
        
        # For MongoDB, set up indexes
        existing_collections = await database.list_collection_names()
        
        # Create doctors collection with indexes
        if "doctors" not in existing_collections:
            await database.create_collection("doctors")
            await doctors_collection.create_index("email", unique=True)
            await doctors_collection.create_index("license_number", unique=True)
            await doctors_collection.create_index("is_active")
            print("✓ Created 'doctors' collection")
        
        # Create patients collection with indexes
        if "patients" not in existing_collections:
            await database.create_collection("patients")
            await patients_collection.create_index("email", unique=True)
            await patients_collection.create_index("is_active")
            print("✓ Created 'patients' collection")
        
        # Create sessions collection with indexes
        if "sessions" not in existing_collections:
            await database.create_collection("sessions")
            await sessions_collection.create_index("doctor_id")
            await sessions_collection.create_index("patient_id")
            await sessions_collection.create_index("status")
            await sessions_collection.create_index("session_date")
            await sessions_collection.create_index("is_active")
            print("✓ Created 'sessions' collection")
        
        # Create user_state collection with indexes
        if "user_state" not in existing_collections:
            await database.create_collection("user_state")
            await user_state_collection.create_index("user_id")
            await user_state_collection.create_index("session_id")
            await user_state_collection.create_index("timestamp")
            print("✓ Created 'user_state' collection")
        
        # Create scheduled_sessions collection with indexes
        if "scheduled_sessions" not in existing_collections:
            await database.create_collection("scheduled_sessions")
            await scheduled_sessions_collection.create_index("doctor_id")
            await scheduled_sessions_collection.create_index("patient_id")
            await scheduled_sessions_collection.create_index("status")
            await scheduled_sessions_collection.create_index("session_date")
            print("✓ Created 'scheduled_sessions' collection")
        
        # Create predictions collection with indexes
        if "emotion_predictions" not in existing_collections:
            await database.create_collection("emotion_predictions")
            await predictions_collection.create_index("session_id")
            await predictions_collection.create_index("user_id")
            await predictions_collection.create_index("timestamp")
            print("✓ Created 'emotion_predictions' collection")
        
        # Create users collection with indexes
        if "users" not in existing_collections:
            await database.create_collection("users")
            await users_collection.create_index("email", unique=True)
            await users_collection.create_index("is_active")
            print("✓ Created 'users' collection")
        
        print("\n✅ All collections initialized successfully!")
        return True
        
    except Exception as e:
        print(f"❌ Error initializing collections: {str(e)}")
        return False

