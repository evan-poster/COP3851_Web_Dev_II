from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List
import uuid
import os
from dotenv import load_dotenv

load_dotenv()

app = FastAPI(title="Items API", description="Simple API for managing items")

HOST_PORT = int(os.getenv("HOST_PORT", "8000"))
CLIENT_PORT = int(os.getenv("CLIENT_PORT", "3000"))

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=[f"http://127.0.0.1:{CLIENT_PORT}", f"http://localhost:{CLIENT_PORT}"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Pydantic models
class ItemCreate(BaseModel):
    name: str

class Item(BaseModel):
    id: str
    name: str

# In-memory storage
items: List[Item] = [
    Item(id="1", name="Apple"),
    Item(id="2", name="Banana"),
    Item(id="3", name="Orange")
]

@app.get("/")
async def root():
    return {"message": "Items API is running"}

@app.get("/items", response_model=List[Item])
async def get_items():
    """Get all items"""
    return items

@app.post("/items", response_model=Item)
async def create_item(item: ItemCreate):
    """Create a new item"""
    if not item.name.strip():
        raise HTTPException(status_code=400, detail="Item name cannot be empty")
    
    new_item = Item(
        id=str(uuid.uuid4()),
        name=item.name.strip()
    )
    items.append(new_item)
    return new_item

@app.delete("/items/{item_id}", response_model=dict)
async def delete_item(item_id: str):
    """Delete an item by ID (bonus feature)"""
    global items
    items = [item for item in items if item.id != item_id]
    return {"message": "Item deleted successfully"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="127.0.0.1", port=HOST_PORT)
