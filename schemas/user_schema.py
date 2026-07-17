from pydantic import BaseModel


class UserSchema(BaseModel):
    user_id: int
    first_name: str
    last_name: str
    email: str
    phone: str
    gender: str
    date_of_birth: str
    city: str
    country: str
    signup_date: str
    is_active: bool
