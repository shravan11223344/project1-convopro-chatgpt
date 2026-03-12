import uuid
from datetime import datetime, timezone
from typing import Optional, Dict, Any

from pymongo import DESCENDING, ReturnDocument
from pymongo.collection import Collection
from pymongo import ReturnDocument, DESCENDING # <-- add this import

from db.mongo import get_collection

# Get the MongoDB collection once
conversations: Collection = get_collection("conversations")

# Create index on last_interacted (DESC) for quick recency sorting
conversations.create_index([("last_interacted", DESCENDING)])


# ---- helpers ----
def new_utc() -> datetime:
    """Return current UTC timestamp as a timezone-aware datetime."""
    return datetime.now(timezone.utc)


def create_new_conversation_id() -> str:
    """Create a new unique conversation id (UUID4 as string)."""
    return str(uuid.uuid4())


# ---- core services ----
def create_new_conversation(
        title: Optional[str] = None,
        role: Optional[str] = None,
        content: Optional[str] = None,
) -> str:
    """
    Create a new conversation document.
    If role and content are provided, seed the first message.
    Returns the created conversation id.
    """
    conv_id = create_new_conversation_id()
    ts = new_utc()

    doc: Dict[str, Any] = {
        "_id": conv_id,
        "title": title or "Untitled Conversation",
        "messages": [],
        "last_interacted": ts,
    }

    if role and content:
        doc["messages"].append({"role": role, "content": content, "ts": ts})

    conversations.insert_one(doc)
    return conv_id


def add_message(conv_id: str, role: str, content: str) -> bool:
    """
    Append a message to an existing conversation and update last_interacted.
    Returns True if the conversation existed and was updated.
    """
    ts = new_utc()
    res = conversations.update_one(
        {"_id": conv_id},
        {
            "$push": {"messages": {"role": role, "content": content, "ts": ts}},
            "$set": {"last_interacted": ts},
        },
    )
    return res.matched_count == 1


def get_conversation(conv_id: str) -> Optional[Dict[str, Any]]:
    """
    Fetch a conversation by id and update its last_interacted timestamp.
    Returns the updated document or None if not found.
    """
    ts = new_utc()
    doc = conversations.find_one_and_update(
        {"_id": conv_id},
        {"$set": {"last_interacted": ts}},
        return_document=ReturnDocument.AFTER,  # <-- correct usage
    )
    return doc


def get_all_conversations() -> Dict[str, str]:
    """
    Return all conversations as a mapping of id -> title,
    sorted by last_interacted (desc).
    """
    cursor = conversations.find({}, {"title": 1}).sort("last_interacted", DESCENDING)
    return {doc["_id"]: doc.get("title", "") for doc in cursor}