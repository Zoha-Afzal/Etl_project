def transform_user(user):
    return {
        "user_id": user["user_id"],
        "first_name": user["first_name"].strip().title(),
        "last_name": user["last_name"].strip().title(),
        "email": user["email"].strip().lower(),
        "phone": user["phone"].strip(),
        "gender": user["gender"].strip().title(),
        "date_of_birth": user["date_of_birth"].strip(),
        "city": user["city"].strip().title(),
        "country": user["country"].strip().title(),
        "signup_date": user["signup_date"].strip(),
        "is_active": bool(user["is_active"]),
    }


def transform_users(users):
    return [transform_user(u) for u in users]
