# Performance Comparison: MySQL vs MongoDB
**Course:** CS3339 Computer Architecture | Spring 2026  
**Team:** Ritesh Sah | Dipesh Mahato | Alexander Matos

## Project Overview
This project benchmarks MySQL (Relational) vs MongoDB (NoSQL) by measuring performance on bulk inserts, indexed/non-indexed queries, and batch updates using a synthetic dataset of 200,000 records.

## Prerequisites
- [Docker Desktop](https://www.docker.com/products/docker-desktop/) installed and running
- Python
- Git

## Setup Instructions
 
### 1. Clone the Repository
```bash
git clone https://github.com/riteshSAH15/comp-arch-project.git
cd comp-arch-project
```
 
### 2. Setup Environment Variables
Copy `.env.example` and rename it to `.env`:
```bash
cp .env.example .env
```
Fill in your values in `.env`.
 
### 3. Start the Databases
```bash
docker-compose up -d
```
This pulls MySQL 8.0 and MongoDB 7.0 images and starts both containers.  
 
You can verify MySQL tables are ready with:
```bash
docker exec -it mysql-benchmark mysql -uroot -p<your_password> benchmark -e "SHOW TABLES;"
```
You should see `users` and `activity_logs`.
 
### 4. Install Python Dependencies
```bash
pip install -r requirements.txt
```
> Recommended: use a virtual environment
> ```bash
> python -m venv venv
> venv\Scripts\activate
> ```

### 5. Generate and Insert Data
```bash
python generate_data.py
```
This inserts 100,000 users and 100,000 activity logs into both MySQL and MongoDB in batches of 10k → 50k → 100k.

## Notes
- `location` in users table is **intentionally not indexed** — used for non-indexed query benchmarking.
- `user_id` in activity_logs is **indexed** — used for JOIN/$lookup performance testing.
- If you encounter MySQL table errors, run `docker-compose down -v` then `docker-compose up -d` to reset.

## Team Roles
| Member | Role | Responsibilities |
|--------|------|-----------------|
| Ritesh Sah | Developer | Database setup, schema design, data generation |
| Dipesh Mahato | Profiler | Benchmarking scripts, CPU/memory data collection |
| Alexander Matos | Analyst & Writer | Performance analysis, final report, presentation |