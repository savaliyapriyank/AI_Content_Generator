from admin_schema import (
    AdminRequest, AddCreditRequest, UpdateCreditRequest,
    DeleteUserRequest, UserStatusRequest, AdminAuthRequest,
    UserDetailsRequest, DashboardRequest, LoginRequest,
)
from database import SessionLocal
from models import User , UserRequest , Title , Blog
from security import hash_password , verify_password , create_access_token
from fastapi import APIRouter   

router = APIRouter(
    prefix="/admin",
    tags=["Admin"]
)

@router.post("/create-admin")
def create_admin(request: AdminRequest):

    db = SessionLocal()

    try:

        existing_admin = (
            db.query(User)
            .filter(User.email == request.email)
            .first()
        )

        if existing_admin:
            return {
                "success": False,
                "message": "Admin already exists."
            }

        admin = User(
            email=request.email,
            password=hash_password(request.password),
            role="admin",
            credit=999999
        )

        db.add(admin)
        db.commit()
        db.refresh(admin)

        return {
            "success": True,
            "message": "Admin created successfully."
        }

    finally:
        db.close()  

@router.post("/add-credit")
def add_credit(request: AddCreditRequest):

    db = SessionLocal()

    try:

        admin = (
            db.query(User)
            .filter(User.email == request.admin_email)
            .first()
        )

        if not admin:
            return {
                "success": False,
                "message": "Admin not found."
            }

        if admin.role != "admin":
            return {
                "success": False,
                "message": "Access denied."
            }

        if not verify_password(request.admin_password, admin.password):
            return {
                "success": False,
                "message": "Invalid admin password."
            }

        user = (
            db.query(User)
            .filter(User.email == request.user_email)
            .first()
        )

        if not user:
            return {
                "success": False,
                "message": "User not found."
            }

        user.credit += request.credit

        db.commit()
        db.refresh(user)

        return {
            "success": True,
            "message": "Credit added successfully.",
            "total_credit": user.credit
        }

    finally:
        db.close()

@router.put("/update-credit")       
def update_credit(request: UpdateCreditRequest):

    db = SessionLocal()

    try:

        admin = (
            db.query(User)
            .filter(User.email == request.admin_email)
            .first()
        )

        if not admin:
            return {
                "success": False,
                "message": "Admin not found."
            }

        if admin.role != "admin":
            return {
                "success": False,
                "message": "Access denied."
            }

        if not verify_password(request.admin_password, admin.password):
            return {
                "success": False,
                "message": "Invalid admin password."
            }

        user = (
            db.query(User)
            .filter(User.email == request.user_email)
            .first()
        )

        if not user:
            return {
                "success": False,
                "message": "User not found."
            }

        user.credit = request.credit

        db.commit()
        db.refresh(user)

        return {
            "success": True,
            "message": "User credit updated successfully.",
            "total_credit": user.credit
        }

    finally:
        db.close()

@router.delete("/delete-user")
def delete_user(request: DeleteUserRequest):

    db = SessionLocal()

    try:

        admin = (
            db.query(User)
            .filter(User.email == request.admin_email)
            .first()
        )

        if not admin:
            return {
                "success": False,
                "message": "Admin not found."
            }

        if admin.role != "admin":
            return {
                "success": False,
                "message": "Access denied."
            }

        if not verify_password(request.admin_password, admin.password):
            return {
                "success": False,
                "message": "Invalid admin password."
            }

        user = (
            db.query(User)
            .filter(User.email == request.user_email)
            .first()
        )

        if not user:
            return {
                "success": False,
                "message": "User not found."
            }

        if user.role == "admin":
            return {
                "success": False,
                "message": "Admin accounts cannot be deleted."
            }

        db.delete(user)
        db.commit()

        return {
            "success": True,
            "message": "User deleted successfully."
        }

    finally:
        db.close()

@router.put("/block-user")
def block_user(request: UserStatusRequest):

    db = SessionLocal()

    try:

        admin = (
            db.query(User)
            .filter(User.email == request.admin_email)
            .first()
        )

        if not admin:
            return {
                "success": False,
                "message": "Admin not found."
            }

        if admin.role != "admin":
            return {
                "success": False,
                "message": "Access denied."
            }

        if not verify_password(request.admin_password, admin.password):
            return {
                "success": False,
                "message": "Invalid admin password."
            }

        user = (
            db.query(User)
            .filter(User.email == request.user_email)
            .first()
        )

        if not user:
            return {
                "success": False,
                "message": "User not found."
            }

        if user.role == "admin":
            return {
                "success": False,
                "message": "Admin account cannot be blocked."
            }

        if not user.is_active:
            return {
                "success": False,
                "message": "User is already blocked."
            }

        user.is_active = False

        db.commit()

        return {
            "success": True,
            "message": "User blocked successfully."
        }

    finally:
        db.close()

@router.put("/unblock-user")
def unblock_user(request: UserStatusRequest):

    db = SessionLocal()

    try:

        admin = (
            db.query(User)
            .filter(User.email == request.admin_email)
            .first()
        )

        if not admin:
            return {
                "success": False,
                "message": "Admin not found."
            }

        if admin.role != "admin":
            return {
                "success": False,
                "message": "Access denied."
            }

        if not verify_password(request.admin_password, admin.password):
            return {
                "success": False,
                "message": "Invalid admin password."
            }

        user = (
            db.query(User)
            .filter(User.email == request.user_email)
            .first()
        )

        if not user:
            return {
                "success": False,
                "message": "User not found."
            }

        if user.is_active:
            return {
                "success": False,
                "message": "User is already active."
            }

        user.is_active = True

        db.commit()

        return {
            "success": True,
            "message": "User unblocked successfully."
        }

    finally:
        db.close()

@router.post("/users")
def get_all_users(request: AdminAuthRequest):

    db = SessionLocal()

    try:

        admin = (
            db.query(User)
            .filter(User.email == request.admin_email)
            .first()
        )

        if not admin:
            return {
                "success": False,
                "message": "Admin not found."
            }

        if admin.role != "admin":
            return {
                "success": False,
                "message": "Access denied."
            }

        if not verify_password(request.admin_password, admin.password):
            return {
                "success": False,
                "message": "Invalid admin password."
            }

        users = db.query(User).all()

        user_list = []

        for user in users:

            user_list.append({
                "id": user.id,
                "email": user.email,
                "role": user.role,
                "credit": user.credit,
                "is_active": user.is_active
            })

        return {
            "success": True,
            "total_users": len(user_list),
            "users": user_list
        }

    finally:
        db.close()

@router.post("/user-details")
def get_user_details(request: UserDetailsRequest):

    db = SessionLocal()

    try:

        admin = (
            db.query(User)
            .filter(User.email == request.admin_email)
            .first()
        )

        if not admin:
            return {
                "success": False,
                "message": "Admin not found."
            }

        if admin.role != "admin":
            return {
                "success": False,
                "message": "Access denied."
            }

        if not verify_password(request.admin_password, admin.password):
            return {
                "success": False,
                "message": "Invalid admin password."
            }

        user = (
            db.query(User)
            .filter(User.email == request.user_email)
            .first()
        )

        if not user:
            return {
                "success": False,
                "message": "User not found."
            }

        total_requests = (
            db.query(UserRequest)
            .filter(UserRequest.users_id == user.id)
            .count()
        )

        return {
            "success": True,
            "user": {
                "id": user.id,
                "email": user.email,
                "role": user.role,
                "credit": user.credit,
                "is_active": user.is_active,
                "total_requests": total_requests
            }
        }

    finally:
        db.close()

@router.post("/dashboard")
def admin_dashboard(request: DashboardRequest):

    db = SessionLocal()

    try:

        admin = (
            db.query(User)
            .filter(User.email == request.admin_email)
            .first()
        )

        if not admin:
            return {
                "success": False,
                "message": "Admin not found."
            }

        if admin.role != "admin":
            return {
                "success": False,
                "message": "Access denied."
            }

        if not verify_password(request.admin_password, admin.password):
            return {
                "success": False,
                "message": "Invalid admin password."
            }

        total_users = (
            db.query(User)
            .filter(User.role == "user")
            .count()
        )

        total_admins = (
            db.query(User)
            .filter(User.role == "admin")
            .count()
        )

        active_users = (
            db.query(User)
            .filter(
                User.role == "user",
                User.is_active == True
            )
            .count()
        )

        blocked_users = (
            db.query(User)
            .filter(
                User.role == "user",
                User.is_active == False
            )
            .count()
        )

        total_requests = db.query(UserRequest).count()

        total_titles = db.query(Title).count()

        total_blogs = db.query(Blog).count()

        total_credit = (
            db.query(User)
            .filter(User.role == "user")
            .with_entities(User.credit)
            .all()
        )

        total_credit = sum(row.credit for row in total_credit)

        return {
            "success": True,
            "dashboard": {

                "total_users": total_users,
                "total_admins": total_admins,

                "active_users": active_users,
                "blocked_users": blocked_users,

                "total_requests": total_requests,
                "total_titles_requests": total_titles,
                "total_blogs_requests": total_blogs,

                "total_credit_issued": total_credit
            }
        }

    finally:
        db.close()    

@router.post("/login")              
def login(request: LoginRequest):

    db = SessionLocal()     

    try:

        user = (
            db.query(User)
            .filter(User.email == request.email)
            .first()
        )

        if not user:
            return {
                "success": False,
                "message": "Invalid email or password."
            }

        if not verify_password(
            request.password,
            user.password
        ):
            return {
                "success": False,
                "message": "Invalid email or password."
            }

        if not user.is_active:
            return {
                "success": False,
                "message": "Your account is blocked."
            }

        access_token = create_access_token(
            data={
                "user_id": user.id,
                "email": user.email,
                "role": user.role
            }
        )

        return {
            "success": True,
            "access_token": access_token,
            "token_type": "bearer"
        }

    finally:
        db.close()  