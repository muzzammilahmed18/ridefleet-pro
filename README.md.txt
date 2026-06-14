🚗 RideFleet Pro - Ride Booking & Fleet Management System

A comprehensive ride booking and fleet management system built with Flask and MySQL. Supports instant rides, scheduled rides, driver accept/reject workflow, reviews, payments, and detailed analytics.

✨ Features

### For Admins
- Dashboard with real-time KPIs
- Manage Customers, Drivers, Vehicles
- View and manage all bookings
- Assign drivers to instant bookings
- Generate reports and analytics
- Manage users and locations
- Process payments

### For Customers
- Register and login
- Book instant rides
- Schedule future rides
- Search for available vehicles
- Rate drivers after ride completion
- View booking history
- Track ride status

### For Drivers
- Login to driver portal
- View and accept/reject scheduled rides
- Start and complete rides
- View earnings and trip history
- See customer ratings and reviews
- Manage profile

🛠️ Technology Stack

| Technology | Purpose |
|------------|---------|
| Python 3.8+ | Backend logic |
| Flask 2.3.0 | Web framework |
| MySQL 8.0+ | Database |
| Jinja2 | Template engine |
| HTML5/CSS3 | Frontend |
| JavaScript | Interactive features |

📋 Prerequisites

Before you begin, ensure you have the following installed:

- **Python 3.8 or higher** - [Download Python](https://www.python.org/downloads/)
- **MySQL 8.0 or higher** - [Download MySQL](https://dev.mysql.com/downloads/)
- **Git** (optional) - [Download Git](https://git-scm.com/downloads)

## 🚀 Installation Guide

### Step 1: Clone or Download the Project

**Option A: Clone with Git**

git clone https://github.com/yourusername/ridefleet-pro.git
cd ridefleet-pro

**Option B: Download ZIP**
- Download the ZIP file
- Extract to a folder

### Step 2: Create MySQL Database

Open MySQL Command Line or MySQL Workbench and run:

-- Create database
CREATE DATABASE ridefleet_db;
USE ridefleet_db;

-- Import database schema
SOURCE database.sql;

Or manually run the schema file provided.

### Step 3: Set Up Python Virtual Environment (Recommended)

**Windows:**
python -m venv venv
venv\Scripts\activate

**Mac/Linux:**
python3 -m venv venv
source venv/bin/activate

### Step 4: Install Dependencies

pip install -r requirements.txt

### Step 5: Configure Database Connection

Open `db.py` and update the database configuration:

config = {
    'host': 'localhost',
    'user': 'root',           # Your MySQL username
    'password': 'yourpassword', # Your MySQL password
    'database': 'ridefleet_db'
}

### Step 6: Run the Application

python app.py

### Step 7: Access the Application

Open your browser and navigate to:

http://127.0.0.1:5000


## 👥 Default Login Credentials

After setting up the database, use these credentials to test:

| Role | Email | Password |
|------|-------|----------|
| **Admin** | admin@example.com | admin123 |
| **Customer** | customer@example.com | customer123 |
| **Driver** | driver@example.com | driver123 |

## 📁 Project Structure

```
ridefleet-pro/
│
├── app.py                 # Main Flask application
├── auth.py               # Authentication and user portals
├── db.py                 # Database connection handler
├── requirements.txt      # Python dependencies
├── database.sql          # Database schema
│
├── templates/            # HTML templates
│   ├── base.html        # Base template
│   ├── dashboard.html   # Admin dashboard
│   ├── customer_portal.html
│   ├── driver_portal.html
│   ├── bookings.html
│   ├── booking_form.html
│   ├── scheduled_rides.html
│   ├── reports.html
│   └── ... (other templates)
│
├── static/              # Static files
│   ├── style.css        # CSS styles
│   └── main.js          # JavaScript
│
└── README.md            # This file
```

## 🔧 Usage Guide

### Admin Workflow

1. **Login** with admin credentials
2. **Dashboard** - View all KPIs
3. **Customers** - Add/Edit/Delete customers
4. **Drivers** - Add drivers and manage status
5. **Vehicles** - Register vehicles and assign to drivers
6. **Bookings** - View all bookings, assign drivers
7. **Scheduled Rides** - View all scheduled rides
8. **Reports** - View earnings, revenue, and logs

### Customer Workflow

1. **Register** as a new customer
2. **Login** to customer portal
3. **Book a Ride** - Choose instant or scheduled
4. **Track** your ride status
5. **Rate Driver** after ride completion

### Driver Workflow

1. **Login** to driver portal
2. **View Available Scheduled Rides** - See pending requests
3. **Accept/Reject** ride requests
4. **Start Ride** when picking up customer
5. **Complete Ride** when reaching destination
6. **View Earnings** and trip history

## 📊 Database Schema

Main tables in the system:

- `users` - Authentication and user roles
- `customers` - Customer information
- `drivers` - Driver information
- `vehicles` - Vehicle details
- `vehicle_types` - Vehicle categories (Economy, SUV, Luxury)
- `locations` - Pickup/dropoff locations
- `routes` - Route distance and time
- `bookings` - All ride bookings
- `payments` - Payment transactions
- `reviews` - Customer ratings and comments
- `system_logs` - Activity logs

## 🐛 Troubleshooting

### Common Issues and Solutions

| Issue | Solution |
|-------|----------|
| **Can't connect to database** | Check MySQL is running and credentials in `db.py` are correct |
| **Module not found errors** | Run `pip install -r requirements.txt` |
| **Port 5000 already in use** | Run `python app.py -p 5001` or close other Flask apps |
| **Template not found** | Ensure all HTML files are in `templates/` folder |
| **Static files not loading** | Check CSS/JS files are in `static/` folder |

### Debug Mode

To enable debug mode for development, change in `app.py`:

if __name__ == "__main__":
    app.run(debug=True)  # Debug mode ON

## 📝 API Endpoints

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/api/estimate_fare` | GET | Calculate fare for route+vehicle type |
| `/search` | POST | Search available vehicles |

## 🤝 Contributing

Feel free to contribute to this project:

1. Fork the repository
2. Create a feature branch
3. Commit your changes
4. Push to the branch
5. Open a Pull Request

## 📄 License

This project is for educational purposes.

## 👨‍💻 Author

- Muzzammil Ahmed
- Email: m89015294@gmail.com

## 🙏 Acknowledgments

- Flask Framework
- MySQL Database
- FontAwesome for icons
- Google Fonts (Syne & DM Mono)

## 📞 Support

For any issues or questions:

- Contact via email
- Check troubleshooting section above


**Happy Coding! 🎉**
