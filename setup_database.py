#!/usr/bin/env python
"""
Database setup script for Django ML Project
This script helps you set up PostgreSQL database for the project
"""

import os
import sys
import django
from pathlib import Path

# Add the project directory to Python path
BASE_DIR = Path(__file__).resolve().parent
sys.path.append(str(BASE_DIR))

# Set Django settings module
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'django_ml_project.settings')

# Setup Django
django.setup()

from django.core.management import execute_from_command_line

def setup_database():
    """Setup the database with migrations"""
    print("Setting up database...")
    
    try:
        # Make migrations
        print("Creating migrations...")
        execute_from_command_line(['manage.py', 'makemigrations'])
        
        # Apply migrations
        print("Applying migrations...")
        execute_from_command_line(['manage.py', 'migrate'])
        
        # Create superuser (optional)
        print("\nDatabase setup completed successfully!")
        print("\nTo create a superuser, run:")
        print("python manage.py createsuperuser")
        
    except Exception as e:
        print(f"Error setting up database: {e}")
        print("\nMake sure PostgreSQL is running and the database exists.")
        print("You can create the database with:")
        print("createdb django_ml_db")

if __name__ == "__main__":
    setup_database()
