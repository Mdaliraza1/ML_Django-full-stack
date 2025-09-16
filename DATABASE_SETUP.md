# Database Setup Guide

## PostgreSQL Setup

### 1. Install PostgreSQL
- Download and install PostgreSQL from: https://www.postgresql.org/download/
- Remember the password you set for the 'postgres' user

### 2. Create Database
```sql
-- Connect to PostgreSQL as superuser
psql -U postgres

-- Create database
CREATE DATABASE django_ml_db;

-- Create user (optional)
CREATE USER django_user WITH PASSWORD 'your_password';
GRANT ALL PRIVILEGES ON DATABASE django_ml_db TO django_user;

-- Exit psql
\q
```

### 3. Update settings.ini
Edit the `settings.ini` file with your database credentials:

```ini
[database]
ENGINE=django.db.backends.postgresql
NAME=django_ml_db
USER=postgres
PASSWORD=your_actual_password
HOST=localhost
PORT=5432
```

### 4. Install Dependencies
```bash
pip install -r requirements.txt
```

### 5. Run Migrations
```bash
python manage.py makemigrations
python manage.py migrate
```

### 6. Create Superuser (Optional)
```bash
python manage.py createsuperuser
```

### 7. Run the Application
```bash
python manage.py runserver
```

## Alternative: Use SQLite (Development Only)

If you want to use SQLite instead of PostgreSQL for development, update `settings.ini`:

```ini
[database]
ENGINE=django.db.backends.sqlite3
NAME=db.sqlite3
USER=
PASSWORD=
HOST=
PORT=
```

## Troubleshooting

### Common Issues:

1. **Connection refused**: Make sure PostgreSQL is running
2. **Authentication failed**: Check username/password in settings.ini
3. **Database does not exist**: Create the database first
4. **Permission denied**: Make sure the user has proper privileges

### Quick Commands:

```bash
# Check if PostgreSQL is running
pg_ctl status

# Start PostgreSQL (Windows)
net start postgresql-x64-14

# Start PostgreSQL (Linux/Mac)
sudo systemctl start postgresql
```
