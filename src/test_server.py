from fastapi.testclient import TestClient
from fastapi import HTTPException
from .server import app
from .settings import settings
from .database import get_db
from .users.schemas import UserCreateSchema
from .users.service import create_user, get_user_by_username, delete_user

client = TestClient(app)

superuser_user_data = {
    "username": "admin_test",
    "email": "admin@admin.com",
    "password": "admin",
    "is_superuser": True,
    "is_active": True,
}

normal_user_data = {
    "username": "user_test",
    "email": "user_test@user_test.com",
    "password": "user_test",
    "is_superuser": False,
    "is_active": True,
}


def test_health_check():
    response = client.get("/health-check")
    assert response.status_code == 200
    assert response.json() == {"status": "UP"}


def test_setup():
    db = next(get_db())
    try:
        superuser = create_user(db, UserCreateSchema(**superuser_user_data))
    except HTTPException as e:
        assert e.detail == "username already registered"
        superuser = get_user_by_username(db, superuser_user_data["username"])
    assert superuser.is_superuser
    assert superuser.id
    
    try:
        normal_user = create_user(db, UserCreateSchema(**normal_user_data))
    except HTTPException as e:
        assert e.detail == "username already registered"
        normal_user = get_user_by_username(db, normal_user_data["username"])

    assert not normal_user.is_superuser
    assert normal_user.id
    
def test_signin():
    response = client.post("/accounts/signin", data={
        "username": superuser_user_data["username"],
        "password": superuser_user_data["password"],
    })
    assert response.status_code == 200
    data = response.json()
    assert "access_token" in data
    
    response = client.post("/accounts/signin", data={
        "username": normal_user_data["username"],
        "password": normal_user_data["password"],
    })
    assert response.status_code == 200
    data = response.json()
    assert "access_token" in data


def test_authorized_access_to_users():
    response = client.get("/users")
    assert response.status_code == 403
    
    response = client.post("/accounts/signin", data={
        "username": superuser_user_data["username"],
        "password": superuser_user_data["password"],
    })
    assert response.status_code == 200
    
    access_token = response.json().get("access_token")
    headers = { "Authorization": f"Bearer {access_token}" }
    response = client.get("/users", headers=headers)
    assert response.status_code == 200
    
    dict_data = response.json()
    assert "data" in dict_data
    assert len(dict_data["data"]) > 0
    

def test_unauthorized_access_to_users():
    response = client.get("/users")
    assert response.status_code == 403
    
    response = client.post("/accounts/signin", data={
        "username": normal_user_data["username"],
        "password": normal_user_data["password"],
    })
    assert response.status_code == 200
    
    access_token = response.json().get("access_token")
    headers = { "Authorization": f"Bearer {access_token}" }
    response = client.get("/users", headers=headers)
    assert response.status_code == 403


def test_cleanup():
    db = next(get_db())
    user = get_user_by_username(db, superuser_user_data["username"])
    assert user is not None
    try:
        delete_user(db, user.id)
    except HTTPException:
        pass
    
    user = get_user_by_username(db, normal_user_data["username"])
    assert user is not None
    try:
        delete_user(db, user.id)
    except HTTPException:
        pass