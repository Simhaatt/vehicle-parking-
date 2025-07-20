# 🚗 Vehicle Parking App - V1

## 📌 Project Overview
Vehicle Parking App - V1 is a multi-user web application developed as part of the **Modern Application Development I** course. It allows administrators to manage parking lots and users to reserve 4-wheeler parking spots in real-time. The system ensures an automated, smooth, and efficient parking experience.

---

## 🛠️ Tech Stack Used
- **Backend:** Flask
- **Frontend:** HTML, CSS, Bootstrap, Jinja2
- **Database:** SQLite (via SQLAlchemy ORM)
- **Charts:** matplotlib


---

## 👥 Roles and Core Functionalities

### 🧑‍💼 Admin (Superuser)
- Auto-created on DB initialization (no registration)
- Create, edit, delete parking lots (delete only if all spots are empty)
- Auto-generate parking spots based on `max_spots`
- View parking lot and spot status
- View parked vehicle details (when occupied)
- View all registered users
- View summary chart

### 👤 User
- Register and login
- Select a parking lot (spot auto-allocated by system)
- Mark spot as occupied when parking
- Mark spot as available when leaving
- View their own parking history and chart summary



## 🗃️ Database Schema Overview
All tables are created programmatically using SQLAlchemy.


- `User` - Registered users
- `ParkingLot` - Info about each lot (location, price, max_spots, etc.)
- `ParkingSpot` - Individual spots with status (`Available` or `Occupied`)
- `Reservation` - Tracks spot reservation details (timestamps, cost, etc.)



