from app.db import clients_collection

clients_collection.insert_one({
    "org_id": "org_123",
    "name": "Rajeeva",
    "email": "rajeeva@example.com",
    "phone": "+919876543210",
    "company": "Test Corp",
    "role": "Primary Contact"
})
