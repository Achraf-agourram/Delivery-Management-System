import os

os.environ["DATABASE_URL"] = "sqlite+pysqlite:///:memory:"
os.environ["JWT_SECRET_KEY"] = "test-secret-key-for-delivery-management"
os.environ["JWT_ALGORITHM"] = "HS256"
os.environ["ACCESS_TOKEN_EXPIRE_MINUTES"] = "15"

import uuid

import pytest

from fastapi.testclient import TestClient
from sqlalchemy import create_engine, event
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.db.base import Base
from app.db.session import get_db
from app.db.models import *

from app.main import app

from app.core.security import (
    create_access_token,
    hash_password
)

from app.modules.auth.enums import UserRole
from app.modules.auth.models import User
from app.modules.clients.models import Client
from app.modules.couriers.models import Courier
from app.modules.recipients.models import Recipient
from app.modules.zones.models import Zone
from app.modules.parcels.models import Parcel
from app.modules.parcels.enums import ParcelStatus, ParcelPriority
from app.modules.tracking.models import TrackingEvent


@pytest.fixture
def test_session_factory():

    engine = create_engine(
        "sqlite+pysqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool
    )

    @event.listens_for(engine, "connect")
    def enable_foreign_keys(connection, record):
        cursor = connection.cursor()
        cursor.execute("PRAGMA foreign_keys=ON")
        cursor.close()

    Base.metadata.create_all(bind=engine)

    TestingSessionLocal = sessionmaker(
        bind=engine,
        autoflush=False,
        autocommit=False,
        expire_on_commit=False
    )

    yield TestingSessionLocal

    Base.metadata.drop_all(bind=engine)
    engine.dispose()


@pytest.fixture
def db(test_session_factory):

    session = test_session_factory()

    try:
        yield session
    finally:
        session.close()


@pytest.fixture
def api_client(test_session_factory):

    def override_get_db():
        db = test_session_factory()

        try:
            yield db
        finally:
            db.close()

    previous_overrides = app.dependency_overrides.copy()

    app.dependency_overrides[get_db] = override_get_db

    try:
        with TestClient(app) as client:
            yield client
    finally:
        app.dependency_overrides.clear()
        app.dependency_overrides.update(previous_overrides)


@pytest.fixture
def make_zone(db):

    def factory():

        zone = Zone(
            name=f"Zone-{uuid.uuid4().hex[:6]}",
            postal_code="20000"
        )

        db.add(zone)
        db.flush()

        return zone

    return factory


@pytest.fixture
def make_user(db, make_zone):

    def factory(
        role: UserRole,
        email: str | None = None,
        password: str = "Password123!",
        zone: Zone | None = None,
        is_active: bool = True
    ):

        user = User(
            email=email or f"{uuid.uuid4().hex}@example.com",
            hashed_password=hash_password(password),
            role=role,
            is_active=is_active
        )

        db.add(user)
        db.flush()

        if role == UserRole.CLIENT_EXPEDITEUR:

            client_profile = Client(
                first_name="Test",
                last_name="Client",
                email=user.email,
                phone="0600000000",
                address="Casablanca, Morocco",
                user_id=user.id
            )

            db.add(client_profile)

        elif role == UserRole.LIVREUR:

            courier_zone = zone or make_zone()

            courier_profile = Courier(
                first_name="Test",
                last_name="Courier",
                phone="0611111111",
                vehicle="Motorcycle",
                zone_id=courier_zone.id,
                user_id=user.id
            )

            db.add(courier_profile)

        db.commit()
        db.refresh(user)

        return user

    return factory


@pytest.fixture
def make_parcel(db, make_user, make_zone):

    def factory(
        sender: User | None = None,
        courier: User | None = None,
        zone: Zone | None = None,
        parcel_status: ParcelStatus = ParcelStatus.IN_TRANSIT
    ):

        if sender is None:
            sender = make_user(
                UserRole.CLIENT_EXPEDITEUR
            )

        if courier is not None:
            courier_zone_id = courier.courier.zone_id

            if zone is None:
                zone = db.get(Zone, courier_zone_id)

        if zone is None:
            zone = make_zone()

        recipient = Recipient(
            first_name="Test",
            last_name="Recipient",
            email=f"{uuid.uuid4().hex}@example.com",
            phone="0622222222",
            address="Rabat, Morocco"
        )

        db.add(recipient)
        db.flush()

        parcel = Parcel(
            tracking_number=f"DLV-{uuid.uuid4().hex[:12].upper()}",
            description="Test parcel",
            weight=1.25,
            status=parcel_status,
            priority=ParcelPriority.MEDIUM,
            destination_city="Casablanca",
            sender_id=sender.client.id,
            recipient_id=recipient.id,
            courier_id=courier.courier.id if courier else None,
            zone_id=zone.id
        )

        db.add(parcel)
        db.flush()

        event = TrackingEvent(
            parcel_id=parcel.id,
            status=parcel_status,
            comment="Initial test tracking event"
        )

        db.add(event)
        db.commit()
        db.refresh(parcel)

        return parcel

    return factory


@pytest.fixture
def auth_headers():

    def factory(user: User):

        token = create_access_token(
            user_id=user.id,
            role=user.role
        )

        return {
            "Authorization": f"Bearer {token}"
        }

    return factory