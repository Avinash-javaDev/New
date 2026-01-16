from app.ingest import ingest_file

ingest_file(
    path="data/policy.txt",
    metadata={
        "org_id": "org_123",
        "doc_id": "policy_v1",
        "source": "test"
    }
)
