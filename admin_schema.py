from pydantic import BaseModel , EmailStr , field_validator 

class AdminRequest(BaseModel):
    email: EmailStr
    password: str

    @field_validator("password")
    @classmethod
    def validate_password(cls, value):
        if len(value) < 8:
            raise ValueError("Password must be at least 8 characters.")
        return value

class AddCreditRequest(BaseModel):
    admin_email: EmailStr
    admin_password: str

    user_email: EmailStr
    credit: int

    @field_validator("admin_password")
    @classmethod
    def validate_password(cls, value):
        if len(value) < 8:
            raise ValueError("Password must be at least 8 characters.")
        return value

    @field_validator("credit")
    @classmethod
    def validate_credit(cls, value):
        if value <= 0:
            raise ValueError("Credit must be greater than 0.")
        return value

class UpdateCreditRequest(BaseModel):
    admin_email: EmailStr
    admin_password: str

    user_email: EmailStr
    credit: int

    @field_validator("admin_password")
    @classmethod
    def validate_password(cls, value):
        if len(value) < 8:
            raise ValueError("Password must be at least 8 characters.")
        return value

    @field_validator("credit")
    @classmethod
    def validate_credit(cls, value):
        if value < 0:
            raise ValueError("Credit cannot be negative.")
        return value

class DeleteUserRequest(BaseModel):
    admin_email: EmailStr
    admin_password: str

    user_email: EmailStr

    @field_validator("admin_password")
    @classmethod
    def validate_password(cls, value):
        if len(value) < 8:
            raise ValueError("Password must be at least 8 characters.")
        return value

class UserStatusRequest(BaseModel):
    admin_email: EmailStr
    admin_password: str

    user_email: EmailStr

    @field_validator("admin_password")
    @classmethod
    def validate_password(cls, value):
        if len(value) < 8:
            raise ValueError("Password must be at least 8 characters.")
        return value

class AdminAuthRequest(BaseModel):
    admin_email: EmailStr
    admin_password: str

    @field_validator("admin_password")
    @classmethod
    def validate_password(cls, value):
        if len(value) < 8:
            raise ValueError("Password must be at least 8 characters.")
        return value

class UserDetailsRequest(BaseModel):
    admin_email: EmailStr
    admin_password: str

    user_email: EmailStr

    @field_validator("admin_password")
    @classmethod
    def validate_password(cls, value):
        if len(value) < 8:
            raise ValueError("Password must be at least 8 characters.")
        return value

class DashboardRequest(BaseModel):
    admin_email: EmailStr
    admin_password: str

    @field_validator("admin_password")
    @classmethod
    def validate_password(cls, value):
        if len(value) < 8:
            raise ValueError("Password must be at least 8 characters.")
        return value

class LoginRequest(BaseModel):

    email: EmailStr
    password: str