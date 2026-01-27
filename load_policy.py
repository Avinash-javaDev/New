# Load policy data into vectorstore
from app.vectorstore import get_index, add_document

# Read policy from file
with open("data/policy.txt", "r", encoding="utf-8") as f:
    policy_text = f.read()

# Add to vectorstore (in-memory)
add_document(
    text=policy_text,
    metadata={
        "doc_id": "policy_1",
        "type": "policy",
        "org_id": "org_default"
    }
)

print("✅ Policy loaded into chatbot!")
print("\nPolicy Content:")
print(policy_text)
print("\n" + "="*50)
print("When users ask questions like:")
print('- "What is your refund policy?"')
print('- "Can I get a refund?"')
print('- "How long do I have to return?"')
print("\nThe chatbot will search this policy and respond!")
