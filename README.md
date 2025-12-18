🔐 Flask Authentication System
📌 Project Description

This project is a basic registration and login web application built using the Flask framework. It is designed to demonstrate common authentication mechanisms along with awareness and mitigation of typical web security attacks.

The application focuses on secure user authentication practices while highlighting vulnerabilities that commonly exist in login systems.

🚀 Features

User Registration & Login

Session Handling

Password Hashing

Two-Factor Authentication (2FA)

Secure Authentication Flow

🛡️ Security Concepts Implemented

This project demonstrates and protects against the following security issues:

Brute Force Attack – Limits repeated login attempts

Username Enumeration – Prevents user existence disclosure

SQL Injection – Uses parameterized queries via ORM

Password Spraying – Account lockout & rate limiting concepts

Two-Factor Authentication (2FA) – OTP-based verification

Password Hashing – Secure password storage using hashing algorithms

🧰 Technologies Used

Python

Flask

Flask-Login

Flask-SQLAlchemy

Werkzeug Security

SQLite

HTML / CSS

📂 Project Structure
├── app.py
├── models.py
├── templates/
│   ├── login.html
│   ├── register.html
│   └── verify_otp.html
├── static/
├── users.db
└── .env

⚙️ Setup & Installation
git clone https://github.com/your-username/flask-authentication-system.git
cd flask-authentication-system
pip install -r requirements.txt
python app.py

🌐 Usage

Open browser and go to: http://127.0.0.1:5000/

Register a new account

Login with credentials

Verify OTP for 2FA-enabled authentication

🎯 Learning Outcome

Understanding secure authentication workflows

Awareness of common login page vulnerabilities

Hands-on experience with Flask security features

Practical implementation of password hashing and 2FA

📜 Disclaimer

This project is created for educational purposes only to understand authentication mechanisms and security vulnerabilities.
