# Food Delivery App - Database Management System

A comprehensive Database Management System for a Food Delivery Application with a modern web-based GUI.

## Features

- View all database tables (Customers, Restaurants, Menu Items, Orders, Delivery Agents, Payments, Reviews)
- Clean, modern UI with tabbed navigation
- Responsive design that works on all devices
- Real-time data display from your MySQL database

## Setup

1. Install Python dependencies:
```bash
pip install -r requirements.txt
```

2. Update database credentials in `app.py`:
   - Open `app.py`
   - Update the `DB_CONFIG` dictionary with your MySQL password:
   ```python
   DB_CONFIG = {
       'host': 'localhost',
       'database': 'FoodDeliveryApp',
       'user': 'root',
       'password': 'your_password_here'
   }
   ```

3. Run the application:
```bash
python app.py
```

4. Open your browser and navigate to:
```
http://localhost:5000
```

## Project Structure

```
project/
├── app.py                 # Flask backend application
├── schema_dump.sql        # Complete database schema (DDL, Triggers, Procedures, Functions)
├── queries.sql            # Example SQL queries (Nested, Joins, Aggregates)
├── PROJECT_REPORT.md      # Comprehensive project report
├── requirements.txt       # Python dependencies
├── README.md             # This file
├── templates/
│   └── index.html        # Frontend HTML
└── static/
    ├── style.css         # CSS styling
    └── script.js         # JavaScript functionality
```

## Documentation

- **PROJECT_REPORT.md** - Complete project report with all deliverables including:
  - ER Diagram
  - Relational Schema
  - DDL Commands
  - Triggers, Procedures, Functions
  - Code snippets
  - SQL queries

- **queries.sql** - Example queries demonstrating:
  - Nested queries
  - Join queries
  - Aggregate queries
  - Complex business logic queries

## Usage

- Click on any tab to view different database tables
- Data is automatically loaded when you switch tabs
- Use "+ Add" buttons to create new records
- Forms support all CRUD operations
- Stored procedures and functions are accessible through the UI
- Triggers automatically validate and update data

## Features

### Database Features
- **3 Triggers:** Automatic validation and status updates
- **3 Stored Procedures:** PlaceOrder, GetCustomerOrders, UpdateDeliveryStatus
- **2 Functions:** get_order_total, get_restaurant_rating
- **Foreign Key Constraints:** Ensure referential integrity
- **Automatic Calculations:** Order totals calculated automatically

### Application Features
- **CRUD Operations:** Full Create, Read, Update, Delete for all entities
- **Real-time Updates:** Data refreshes automatically
- **Form Validation:** Client-side and database-level validation
- **Responsive Design:** Works on desktop and mobile devices
- **Modern UI:** Clean, intuitive interface with status badges

## Report

See **PROJECT_REPORT.md** for complete documentation including:
- ER Diagram
- Relational Schema
- All SQL queries
- Code snippets
- Screenshot descriptions

