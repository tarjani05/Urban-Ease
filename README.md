# 🏠 Urban Ease

A full-stack service booking platform that connects customers with trusted local professionals for everyday home services.

Urban Ease makes it easy for users to discover services, compare professionals, book appointments, track bookings, and manage their service history through a simple and responsive web interface.

Built with **Python, Flask, MySQL, HTML, CSS, and JavaScript**.

---

## 📌 Overview

Finding a reliable professional for household services can often be time-consuming. **Urban Ease** provides a centralized platform where customers can discover local service professionals and book the services they need.

The platform covers common household requirements such as cleaning, plumbing, electrical work, painting, appliance repair, gardening, moving assistance, and pest control.

The application includes user authentication, service discovery, professional comparison, appointment booking, booking tracking, cancellation, and reviews.

---

## ✨ Key Features

### 🏠 Home & Service Discovery

- Professional landing page with company overview
- Browse popular service categories
- Explore available home services
- "How It Works" section for new users
- Featured/top professionals

### 🔐 User Authentication

- User registration and sign-in
- Secure password hashing
- Session-based authentication
- Protected user profile and booking information

### 🔎 Service Search & Filtering

- Search available services
- Filter services by category
- Browse services based on customer requirements

### 👨‍🔧 Professional Comparison

Users can compare professionals offering a particular service based on:

- ⭐ Customer rating
- 💰 Service price
- 🏆 Professional experience

This helps customers make an informed decision before booking.

### 📅 Service Booking

- Select a preferred date and time
- Provide the service address
- Create a booking
- Generate a unique booking confirmation code
- View ticket-style booking confirmation

### 👤 User Profile

The profile dashboard allows users to:

- View upcoming bookings
- View previous bookings
- Track booking status
- Cancel eligible bookings
- Leave reviews after completed services

---

## 🛠️ Tech Stack

### Backend

- **Python**
- **Flask**

### Database

- **MySQL**
- **SQL**

### Frontend

- **HTML5**
- **CSS3**
- **JavaScript**

### Security

- Password hashing
- Session-based authentication
- Environment-based configuration

---

## 🗄️ Database

Urban Ease uses **MySQL** as its relational database.

The included `database.sql` file creates:

- `urban_ease` database
- Required database tables
- 8 service categories
- 17 services
- 20 professionals
- Initial seed data

The database does **not** create user accounts. Users should register through the application so their passwords are securely hashed.

---

## ⚙️ Getting Started

### Prerequisites

Before running Urban Ease, make sure you have:

- Python 3.10+
- MySQL 8+ or MariaDB 10.6+
- Git

---

## 1. Clone the Repository

```bash
git clone https://github.com/your-username/urban-ease.git
```

Navigate to the project:

```bash
cd urban-ease
```

---

## 2. Set Up the Database

Make sure your MySQL server is running.

Run the included SQL script:

```bash
mysql -u root -p < database.sql
```

This will create the database, tables, and initial service data.

---

## 3. Configure Environment Variables

Urban Ease reads its database and application configuration from environment variables.

### Windows PowerShell

```powershell
$env:URBANEASE_DB_HOST="localhost"
$env:URBANEASE_DB_PORT="3306"
$env:URBANEASE_DB_USER="root"
$env:URBANEASE_DB_PASSWORD="your_mysql_password"
$env:URBANEASE_DB_NAME="urban_ease"
$env:URBANEASE_SECRET_KEY="your-secret-key"
```

### Linux / macOS

```bash
export URBANEASE_DB_HOST=localhost
export URBANEASE_DB_PORT=3306
export URBANEASE_DB_USER=root
export URBANEASE_DB_PASSWORD=your_mysql_password
export URBANEASE_DB_NAME=urban_ease
export URBANEASE_SECRET_KEY=your-secret-key
```

> **Security Note:** Never commit database passwords, secret keys, or other sensitive credentials to GitHub.

---

## 4. Create a Virtual Environment

### Windows

```bash
python -m venv venv
venv\Scripts\activate
```

### Linux / macOS

```bash
python -m venv venv
source venv/bin/activate
```

---

## 5. Install Dependencies

```bash
pip install -r requirements.txt
```

---

## 6. Run the Application

```bash
python app.py
```

The application will be available at:

```text
http://127.0.0.1:5000
```

---

## 📂 Project Structure

```text
urban_ease/
│
├── app.py
├── config.py
├── database.sql
├── requirements.txt
│
├── static/
│   ├── css/
│   │   └── style.css
│   │
│   └── js/
│       └── main.js
│
└── templates/
    ├── base.html
    ├── home.html
    ├── about.html
    ├── signup.html
    ├── signin.html
    ├── services.html
    ├── service_workers.html
    ├── book_service.html
    ├── booking_confirmation.html
    ├── profile.html
    └── 404.html
```

---

## 🔄 Application Workflow

```text
Customer
   │
   ▼
Browse Services
   │
   ▼
Search / Filter
   │
   ▼
Compare Professionals
   │
   ▼
Select Date & Time
   │
   ▼
Enter Service Address
   │
   ▼
Confirm Booking
   │
   ▼
Booking Confirmation
   │
   ▼
Track / Manage Booking
   │
   ├── Cancel Booking
   │
   └── Review Completed Service
```

---

## 📸 Screenshots

Screenshots will be added to this section as the project documentation is expanded.

Planned screenshots include:

- Home page
- Service discovery
- Professional comparison
- Booking form
- Booking confirmation
- User profile
- Booking status

---

## 🔒 Security Considerations

The project follows several basic security practices:

- Passwords are stored using hashing rather than plain text.
- Sensitive configuration is handled through environment variables.
- Secret keys should not be hardcoded in public repositories.
- Debug mode should be disabled before production deployment.

---

## 🚀 Production Considerations

Before deploying Urban Ease to production:

- Use a strong, randomly generated `URBANEASE_SECRET_KEY`.
- Disable Flask debug mode.
- Use a production WSGI server such as Gunicorn.
- Configure proper database credentials.
- Add rate limiting to authentication endpoints.
- Enable HTTPS.
- Add appropriate logging and monitoring.
- Use secure session configuration.
- Keep dependencies updated.

Example Gunicorn command:

```bash
gunicorn app:app
```

---

## 🔮 Future Enhancements

Potential future improvements include:

- 💳 Online payment integration
- 📍 Location-based professional discovery
- 🔔 Booking notifications
- 📱 Mobile application
- ⭐ Advanced review and rating system
- 📊 Admin dashboard
- 🧑‍💼 Professional registration portal
- 📈 Service and booking analytics
- 💬 Customer-professional communication
- 📧 Email and SMS booking notifications

---

## 🎯 Project Goals

Urban Ease was developed to demonstrate the practical implementation of a service-based web platform, including:

- Backend development with Flask
- Relational database design with MySQL
- User authentication
- CRUD operations
- Session management
- Booking workflows
- Search and filtering
- Dynamic web pages
- Secure configuration management
- Responsive frontend development

---

## 👨‍💻 Developer

**Tarjani Trivedi**

Computer Engineering | Python & AI/ML Enthusiast

---

## 📄 License

This project was developed for educational and portfolio purposes.