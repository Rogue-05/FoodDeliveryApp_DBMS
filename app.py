from flask import Flask, render_template, jsonify, request
import pymysql
pymysql.install_as_MySQLdb()

app = Flask(__name__)

# Database configuration
DB_CONFIG = {
    'host': 'localhost',
    'database': 'FoodDeliveryApp',
    'user': 'root',
    'password': 'Coding@123',  # Update with your MySQL password
    'charset': 'utf8mb4',
    'cursorclass': pymysql.cursors.DictCursor
}

def get_db_connection():
    try:
        conn = pymysql.connect(**DB_CONFIG)
        return conn
    except Exception as e:
        print(f"Error connecting to MySQL: {e}")
        return None

def update_order_total(cursor, order_id):
    """Helper function to recalculate and update order total"""
    try:
        cursor.execute("SELECT get_order_total(%s) AS total", (order_id,))
        total_result = cursor.fetchone()
        if total_result:
            total_amount = total_result.get('total') or 0
            # Update OrderTable
            cursor.execute("UPDATE OrderTable SET TotalAmount = %s WHERE OrderID = %s", 
                         (total_amount, order_id))
            # Update Payment if exists
            cursor.execute("UPDATE Payment SET Amount = %s WHERE OrderID = %s", 
                         (total_amount, order_id))
            return total_amount
        return 0
    except Exception as e:
        print(f"Error updating order total: {e}")
        return 0

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/api/<table>')
def get_table_data(table):
    conn = get_db_connection()
    if not conn:
        return jsonify({'error': 'Database connection failed'}), 500
    
    try:
        cursor = conn.cursor()
        cursor.execute(f"SELECT * FROM {table}")
        data = cursor.fetchall()
        cursor.close()
        conn.close()
        return jsonify(data)
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/orders/details')
def get_order_details():
    conn = get_db_connection()
    if not conn:
        return jsonify({'error': 'Database connection failed'}), 500
    
    try:
        cursor = conn.cursor()
        query = """
            SELECT o.OrderID, o.OrderDateTime, o.TotalAmount, o.PaymentStatus, o.DeliveryStatus,
                   c.Name AS CustomerName, r.Name AS RestaurantName, d.Name AS AgentName
            FROM OrderTable o
            LEFT JOIN Customer c ON o.CustomerID = c.CustomerID
            LEFT JOIN Restaurant r ON o.RestaurantID = r.RestaurantID
            LEFT JOIN DeliveryAgent d ON o.DeliveryAgentID = d.AgentID
            ORDER BY o.OrderDateTime DESC
        """
        cursor.execute(query)
        data = cursor.fetchall()
        cursor.close()
        conn.close()
        return jsonify(data)
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/orders/<order_id>/items')
def get_order_items(order_id):
    conn = get_db_connection()
    if not conn:
        return jsonify({'error': 'Database connection failed'}), 500
    
    try:
        cursor = conn.cursor()
        query = """
            SELECT od.Quantity, od.SpecialInstructions, m.Name AS ItemName, m.Price
            FROM OrderDetails od
            JOIN MenuItem m ON od.ItemID = m.ItemID
            WHERE od.OrderID = %s
        """
        cursor.execute(query, (order_id,))
        data = cursor.fetchall()
        cursor.close()
        conn.close()
        return jsonify(data)
    except Exception as e:
        return jsonify({'error': str(e)}), 500

# Routes using STORED PROCEDURES
@app.route('/api/procedures/place-order', methods=['POST'])
def place_order():
    """Uses PlaceOrder stored procedure and updates order total"""
    conn = get_db_connection()
    if not conn:
        return jsonify({'error': 'Database connection failed'}), 500
    
    try:
        data = request.json
        cust_id = data.get('customerId')
        rest_id = data.get('restaurantId')
        agent_id = data.get('agentId')
        
        cursor = conn.cursor()
        # Call the procedure
        cursor.callproc('PlaceOrder', [cust_id, rest_id, agent_id])
        result = cursor.fetchall()
        
        # Get the new order ID - the procedure creates the order, so get the most recent one for this customer
        # Or better: get it from the result if available
        order_id = None
        if result and len(result) > 0:
            # The procedure returns: Order Created, Total Amount
            # Try to get order ID from result or find the latest order for this customer
            try:
                # Get the most recent order for this customer
                cursor.execute("""
                    SELECT OrderID FROM OrderTable 
                    WHERE CustomerID = %s 
                    ORDER BY OrderID DESC 
                    LIMIT 1
                """, (cust_id,))
                latest_order = cursor.fetchone()
                if latest_order:
                    order_id = latest_order.get('OrderID')
            except:
                pass
        
        # If we have order ID, update the TotalAmount using helper function
        if order_id:
            total_amount = update_order_total(cursor, order_id)
        
        conn.commit()
        cursor.close()
        conn.close()
        
        return jsonify({'success': True, 'data': result[0] if result else {}, 'message': 'Order placed and total calculated'})
    except Exception as e:
        if conn:
            conn.rollback()
        return jsonify({'error': str(e)}), 500

@app.route('/api/procedures/customer-orders/<int:cust_id>')
def get_customer_orders(cust_id):
    """Uses GetCustomerOrders stored procedure"""
    conn = get_db_connection()
    if not conn:
        return jsonify({'error': 'Database connection failed'}), 500
    
    try:
        cursor = conn.cursor()
        cursor.callproc('GetCustomerOrders', [cust_id])
        result = cursor.fetchall()
        cursor.close()
        conn.close()
        return jsonify(result)
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/procedures/update-delivery-status', methods=['POST'])
def update_delivery_status():
    """Uses UpdateDeliveryStatus stored procedure"""
    conn = get_db_connection()
    if not conn:
        return jsonify({'error': 'Database connection failed'}), 500
    
    try:
        data = request.json
        order_id = data.get('orderId')
        new_status = data.get('status')
        
        if not order_id or not new_status:
            return jsonify({'error': 'Order ID and status are required'}), 400
        
        cursor = conn.cursor()
        # Use direct SQL to ensure only the specific order is updated
        # This is safer than callproc which might have issues with pymysql
        query = "UPDATE OrderTable SET DeliveryStatus = %s WHERE OrderID = %s"
        cursor.execute(query, (new_status, order_id))
        
        # Get rowcount before commit
        rows_affected = cursor.rowcount
        
        # Verify that exactly one row was affected
        if rows_affected == 0:
            conn.rollback()
            cursor.close()
            conn.close()
            return jsonify({'error': f'Order ID {order_id} not found'}), 404
        elif rows_affected > 1:
            conn.rollback()
            cursor.close()
            conn.close()
            return jsonify({'error': f'Multiple orders updated! This should not happen. Rows affected: {rows_affected}'}), 500
        
        conn.commit()
        cursor.close()
        conn.close()
        
        return jsonify({'success': True, 'message': f'Delivery status updated for order {order_id}', 'rowsAffected': rows_affected})
    except Exception as e:
        if conn:
            conn.rollback()
            if 'cursor' in locals():
                cursor.close()
            conn.close()
        return jsonify({'error': str(e)}), 500

# Routes using FUNCTIONS
@app.route('/api/functions/order-total/<int:order_id>')
def get_order_total(order_id):
    """Uses get_order_total function"""
    conn = get_db_connection()
    if not conn:
        return jsonify({'error': 'Database connection failed'}), 500
    
    try:
        cursor = conn.cursor()
        cursor.execute("SELECT get_order_total(%s) AS total", (order_id,))
        result = cursor.fetchone()
        cursor.close()
        conn.close()
        return jsonify({'orderId': order_id, 'total': float(result['total']) if result else 0})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/functions/restaurant-rating/<int:rest_id>')
def get_restaurant_rating(rest_id):
    """Uses get_restaurant_rating function"""
    conn = get_db_connection()
    if not conn:
        return jsonify({'error': 'Database connection failed'}), 500
    
    try:
        cursor = conn.cursor()
        cursor.execute("SELECT get_restaurant_rating(%s) AS rating", (rest_id,))
        result = cursor.fetchone()
        cursor.close()
        conn.close()
        return jsonify({'restaurantId': rest_id, 'rating': float(result['rating']) if result else 0})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

# Routes for INSERTING data (triggers will fire automatically)
@app.route('/api/add/customer', methods=['POST'])
def add_customer():
    """Add customer - triggers will fire if needed"""
    conn = get_db_connection()
    if not conn:
        return jsonify({'error': 'Database connection failed'}), 500
    
    try:
        data = request.json
        cursor = conn.cursor()
        query = """
            INSERT INTO Customer (Name, PhoneNumber, Email, Address, Password, ProfileDetails)
            VALUES (%s, %s, %s, %s, %s, %s)
        """
        cursor.execute(query, (
            data.get('name'),
            data.get('phoneNumber'),
            data.get('email'),
            data.get('address'),
            data.get('password'),
            data.get('profileDetails')
        ))
        conn.commit()
        customer_id = cursor.lastrowid
        cursor.close()
        conn.close()
        return jsonify({'success': True, 'customerId': customer_id})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/add/restaurant', methods=['POST'])
def add_restaurant():
    """Add restaurant"""
    conn = get_db_connection()
    if not conn:
        return jsonify({'error': 'Database connection failed'}), 500
    
    try:
        data = request.json
        cursor = conn.cursor()
        query = """
            INSERT INTO Restaurant (Name, Location, Cuisine, ContactInfo, LoginCredentials)
            VALUES (%s, %s, %s, %s, %s)
        """
        cursor.execute(query, (
            data.get('name'),
            data.get('location'),
            data.get('cuisine'),
            data.get('contactInfo'),
            data.get('loginCredentials')
        ))
        conn.commit()
        restaurant_id = cursor.lastrowid
        cursor.close()
        conn.close()
        return jsonify({'success': True, 'restaurantId': restaurant_id})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/add/menu-item', methods=['POST'])
def add_menu_item():
    """Add menu item"""
    conn = get_db_connection()
    if not conn:
        return jsonify({'error': 'Database connection failed'}), 500
    
    try:
        data = request.json
        cursor = conn.cursor()
        query = """
            INSERT INTO MenuItem (Name, Description, Price, AvailabilityStatus, RestaurantID)
            VALUES (%s, %s, %s, %s, %s)
        """
        cursor.execute(query, (
            data.get('name'),
            data.get('description'),
            data.get('price'),
            data.get('availabilityStatus', 1),
            data.get('restaurantId')
        ))
        conn.commit()
        item_id = cursor.lastrowid
        cursor.close()
        conn.close()
        return jsonify({'success': True, 'itemId': item_id})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/add/order-details', methods=['POST'])
def add_order_details():
    """Add order details - check_order_quantity trigger will fire, then update order total"""
    conn = get_db_connection()
    if not conn:
        return jsonify({'error': 'Database connection failed'}), 500
    
    try:
        data = request.json
        order_id = data.get('orderId')
        
        if not order_id:
            return jsonify({'error': 'Order ID is required'}), 400
        
        cursor = conn.cursor()
        # Insert order detail (trigger check_order_quantity will validate quantity)
        query = """
            INSERT INTO OrderDetails (OrderID, ItemID, Quantity, SpecialInstructions)
            VALUES (%s, %s, %s, %s)
        """
        cursor.execute(query, (
            order_id,
            data.get('itemId'),
            data.get('quantity'),
            data.get('specialInstructions')
        ))
        
        # Recalculate order total using helper function
        total_amount = update_order_total(cursor, order_id)
        
        conn.commit()
        cursor.close()
        conn.close()
        return jsonify({'success': True, 'message': 'Order detail added and total updated', 'totalAmount': total_amount})
    except Exception as e:
        if conn:
            conn.rollback()
        return jsonify({'error': str(e)}), 500

@app.route('/api/add/review', methods=['POST'])
def add_review():
    """Add review"""
    conn = get_db_connection()
    if not conn:
        return jsonify({'error': 'Database connection failed'}), 500
    
    try:
        data = request.json
        cursor = conn.cursor()
        query = """
            INSERT INTO Review (Rating, Comments, CustomerID, RestaurantID, ItemID)
            VALUES (%s, %s, %s, %s, %s)
        """
        cursor.execute(query, (
            data.get('rating'),
            data.get('comments'),
            data.get('customerId'),
            data.get('restaurantId'),
            data.get('itemId')
        ))
        conn.commit()
        review_id = cursor.lastrowid
        cursor.close()
        conn.close()
        return jsonify({'success': True, 'reviewId': review_id})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/add/payment', methods=['POST'])
def add_payment():
    """Add payment - after_payment_insert trigger will update PaymentStatus, also sync order total"""
    conn = get_db_connection()
    if not conn:
        return jsonify({'error': 'Database connection failed'}), 500
    
    try:
        data = request.json
        order_id = data.get('orderId')
        payment_method = data.get('paymentMethod')
        amount = data.get('amount')
        status = data.get('status')
        
        if not order_id or not payment_method or not amount or not status:
            return jsonify({'error': 'All payment fields are required'}), 400
        
        cursor = conn.cursor()
        
        # Check if payment already exists for this order
        cursor.execute("SELECT PaymentID FROM Payment WHERE OrderID = %s", (order_id,))
        existing_payment = cursor.fetchone()
        
        if existing_payment:
            # Update existing payment
            cursor.execute("""
                UPDATE Payment 
                SET PaymentMethod = %s, Amount = %s, Status = %s, TransactionTime = NOW()
                WHERE OrderID = %s
            """, (payment_method, amount, status, order_id))
        else:
            # Insert new payment (trigger after_payment_insert will update PaymentStatus if successful)
            cursor.execute("""
                INSERT INTO Payment (PaymentMethod, Amount, Status, OrderID)
                VALUES (%s, %s, %s, %s)
            """, (payment_method, amount, status, order_id))
        
        # Ensure order total is synced using helper function
        calculated_total = update_order_total(cursor, order_id)
        
        # Trigger will update PaymentStatus if status is 'Successful'
        # But we should also handle it explicitly
        if status == 'Successful':
            cursor.execute("UPDATE OrderTable SET PaymentStatus = 'Paid' WHERE OrderID = %s", (order_id,))
        
        conn.commit()
        payment_id = cursor.lastrowid if not existing_payment else existing_payment.get('PaymentID')
        cursor.close()
        conn.close()
        return jsonify({'success': True, 'paymentId': payment_id, 'message': 'Payment processed and order updated'})
    except Exception as e:
        if conn:
            conn.rollback()
        return jsonify({'error': str(e)}), 500

@app.route('/api/delete/order-details', methods=['POST'])
def delete_order_details():
    """Delete order detail and recalculate order total"""
    conn = get_db_connection()
    if not conn:
        return jsonify({'error': 'Database connection failed'}), 500
    
    try:
        data = request.json
        order_id = data.get('orderId')
        item_id = data.get('itemId')
        
        if not order_id or not item_id:
            return jsonify({'error': 'Order ID and Item ID are required'}), 400
        
        cursor = conn.cursor()
        # Delete the order detail
        cursor.execute("DELETE FROM OrderDetails WHERE OrderID = %s AND ItemID = %s", 
                      (order_id, item_id))
        
        if cursor.rowcount == 0:
            conn.rollback()
            cursor.close()
            conn.close()
            return jsonify({'error': 'Order detail not found'}), 404
        
        # Recalculate order total
        total_amount = update_order_total(cursor, order_id)
        
        conn.commit()
        cursor.close()
        conn.close()
        return jsonify({'success': True, 'message': 'Order detail deleted and total updated', 'totalAmount': total_amount})
    except Exception as e:
        if conn:
            conn.rollback()
        return jsonify({'error': str(e)}), 500

@app.route('/api/add/delivery-agent', methods=['POST'])
def add_delivery_agent():
    """Add delivery agent"""
    conn = get_db_connection()
    if not conn:
        return jsonify({'error': 'Database connection failed'}), 500
    
    try:
        data = request.json
        cursor = conn.cursor()
        query = """
            INSERT INTO DeliveryAgent (Name, PhoneNumber, Address, SupervisorID, LoginCredentials)
            VALUES (%s, %s, %s, %s, %s)
        """
        cursor.execute(query, (
            data.get('name'),
            data.get('phoneNumber'),
            data.get('address'),
            data.get('supervisorId'),
            data.get('loginCredentials')
        ))
        conn.commit()
        agent_id = cursor.lastrowid
        cursor.close()
        conn.close()
        return jsonify({'success': True, 'agentId': agent_id})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

# Get dropdown options
@app.route('/api/options/customers')
def get_customers_options():
    conn = get_db_connection()
    if not conn:
        return jsonify({'error': 'Database connection failed'}), 500
    try:
        cursor = conn.cursor()
        cursor.execute("SELECT CustomerID, Name FROM Customer")
        data = cursor.fetchall()
        cursor.close()
        conn.close()
        return jsonify(data)
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/options/restaurants')
def get_restaurants_options():
    conn = get_db_connection()
    if not conn:
        return jsonify({'error': 'Database connection failed'}), 500
    try:
        cursor = conn.cursor()
        cursor.execute("SELECT RestaurantID, Name FROM Restaurant")
        data = cursor.fetchall()
        cursor.close()
        conn.close()
        return jsonify(data)
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/options/menu-items')
def get_menu_items_options():
    conn = get_db_connection()
    if not conn:
        return jsonify({'error': 'Database connection failed'}), 500
    try:
        cursor = conn.cursor()
        cursor.execute("SELECT ItemID, Name, Price, RestaurantID FROM MenuItem WHERE AvailabilityStatus = 1")
        data = cursor.fetchall()
        cursor.close()
        conn.close()
        return jsonify(data)
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/options/delivery-agents')
def get_delivery_agents_options():
    conn = get_db_connection()
    if not conn:
        return jsonify({'error': 'Database connection failed'}), 500
    try:
        cursor = conn.cursor()
        cursor.execute("SELECT AgentID, Name FROM DeliveryAgent")
        data = cursor.fetchall()
        cursor.close()
        conn.close()
        return jsonify(data)
    except Exception as e:
        return jsonify({'error': str(e)}), 500

if __name__ == '__main__':
    app.run(debug=True, port=5000)

