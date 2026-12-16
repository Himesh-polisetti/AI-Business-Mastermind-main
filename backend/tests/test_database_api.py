def create_test_user(client):
    response = client.post(
        "/api/v1/users",
        json={"name": "Test User", "email": "test-user@example.com"},
    )
    assert response.status_code == 201
    return response.json()


def test_create_and_get_user(client):
    user = create_test_user(client)

    response = client.get(f"/api/v1/users/{user['user_id']}")

    assert response.status_code == 200
    assert response.json()["email"] == "test-user@example.com"


def test_duplicate_user_email_returns_conflict(client):
    create_test_user(client)

    response = client.post(
        "/api/v1/users",
        json={"name": "Another User", "email": "test-user@example.com"},
    )

    assert response.status_code == 409


def test_conversation_message_and_memory_flow(client):
    user = create_test_user(client)

    conversation_response = client.post(
        "/api/v1/conversations",
        json={"user_id": user["user_id"], "title": "Agriculture business research"},
    )
    assert conversation_response.status_code == 201
    conversation = conversation_response.json()

    message_response = client.post(
        f"/api/v1/conversations/{conversation['conversation_id']}/messages",
        json={
            "role": "user",
            "content": "I have an investment budget of five lakh rupees.",
            "metadata": {"source": "chat"},
        },
    )
    assert message_response.status_code == 201
    assert message_response.json()["metadata"] == {"source": "chat"}

    messages_response = client.get(
        f"/api/v1/conversations/{conversation['conversation_id']}/messages"
    )
    assert messages_response.status_code == 200
    assert len(messages_response.json()) == 1

    memory_response = client.post(
        f"/api/v1/users/{user['user_id']}/memories",
        json={
            "memory_type": "investment_budget",
            "memory_content": "₹5 lakh",
            "source_conversation_id": conversation["conversation_id"],
        },
    )
    assert memory_response.status_code == 201

    memories_response = client.get(f"/api/v1/users/{user['user_id']}/memories")
    assert memories_response.status_code == 200
    assert memories_response.json()[0]["memory_content"] == "₹5 lakh"


def test_conversation_requires_existing_user(client):
    response = client.post(
        "/api/v1/conversations",
        json={
            "user_id": "d5b61b9e-a1f2-44cb-87e9-1d6e7f3a0d90",
            "title": "Missing user conversation",
        },
    )

    assert response.status_code == 404


def test_database_health_uses_configured_session(client):
    response = client.get("/api/v1/database/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok", "database": "connected"}


def test_memory_rejects_conversation_owned_by_another_user(client):
    first_user = create_test_user(client)
    second_user_response = client.post(
        "/api/v1/users",
        json={"name": "Second User", "email": "second@example.com"},
    )
    assert second_user_response.status_code == 201
    second_user = second_user_response.json()

    conversation_response = client.post(
        "/api/v1/conversations",
        json={"user_id": first_user["user_id"], "title": "First user's chat"},
    )
    conversation_id = conversation_response.json()["conversation_id"]

    memory_response = client.post(
        f"/api/v1/users/{second_user['user_id']}/memories",
        json={
            "memory_type": "location",
            "memory_content": "Guntur",
            "source_conversation_id": conversation_id,
        },
    )

    assert memory_response.status_code == 400
