"""
Pytest configuration and fixtures
"""

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.main import app
from app.core.database import Base, get_db
from app.core.security import create_access_token
from app.models.user import User, UserRole
from app.models.organization import Organization
from app.models.associations import UserOrganization, OrganizationRole

# Test database URL (in-memory SQLite)
SQLALCHEMY_DATABASE_URL = "sqlite:///:memory:"

engine = create_engine(
    SQLALCHEMY_DATABASE_URL,
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,
)
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


@pytest.fixture(scope="function")
def db():
    """Create a fresh database for each test"""
    Base.metadata.create_all(bind=engine)
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()
        Base.metadata.drop_all(bind=engine)


@pytest.fixture(scope="function")
def client(db):
    """Create a test client with database override"""
    def override_get_db():
        try:
            yield db
        finally:
            pass
    
    app.dependency_overrides[get_db] = override_get_db
    with TestClient(app) as test_client:
        yield test_client
    app.dependency_overrides.clear()


@pytest.fixture
def test_user(db):
    """Create a test user"""
    user = User(
        email="test@example.com",
        password_hash="$2b$12$k5yQWl8YHirwzk73ew2Hm.KhDjhNADRBMWS6HEhJG57Yf910iuNem",  # "password"
        first_name="Test",
        last_name="User",
        role=UserRole.MEMBER,
        is_active=True,
        is_email_verified=True
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    return user


@pytest.fixture
def test_admin(db):
    """Create a test admin user"""
    admin = User(
        email="admin@example.com",
        password_hash="$2b$12$k5yQWl8YHirwzk73ew2Hm.KhDjhNADRBMWS6HEhJG57Yf910iuNem",  # "password"
        first_name="Admin",
        last_name="User",
        role=UserRole.ADMIN,
        is_active=True,
        is_email_verified=True
    )
    db.add(admin)
    db.commit()
    db.refresh(admin)
    return admin


@pytest.fixture
def test_super_admin(db):
    """Create a test super admin user"""
    super_admin = User(
        email="superadmin@example.com",
        password_hash="$2b$12$k5yQWl8YHirwzk73ew2Hm.KhDjhNADRBMWS6HEhJG57Yf910iuNem",  # "password"
        first_name="Super",
        last_name="Admin",
        role=UserRole.SUPER_ADMIN,
        is_active=True,
        is_email_verified=True
    )
    db.add(super_admin)
    db.commit()
    db.refresh(super_admin)
    return super_admin


@pytest.fixture
def test_organization(db, test_user, test_admin):
    """Create a test organization with members"""
    org = Organization(
        name="Test Organization",
        created_by_user_id=test_admin.id,
        is_active=True
    )
    db.add(org)
    db.commit()
    db.refresh(org)
    
    # Add test_admin as owner
    admin_membership = UserOrganization(
        user_id=test_admin.id,
        organization_id=org.id,
        role=OrganizationRole.OWNER,
        is_active=True
    )
    db.add(admin_membership)
    
    # Add test_user as admin member
    user_membership = UserOrganization(
        user_id=test_user.id,
        organization_id=org.id,
        role=OrganizationRole.ADMIN,
        is_active=True
    )
    db.add(user_membership)
    
    db.commit()
    return org


@pytest.fixture
def auth_headers(test_user):
    """Generate authentication headers for test user"""
    token = create_access_token(data={"sub": test_user.email})
    return {"Authorization": f"Bearer {token}"}


@pytest.fixture
def admin_headers(test_admin):
    """Generate authentication headers for admin user"""
    token = create_access_token(data={"sub": test_admin.email})
    return {"Authorization": f"Bearer {token}"}


@pytest.fixture
def super_admin_headers(test_super_admin):
    """Generate authentication headers for super admin user"""
    token = create_access_token(data={"sub": test_super_admin.email})
    return {"Authorization": f"Bearer {token}"}
