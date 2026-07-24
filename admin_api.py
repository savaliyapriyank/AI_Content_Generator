from admin_schema import AdminRequest , AddCreditRequest , UpdateCreditRequest , DeleteUserRequest
from database import SessionLocal
from models import User
from security import hash_password , verify_password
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