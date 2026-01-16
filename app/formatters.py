def format_client(client):
    return (
        f"Client Name: {client.get('name')}\n"
        f"Company: {client.get('company')}\n"
        f"Role: {client.get('role')}\n"
        f"Email: {client.get('email')}\n"
        f"Phone: {client.get('phone')}"
    )
