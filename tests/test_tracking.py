from app.modules.auth.enums import UserRole


def test_public_tracking_does_not_require_authentication(
    api_client,
    make_user,
    make_parcel
):

    sender = make_user(UserRole.CLIENT_EXPEDITEUR)

    parcel = make_parcel(sender=sender)

    response = api_client.get(
        f"/api/v1/public/colis/{parcel.id}/statut"
    )

    assert response.status_code == 200


def test_public_tracking_returns_only_allowed_fields(
    api_client,
    make_user,
    make_parcel
):

    sender = make_user(UserRole.CLIENT_EXPEDITEUR)

    parcel = make_parcel(sender=sender)

    response = api_client.get(
        f"/api/v1/public/colis/{parcel.id}/statut"
    )

    assert response.status_code == 200

    data = response.json()

    assert set(data.keys()) == {
        "status",
        "last_updated_at",
        "destination_city"
    }

    assert data["status"] == parcel.status.value
    assert data["destination_city"] == parcel.destination_city
    assert data["last_updated_at"] is not None


def test_public_tracking_returns_404_for_unknown_parcel(
    api_client
):

    response = api_client.get(
        "/api/v1/public/colis/999999/statut"
    )

    assert response.status_code == 404