SENSITIVE_FIELDS = {"email", "phone", "address"}

def is_sensitive(field):
    return field.lower() in SENSITIVE_FIELDS
