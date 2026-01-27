from app.db import clients_collection

# Fetch all clients
print("=" * 50)
print("All Clients in Database:")
print("=" * 50)
all_clients = clients_collection.find({}, {"_id": 0})
for client in all_clients:
    print(client)
    print("-" * 50)

# Fetch client by org_id
print("\n" + "=" * 50)
print("Clients for org_123:")
print("=" * 50)
org_clients = clients_collection.find({"org_id": "org_123"}, {"_id": 0})
for client in org_clients:
    print(client)
    print("-" * 50)

# Fetch client by name
print("\n" + "=" * 50)
print("Client named 'Rajeeva':")
print("=" * 50)
client = clients_collection.find_one({"name": "Rajeeva"}, {"_id": 0})
if client:
    print(client)
else:
    print("Client not found")

# Count total clients
print("\n" + "=" * 50)
print(f"Total clients in database: {clients_collection.count_documents({})}")
print("=" * 50)
