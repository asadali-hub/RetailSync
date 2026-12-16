# 🛒 RetailSync
### Hybrid Database Management & Analytics Dashboard

**RetailSync** is a hybrid database management platform built using Python and Streamlit, integrating PostgreSQL and MongoDB into a centralized dashboard for retail analytics, database administration, replication monitoring, and sharding management.

---

## 📸 Dashboard Preview

<!-- UPLOAD IMAGE HERE: assets/dashboard-overview.png -->
![RetailSync Dashboard](assets/dashboard-overview.png)

---

## 📌 Project Overview

RetailSync combines the power of relational and NoSQL databases to provide an integrated database management and analytics solution.

- **PostgreSQL** handles structured transactional data and relational operations.
- **MongoDB** provides flexible document storage, analytics, and sharding capabilities.
- **Streamlit** provides an interactive dashboard for database monitoring and business insights.

The platform demonstrates hybrid database architecture, database replication, query performance monitoring, and distributed database concepts.

## ✨ Key Features

### 1. 📊 Dashboard Overview
- Total revenue monitoring.
- Total orders, customers, and products.
- Monthly revenue visualization.
- Order status distribution.
- Live business data from PostgreSQL.

![Dashboard Overview](assets/dashboard-overview.png)

### 2. 📈 Sales Analytics
- Retail sales performance analysis.
- Revenue visualization.
- Order analytics.
- Interactive business charts.

![Sales Analytics](assets/sales-analytics.png)

### 3. 📦 Inventory Management
- Product and inventory monitoring.
- Product-level data analysis.
- Inventory insights.

![Inventory Management](assets/inventory.png)

### 4. 👥 Customer Analytics
- Customer information monitoring.
- Customer activity analysis.
- Customer-related business insights.

![Customer Analytics](assets/customers.png)

### 5. 🐘 PostgreSQL Monitoring
- PostgreSQL database connectivity.
- Primary and standby server monitoring.
- Streaming replication status.
- Write, flush, and replay lag monitoring.
- ACID property demonstrations.
- Slow query analysis using `pg_stat_statements`.

![PostgreSQL Monitoring](assets/postgresql-monitoring.png)

### 6. 🍃 MongoDB Management
- MongoDB connectivity monitoring.
- Sharded cluster monitoring.
- Config Server monitoring.
- Mongos Router monitoring.
- Shard distribution analysis.
- Shard balancing operations.
- MongoDB index and data management.

![MongoDB Monitoring](assets/mongodb-monitoring.png)

### 7. ⚡ DBA Monitoring
- Database health monitoring.
- Slow query statistics.
- PostgreSQL replication acknowledgement delays.
- MongoDB sharded cluster status.
- Shard distribution visualization.

![DBA Monitoring](assets/dba-monitoring.png)

### 8. ⚡ Dashboard Image
<img width="1461" height="799" alt="Screenshot 2026-12-16 at 10 31 26 AM" src="https://github.com/user-attachments/assets/bdc81fe9-1b13-4b84-8536-911607733a7d" />

---

## 🏗️ System Architecture

```text
                 RETAILSYNC
          Hybrid Database Dashboard
                  Streamlit
                     |
          +----------+----------+
          |                     |
      PostgreSQL              MongoDB
          |                     |
    +-----+------+        +-----+------+
    |            |        |            |
  Primary     Standby   Config       Mongos
  :5432       :5433     Server       Router
                         :27019       :27021
                           |            |
                           +-----+------+
                                 |
                         Sharded Cluster
                          /           \
                       Shard 1       Shard 2
                       :27018        :27020

             PostgreSQL → MongoDB
                 Data Synchronization
```

*Architecture represents the local demonstration cluster configuration.*

---

## 🛠️ Technology Stack

| Technology | Purpose |
|---|---|
| Python | Backend programming |
| Streamlit | Dashboard development |
| PostgreSQL 18 | Relational database |
| MongoDB 8 | NoSQL database |
| Pandas | Data processing |
| Plotly | Interactive visualization |
| PyMongo | MongoDB connectivity |
| psycopg2 | PostgreSQL connectivity |
| Python-dotenv | Environment configuration |
| Git & GitHub | Version control |

---

## 📂 Project Structure

```text
RetailSync/
│
├── assets/
│   └── Dashboard screenshots
│
├── dashboard/
│   ├── app.py
│   └── utils/
│       ├── __init__.py
│       ├── db.py
│       └── styles.py
│
├── mongo/
│   ├── mongo_indexes.js
│   ├── mongo_seed.js
│   ├── mongo_verify.js
│   └── sync_postgres_to_mongo.py
│
├── postgres/
│   └── retailsync.sql
│
├── .env.example
├── .gitignore
├── README.md
└── requirements.txt
```

---

## ⚙️ Installation & Setup

### Prerequisites

Install the following before running the application:

- Python 3.12+
- PostgreSQL 18
- MongoDB 8
- Git

### Step 1: Clone Repository

```bash
git clone https://github.com/asadali-hub/RetailSync.git
cd RetailSync
```

### Step 2: Create Virtual Environment

```bash
python3 -m venv venv
```

Activate the environment:

**macOS / Linux**

```bash
source venv/bin/activate
```

**Windows**

```bash
venv\Scripts\activate
```

### Step 3: Install Dependencies

```bash
pip install -r requirements.txt
```

### Step 4: Configure Environment Variables

Create a `.env` file in the project root using `.env.example` as a reference.

Configure your own local database connection details.

Example:

```env
DATABASE_URL=postgresql://USER:PASSWORD@localhost:5432/DATABASE_NAME
MONGODB_URI=mongodb://localhost:27017
MONGOS_URI=mongodb://localhost:27021
```

**Important:** Use your own database credentials. Never upload `.env` or actual passwords to GitHub.

### Step 5: Configure Databases

1. Start PostgreSQL.
2. Create and configure your PostgreSQL database.
3. Execute the SQL script from the `postgres/` directory.
4. Start MongoDB.
5. Configure MongoDB services and sharded cluster if required.
6. Update your local environment variables.

### Step 6: Run the Dashboard

```bash
streamlit run dashboard/app.py
```

Open your browser:

```text
http://localhost:8501
```

---

## 🗄️ Database Architecture

### PostgreSQL

Used for:
- Structured retail data.
- Relational database operations.
- Transaction management.
- Streaming replication.
- Query performance monitoring.

### MongoDB

Used for:
- Document-based data storage.
- Flexible analytics.
- Sharded cluster demonstration.
- Index management.
- Data synchronization.

---

## 🎯 Learning Outcomes

This project demonstrates practical implementation and understanding of:

- Hybrid database architecture.
- SQL and NoSQL integration.
- PostgreSQL streaming replication.
- MongoDB sharding concepts.
- Database administration.
- Query performance analysis.
- ACID transaction concepts.
- Python dashboard development.
- Data visualization and analytics.

---

## 🚀 Future Enhancements

- Advanced database health monitoring.
- Automated backup and recovery.
- Role-based access control.
- Advanced query optimization recommendations.
- Enhanced cluster performance analytics.

---

## 👨‍💻 Developer

**Asad Ali**

GitHub: [@asadali-hub](https://github.com/asadali-hub)

Project Repository: [RetailSync](https://github.com/asadali-hub/RetailSync)

---

## ⭐ Acknowledgement

RetailSync is developed as a practical database management and analytics project to demonstrate the integration of relational and NoSQL database technologies.

**RetailSync – Bridging Relational and NoSQL Databases.**
