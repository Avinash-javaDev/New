from app.db import clients_collection

def get_client_by_name(org_id, name):
    return clients_collection.find_one(
        {
            "org_id": org_id,
            "name": {"$regex": f"^{name}$", "$options": "i"}
        },
        {"_id": 0}
    )
