# Gym Management System

A comprehensive Web-based Gym Management application built with Django, designed to streamline operations for Admins, Trainers, and Members.

## 🚀 Recent Updates
- **Enhanced Attendance System**: Implemented strict marking windows based on trainer-assigned schedules and timezone-aware status tracking.
- **Robust Form Validations**: Added comprehensive HTML5 validations across 20+ forms (Admin, Trainer, User, Guest, Member) to ensure data integrity.
- **Improved UI Feedback**: Dynamic attendance buttons and status indicators based on real-time scheduling.

## 🛠️ Key Features

### Admin Module
- Manage Gym Packages and Memberships.
- Inventory management for Gym Products.
- View and filter attendance records across all users.
- Fee and payment management.

### Trainer Module
- Create and manage workout schedules for assigned members.
- Upload workout videos (YouTube integration).
- Design and update personalized Diet Plans.
- Manage profile and specialization details.

### User/Member Module
- Real-time attendance marking during scheduled time slots.
- Purchase products and gym packages.
- View assigned schedules, diet plans, and workout videos.
- Profile management and feedback system.

## 💻 Tech Stack
- **Backend**: Django (Python)
- **Frontend**: HTML5, Vanilla CSS, JavaScript
- **Database**: SQLite (Development)
- **Icons/Styles**: FontAwesome, Google Fonts, Owl Carousel

## ⚙️ Setup Instructions

1. **Clone the Repository**:
   ```bash
   git clone https://github.com/VishnuSuresh0204/Gym-Management.git
   cd "gym management"
   ```

2. **Virtual Environment**:
   ```bash
   python -m venv env
   .\env\Scripts\activate
   ```

3. **Install Dependencies**:
   ```bash
   pip install django
   ```

4. **Run Migrations**:
   ```bash
   python myproject/manage.py migrate
   ```

5. **Start Server**:
   ```bash
   python myproject/manage.py run_server
   ```

## 🔐 Validation Rules
The system enforces strict data entry rules:
- **Names**: 3-50 characters, letters and spaces only.
- **Phone**: 10 digits starting with 6-9.
- **Prices/Stock**: Non-negative numeric values.
- **File Uploads**: Restrictive image type checks (PNG, JPG, JPEG).
- **Attendance**: Marking allowed only within the scheduled window.

---
*Developed for efficient gym administration and member engagement.*
