# AccessTracker – User Authentication & Activity Monitoring System

## Overview

AccessTracker is a Flask and PostgreSQL based authentication platform that enables secure user registration, login management, activity tracking, role-based access control, and administrative monitoring. The project demonstrates backend development concepts including authentication, session management, database integration, and user analytics.

---

## Features

### User Authentication

* User Registration
* Secure Login System
* Logout Functionality
* Password Hashing using Werkzeug

### Activity Tracking

* Track User Registrations
* Track Login Activities
* Track Logout Activities
* Activity History Page

### User Management

* User Profile Page
* User Search Functionality
* Last Login Tracking
* Failed Login Attempt Tracking

### Admin Features

* Admin Dashboard
* View All Users
* User Analytics
* Role-Based Access Control

### Security Features

* Password Hashing
* Session-Based Authentication
* Input Validation
* Protected Routes

---

## Tech Stack

### Backend

* Python
* Flask

### Database

* PostgreSQL

### Frontend

* HTML
* CSS

### Tools

* Git
* GitHub

---

## Project Structure

AccessTracker/
│
├── app.py
├── db.py
├── requirements.txt
├── .gitignore
│
├── static/
│   └── style.css
│
└── templates/
    ├── login.html
    ├── register.html
    ├── dashboard.html
    ├── activity.html
    ├── profile.html
    ├── users.html
    └── admin.html


## Installation

### Clone Repository

git clone https://github.com/Sakshi2130/AccessTracker.git
cd AccessTracker


### Create Virtual Environment

python -m venv venv

### Activate Virtual Environment

#### Windows

venv\Scripts\activate

### Install Dependencies

pip install -r requirements.txt

---

## Database Setup

### Create PostgreSQL Database

CREATE DATABASE accesstracker;

### Create Users Table

CREATE TABLE users (
    id SERIAL PRIMARY KEY,
    username VARCHAR(100) NOT NULL,
    email VARCHAR(255) UNIQUE NOT NULL,
    password_hash TEXT NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    last_login TIMESTAMP,
    failed_attempts INTEGER DEFAULT 0,
    is_admin BOOLEAN DEFAULT FALSE
);

### Create Activity Logs Table

CREATE TABLE activity_logs (
    id SERIAL PRIMARY KEY,
    user_id INTEGER REFERENCES users(id),
    activity_type VARCHAR(50),
    activity_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

### Update Database Credentials

Edit `db.py` and configure your PostgreSQL credentials.

---

## Run Project

python app.py

Open:

http://127.0.0.1:5000


---

## Key Concepts Demonstrated

* Authentication Systems
* Password Security
* Session Management
* PostgreSQL Integration
* Activity Logging
* User Analytics
* Role-Based Access Control
* Database Design
* Backend Development

---

## Future Improvements

* Dashboard Charts
* CSV Export
* Admin User Management
* Email Verification
* Password Reset Functionality
* REST API Support

---

## Author

Sakshi Kalhapure

GitHub: https://github.com/Sakshi2130
