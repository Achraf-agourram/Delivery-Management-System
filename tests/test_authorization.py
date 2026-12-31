import pytest

from app.modules.auth.enums import UserRole
from app.modules.parcels.enums import ParcelStatus


@pytest.mark.parametrize(
    "endpoint",
    [
        "/api/v1/clients",
        "/api/v1/recipients",
        "/api/v1/couriers",
        "/api/v1/zones",
        "/api/v1/parcels",
        "/api/v1/tracking/unknown"
    ]
)
def test_business_endpoints_require_authentication(
    api_client,
    endpoint
):

    response = api_client.get(endpoint)

    assert response.status_code == 401


def test_client_cannot_manage_clients(
    api_client,
    make_user,
    auth_headers
):

    client = make_user(UserRole.CLIENT_EXPEDITEUR)

    response = api_client.get(
        "/api/v1/clients",
        headers=auth_headers(client)
    )

    assert response.status_code == 403


def test_manager_can_manage_clients(
    api_client,
    make_user,
    auth_headers
):

    manager = make_user(UserRole.GESTIONNAIRE)

    response = api_client.get(
        "/api/v1/clients",
        headers=auth_headers(manager)
    )

    assert response.status_code == 200


def test_client_can_access_own_parcel(
    api_client,
    make_user,
    make_parcel,
    auth_headers
):

    sender = make_user(UserRole.CLIENT_EXPEDITEUR)

    parcel = make_parcel(sender=sender)

    response = api_client.get(
        f"/api/v1/parcels/{parcel.id}",
        headers=auth_headers(sender)
    )

    assert response.status_code == 200
    assert response.json()["id"] == parcel.id


def test_client_cannot_access_another_client_parcel(
    api_client,
    make_user,
    make_parcel,
    auth_headers
):

    sender1 = make_user(UserRole.CLIENT_EXPEDITEUR)
    sender2 = make_user(UserRole.CLIENT_EXPEDITEUR)

    parcel = make_parcel(sender=sender2)

    response = api_client.get(
        f"/api/v1/parcels/{parcel.id}",
        headers=auth_headers(sender1)
    )

    assert response.status_code == 403


def test_client_only_sees_own_parcels(
    api_client,
    make_user,
    make_parcel,
    auth_headers
):

    sender1 = make_user(UserRole.CLIENT_EXPEDITEUR)
    sender2 = make_user(UserRole.CLIENT_EXPEDITEUR)

    parcel1 = make_parcel(sender=sender1)
    parcel2 = make_parcel(sender=sender2)

    response = api_client.get(
        "/api/v1/parcels",
        headers=auth_headers(sender1)
    )

    assert response.status_code == 200

    data = response.json()

    returned_ids = [
        item["id"] for item in data["items"]
    ]

    assert parcel1.id in returned_ids
    assert parcel2.id not in returned_ids
    assert data["total"] == 1


def test_courier_can_access_assigned_parcel(
    api_client,
    make_user,
    make_parcel,
    auth_headers
):

    courier = make_user(UserRole.LIVREUR)

    parcel = make_parcel(courier=courier)

    response = api_client.get(
        f"/api/v1/parcels/{parcel.id}",
        headers=auth_headers(courier)
    )

    assert response.status_code == 200


def test_courier_cannot_access_another_courier_parcel(
    api_client,
    make_user,
    make_parcel,
    auth_headers
):

    courier1 = make_user(UserRole.LIVREUR)
    courier2 = make_user(UserRole.LIVREUR)

    parcel = make_parcel(courier=courier1)

    response = api_client.get(
        f"/api/v1/parcels/{parcel.id}",
        headers=auth_headers(courier2)
    )

    assert response.status_code == 403


def test_assigned_courier_can_update_parcel_status(
    api_client,
    make_user,
    make_parcel,
    auth_headers
):

    courier = make_user(UserRole.LIVREUR)
    parcel = make_parcel(courier=courier)

    response = api_client.patch(
        f"/api/v1/parcels/{parcel.id}/status",
        headers=auth_headers(courier),
        json={
            "status": ParcelStatus.OUT_FOR_DELIVERY.value,
            "comment": "Parcel is being delivered"
        }
    )

    assert response.status_code == 200
    assert response.json()["status"] == "out_for_delivery"


def test_courier_cannot_update_another_courier_parcel(
    api_client,
    make_user,
    make_parcel,
    auth_headers
):

    courier1 = make_user(UserRole.LIVREUR)
    courier2 = make_user(UserRole.LIVREUR)

    parcel = make_parcel(courier=courier1)

    response = api_client.patch(
        f"/api/v1/parcels/{parcel.id}/status",
        headers=auth_headers(courier2),
        json={
            "status": ParcelStatus.OUT_FOR_DELIVERY.value,
            "comment": "Unauthorized update"
        }
    )

    assert response.status_code == 403


def test_manager_can_access_all_parcels(
    api_client,
    make_user,
    make_parcel,
    auth_headers
):

    sender1 = make_user(UserRole.CLIENT_EXPEDITEUR)
    sender2 = make_user(UserRole.CLIENT_EXPEDITEUR)

    parcel1 = make_parcel(sender=sender1)
    parcel2 = make_parcel(sender=sender2)

    manager = make_user(UserRole.GESTIONNAIRE)

    response = api_client.get(
        "/api/v1/parcels",
        headers=auth_headers(manager)
    )

    assert response.status_code == 200

    data = response.json()

    assert data["total"] == 2

    returned_ids = [
        item["id"] for item in data["items"]
    ]

    assert parcel1.id in returned_ids
    assert parcel2.id in returned_ids