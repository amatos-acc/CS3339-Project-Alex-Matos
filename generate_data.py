import os
import random
from datetime import datetime, timedelta
from dotenv import load_dotenv

import mysql.connector
from pymongo import MongoClient
from faker import Faker

load_dotenv()
fake = Faker()

MYSQL_CONFIG = {
    "host": os.getenv("MYSQL_HOST"),
    "port": int(os.getenv("MYSQL_PORT") or ""),
    "user": "root",
    "password": os.getenv("MYSQL_ROOT_PASSWORD"),
    "database": os.getenv("MYSQL_DATABASE"),
}

MONGO_URI = f"mongodb://{os.getenv('MONGO_HOST')}:{os.getenv('MONGO_PORT')}/"
MONGO_DB = os.getenv("MONGO_DATABASE", "benchmark")

TOTAL_USERS = 100_000
TOTAL_LOGS = 100_000
BATCH_SIZES = [10_000, 50_000, 100_000]

ACTIONS = ["login", "logout", "purchase", "view", "click", "upload", "download", "delete"]


def generate_users(n):
    users = []
    for i in range(1, n + 1):
        users.append({
            "user_id": i,
            "name": fake.name(),
            "email": fake.email(),
            "age": random.randint(18, 70),
            "location": fake.city(),
        })

    return users

def generate_logs(n, max_user_id):
    logs = []
    base_time = datetime(2024, 1, 1)
    for i in range(1, n + 1):
        logs.append({
            "log_id": i,
            "user_id": random.randint(1, max_user_id),
            "timestamp": base_time + timedelta(seconds=random.randint(0, 31536000)),
            "action": random.choice(ACTIONS),
        })
    return logs

def insert_mysql(users, logs):
    conn = mysql.connector.connect(**MYSQL_CONFIG)
    cursor = conn.cursor()
 
    print("\n── MySQL Insertion ──")
    inserted_users = 0
    inserted_logs = 0
 
    for batch_size in BATCH_SIZES:
        # Insert users batch
        user_batch = users[inserted_users:batch_size]
        if user_batch:
            cursor.executemany(
                "INSERT IGNORE INTO users (user_id, name, email, age, location) VALUES (%s, %s, %s, %s, %s)",
                [(u["user_id"], u["name"], u["email"], u["age"], u["location"]) for u in user_batch]
            )
            conn.commit()
            inserted_users = batch_size
            print(f"  Users inserted so far: {inserted_users}")
 
        # Insert logs batch
        log_batch = logs[inserted_logs:batch_size]
        if log_batch:
            cursor.executemany(
                "INSERT IGNORE INTO activity_logs (log_id, user_id, timestamp, action) VALUES (%s, %s, %s, %s)",
                [(l["log_id"], l["user_id"], l["timestamp"], l["action"]) for l in log_batch]
            )
            conn.commit()
            inserted_logs = batch_size
            print(f"  Logs inserted so far:  {inserted_logs}")
 
    cursor.close()
    conn.close()
    print("  MySQL insertion complete.")

def insert_mongo(users, logs):
    client = MongoClient(MONGO_URI)
    db = client[MONGO_DB]
 
    users_col = db["users"]
    logs_col = db["activity_logs"]
 
    # Indexes
    users_col.create_index("user_id", unique=True)
    logs_col.create_index("user_id")
 
    print("\n── MongoDB Insertion ──")
    inserted_users = 0
    inserted_logs = 0
 
    for batch_size in BATCH_SIZES:
        # Insert users batch
        user_batch = users[inserted_users:batch_size]
        if user_batch:
            users_col.insert_many(user_batch, ordered=False)
            inserted_users = batch_size
            print(f"  Users inserted so far: {inserted_users}")
 
        # Insert logs batch
        log_batch = logs[inserted_logs:batch_size]
        if log_batch:
            logs_col.insert_many(log_batch, ordered=False)
            inserted_logs = batch_size
            print(f"  Logs inserted so far:  {inserted_logs}")
 
    client.close()
    print("  MongoDB insertion complete.")

if __name__ == "__main__":
    print("Generating data...")
    users = generate_users(TOTAL_USERS)
    logs = generate_logs(TOTAL_LOGS, TOTAL_USERS)
    print(f"  {len(users)} users and {len(logs)} logs generated.")
 
    insert_mysql(users, logs)
    insert_mongo(users, logs)
 
    print("\nCompleted Successfully! 200k records inserted into MySQL and MongoDB.")