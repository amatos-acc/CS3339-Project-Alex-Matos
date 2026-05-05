import time
import psutil
import pymysql
from pymongo import MongoClient
import csv
import os

# ---------- CONFIG ----------
db_config = {
"host": "127.0.0.1", "user": "root", "password": "password123", "database": "benchmark", # Change this from 'testdb' "port": 3306 
}

MONGO_URI = "mongodb://localhost:27017/"
DATA_SIZES = [10000, 20000, 30000, 50000, 100000]

# ---------- METRICS ----------
def get_metrics():
    cpu = psutil.cpu_percent(interval=0.1)
    disk = psutil.disk_io_counters()
    return cpu, disk.read_bytes

# ---------- MAIN ----------
def run_test():
    os.makedirs("results", exist_ok=True)

    with open("results/results.csv", "w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow([
            "Records",
            "MySQL_Time", "MySQL_CPU", "MySQL_Disk_KB",
            "Mongo_Time", "Mongo_CPU", "Mongo_Disk_KB"
        ])

        for size in DATA_SIZES:
            print(f"\nRunning test for {size} records...")

            # --- MySQL ---
            try:
                conn = pymysql.connect(**db_config)
                cursor = conn.cursor()

                start = time.time()
                c1, d1 = get_metrics()

                cursor.execute(f"SELECT * FROM users LIMIT {size}")
                cursor.fetchall()

                c2, d2 = get_metrics()
                mysql_time = round(time.time() - start, 4)
                mysql_cpu = c2
                mysql_disk = (d2 - d1) // 1024

                conn.close()
            except Exception as e:
                print(f"MySQL Error: {e}")
                mysql_time = mysql_cpu = mysql_disk = 0

            # --- MongoDB ---
            try:
                client = MongoClient(MONGO_URI)
                db = client["testdb"]

                start = time.time()
                c1, d1 = get_metrics()

                list(db.users.find().limit(size))

                c2, d2 = get_metrics()
                mongo_time = round(time.time() - start, 4)
                mongo_cpu = c2
                mongo_disk = (d2 - d1) // 1024

            except Exception as e:
                print(f"MongoDB Error: {e}")
                mongo_time = mongo_cpu = mongo_disk = 0

            # Save row
            writer.writerow([
                size,
                mysql_time, mysql_cpu, mysql_disk,
                mongo_time, mongo_cpu, mongo_disk
            ])

            print(f"MySQL: {mysql_time}s | MongoDB: {mongo_time}s")

    print("\n✅ Benchmark complete. Results saved in results/results.csv")

# ---------- RUN ----------
if __name__ == "__main__":
    run_test()