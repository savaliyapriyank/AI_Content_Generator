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
    user_email: EmailStr    
    credit: int

    @field_validator("credit")
    @classmethod
    def validate_credit(cls, value):
        if value <= 0:
            raise ValueError("Credit must be greater than 0.")
        return value

class UpdateCreditRequest(BaseModel):
    user_email: EmailStr
    credit: int

    @field_validator("credit")
    @classmethod
    def validate_credit(cls, value):
        if value < 0:
            raise ValueError("Credit cannot be negative.")
        return value

class DeleteUserRequest(BaseModel):
    user_email: EmailStr

class UserStatusRequest(BaseModel):
    user_email: EmailStr

class AdminAuthRequest(BaseModel):      
    pass        

class UserDetailsRequest(BaseModel):
    user_email: EmailStr

class DashboardRequest(BaseModel):
    pass

class LoginRequest(BaseModel):

    email: EmailStr
    password: str

class RefreshTokenRequest(BaseModel):
    refresh_token: str