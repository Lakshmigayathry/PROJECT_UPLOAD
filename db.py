from pymongo import MongoClient
from pymongo.errors import ServerSelectionTimeoutError

def get_db(uri="mongodb://localhost:27017", db_name="progquiz", timeout_ms=2000):
    """Return a pymongo database object. Falls back with a readable error if connection fails."""
    client = MongoClient(uri, serverSelectionTimeoutMS=timeout_ms)
    try:
        client.server_info()  # trigger connection
    except ServerSelectionTimeoutError as e:
        raise RuntimeError(f"Could not connect to MongoDB at {uri}: {e}")
    return client[db_name]
