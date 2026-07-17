from faker import Faker
from pymongo import MongoClient
import random
import os

fake = Faker()

MONGO_URI = os.getenv("MONGO_URI", "mongodb://localhost:27017/")
client = MongoClient(MONGO_URI)
db = client[os.getenv("MONGO_DB", "etl_project")]
users_collection = db["users"]


def extract():
    if users_collection.count_documents({}) == 0:
        generate_and_insert_users(1000)
    users = []
    for doc in users_collection.find():
        doc.pop("_id", None)
        users.append(doc)
    return users


def generate_user(user_id):
    gender = random.choice(["Male", "Female"])
    return {
        "user_id": user_id,
        "first_name": fake.first_name_male() if gender == "Male" else fake.first_name_female(),
        "last_name": fake.last_name(),
        "email": fake.email(),
        "phone": fake.phone_number(),
        "gender": gender,
        "date_of_birth": fake.date_of_birth(minimum_age=18, maximum_age=70).strftime("%Y-%m-%d"),
        "city": fake.city(),
        "country": fake.country(),
        "signup_date": fake.date_between(start_date="-1y", end_date="today").strftime("%Y-%m-%d"),
        "is_active": random.choice([True, False]),
    }


def generate_and_insert_users(count):
    users = []
    for i in range(1, count + 1):
        user = generate_user(i)
        users.append(user)
    result = users_collection.insert_many(users)
    return len(result.inserted_ids)


if __name__ == "__main__":
    if users_collection.count_documents({}) == 0:
        print("No users found. Generating 1000 fake users...")
        total = generate_and_insert_users(1000)
        print(f"Inserted {total} users into MongoDB.")
    else:
        print(f"Users already exist ({users_collection.count_documents({})} records). Skipping generation.")
