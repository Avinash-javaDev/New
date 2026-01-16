CLIENT_KEYWORDS = [
    "client",
    "contact",
    "customer",
    "email",
    "phone",
    "mobile",
    "primary contact",
    "account manager"
]

def is_client_query(query):
    q = query.lower()
    return any(keyword in q for keyword in CLIENT_KEYWORDS)
