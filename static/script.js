// Tab switching
document.querySelectorAll('.tab-btn').forEach(btn => {
    btn.addEventListener('click', () => {
        const tabName = btn.dataset.tab;
        
        // Update active tab button
        document.querySelectorAll('.tab-btn').forEach(b => b.classList.remove('active'));
        btn.classList.add('active');
        
        // Update active tab content
        document.querySelectorAll('.tab-content').forEach(content => {
            content.classList.remove('active');
        });
        document.getElementById(tabName).classList.add('active');
        
        // Load data for the selected tab
        loadTableData(tabName);
    });
});

// Load data for a specific table
async function loadTableData(tableName) {
    const tableMap = {
        'customers': { table: 'Customer', element: 'customers-table', columns: ['CustomerID', 'Name', 'Email', 'PhoneNumber', 'Address'] },
        'restaurants': { table: 'Restaurant', element: 'restaurants-table', columns: ['RestaurantID', 'Name', 'Location', 'Cuisine', 'ContactInfo'] },
        'menu-items': { table: 'MenuItem', element: 'menu-items-table', columns: ['ItemID', 'Name', 'Description', 'Price', 'AvailabilityStatus', 'RestaurantID'] },
        'orders': { table: 'orders/details', element: 'orders-table', columns: ['OrderID', 'OrderDateTime', 'CustomerName', 'RestaurantName', 'TotalAmount', 'PaymentStatus', 'DeliveryStatus', 'AgentName'] },
        'delivery-agents': { table: 'DeliveryAgent', element: 'delivery-agents-table', columns: ['AgentID', 'Name', 'PhoneNumber', 'Address', 'SupervisorID'] },
        'payments': { table: 'Payment', element: 'payments-table', columns: ['PaymentID', 'OrderID', 'PaymentMethod', 'Amount', 'Status', 'TransactionTime'] },
        'reviews': { table: 'Review', element: 'reviews-table', columns: ['ReviewID', 'Rating', 'Comments', 'CustomerID', 'RestaurantID', 'ItemID', 'ReviewDate'] }
    };
    
    const config = tableMap[tableName];
    if (!config) return;
    
    const tbody = document.querySelector(`#${config.element} tbody`);
    tbody.innerHTML = '<tr><td colspan="100%" style="text-align: center; padding: 20px;">Loading...</td></tr>';
    
    try {
        const url = tableName === 'orders' ? '/api/orders/details' : `/api/${config.table}`;
        const response = await fetch(url);
        const data = await response.json();
        
        if (data.error) {
            tbody.innerHTML = `<tr><td colspan="100%" style="text-align: center; padding: 20px; color: red;">Error: ${data.error}</td></tr>`;
            return;
        }
        
        tbody.innerHTML = '';
        
        if (data.length === 0) {
            tbody.innerHTML = '<tr><td colspan="100%" style="text-align: center; padding: 20px;">No data available</td></tr>';
            return;
        }
        
        data.forEach(row => {
            const tr = document.createElement('tr');
            config.columns.forEach(col => {
                const td = document.createElement('td');
                let value = row[col] !== null && row[col] !== undefined ? row[col] : '-';
                
                // Format specific columns
                if (col === 'TotalAmount' || col === 'Price' || col === 'Amount') {
                    value = value !== '-' ? `$${parseFloat(value).toFixed(2)}` : '-';
                } else if (col === 'PaymentStatus' || col === 'DeliveryStatus') {
                    const statusClass = value.toLowerCase().replace(/\s+/g, '-');
                    td.innerHTML = `<span class="status-badge status-${statusClass}">${value}</span>`;
                    tr.appendChild(td);
                    return;
                } else if (col === 'AvailabilityStatus') {
                    if (value === 1 || value === true || value === '1') {
                        td.innerHTML = '<span class="available">Available</span>';
                    } else {
                        td.innerHTML = '<span class="unavailable">Unavailable</span>';
                    }
                    tr.appendChild(td);
                    return;
                } else if (col === 'Rating') {
                    td.innerHTML = `<span class="rating">${'★'.repeat(value || 0)}${'☆'.repeat(5 - (value || 0))}</span>`;
                    tr.appendChild(td);
                    return;
                } else if (col === 'OrderDateTime' || col === 'TransactionTime' || col === 'ReviewDate') {
                    if (value && value !== '-') {
                        const date = new Date(value);
                        value = date.toLocaleString();
                    }
                } else if (col === 'Comments' || col === 'Description' || col === 'Address' || col === 'ProfileDetails') {
                    if (value && value.length > 50) {
                        value = value.substring(0, 50) + '...';
                    }
                }
                
                td.textContent = value;
                tr.appendChild(td);
            });
            tbody.appendChild(tr);
        });
    } catch (error) {
        tbody.innerHTML = `<tr><td colspan="100%" style="text-align: center; padding: 20px; color: red;">Error loading data: ${error.message}</td></tr>`;
    }
}

// Toggle form visibility
function toggleForm(formId) {
    const form = document.getElementById(formId);
    if (form) {
        form.style.display = form.style.display === 'none' ? 'block' : 'none';
        if (form.style.display === 'block') {
            loadDropdownOptions(formId);
        }
    }
}

// Load dropdown options
async function loadDropdownOptions(formId) {
    const dropdowns = {
        'customer-select-order': '/api/options/customers',
        'customer-select-review': '/api/options/customers',
        'restaurant-select-order': '/api/options/restaurants',
        'restaurant-select-menu': '/api/options/restaurants',
        'restaurant-select-review': '/api/options/restaurants',
        'agent-select-order': '/api/options/delivery-agents',
        'menu-item-select': '/api/options/menu-items'
    };

    // Determine which dropdowns to refresh based on the form
    const formsToDropdowns = {
        'order-form': ['customer-select-order', 'restaurant-select-order', 'agent-select-order'],
        'order-details-form': ['menu-item-select'],
        'menu-item-form': ['restaurant-select-menu'],
        'review-form': ['customer-select-review', 'restaurant-select-review']
    };

    const dropdownsToLoad = formsToDropdowns[formId] || Object.keys(dropdowns);

    for (const selectId of dropdownsToLoad) {
        const url = dropdowns[selectId];
        if (!url) continue;
        
        const select = document.getElementById(selectId);
        if (select) {
            // Clear existing options except the first one (placeholder)
            const placeholder = select.options[0];
            select.innerHTML = '';
            if (placeholder) {
                select.appendChild(placeholder);
            }
            
            try {
                const response = await fetch(url);
                const data = await response.json();
                if (data && !data.error) {
                    data.forEach(item => {
                        const option = document.createElement('option');
                        if (selectId === 'menu-item-select') {
                            option.value = item.ItemID;
                            option.textContent = `${item.Name} - $${parseFloat(item.Price).toFixed(2)}`;
                        } else if (selectId.includes('customer')) {
                            option.value = item.CustomerID;
                            option.textContent = item.Name;
                        } else if (selectId.includes('restaurant')) {
                            option.value = item.RestaurantID;
                            option.textContent = item.Name;
                        } else if (selectId.includes('agent')) {
                            option.value = item.AgentID;
                            option.textContent = item.Name;
                        }
                        select.appendChild(option);
                    });
                }
            } catch (error) {
                console.error(`Error loading ${selectId}:`, error);
            }
        }
    }
}

// Refresh specific dropdown types
async function refreshDropdowns(dropdownTypes) {
    const dropdowns = {
        'customers': { url: '/api/options/customers', selectIds: ['customer-select-order', 'customer-select-review'] },
        'restaurants': { url: '/api/options/restaurants', selectIds: ['restaurant-select-order', 'restaurant-select-menu', 'restaurant-select-review'] },
        'agents': { url: '/api/options/delivery-agents', selectIds: ['agent-select-order'] },
        'menu-items': { url: '/api/options/menu-items', selectIds: ['menu-item-select'] }
    };

    for (const type of dropdownTypes) {
        const config = dropdowns[type];
        if (!config) continue;

        try {
            const response = await fetch(config.url);
            const data = await response.json();
            if (data && !data.error) {
                config.selectIds.forEach(selectId => {
                    const select = document.getElementById(selectId);
                    if (select) {
                        // Clear existing options except the first one (placeholder)
                        const placeholder = select.options[0];
                        select.innerHTML = '';
                        if (placeholder) {
                            select.appendChild(placeholder);
                        }
                        
                        data.forEach(item => {
                            const option = document.createElement('option');
                            if (selectId === 'menu-item-select') {
                                option.value = item.ItemID;
                                option.textContent = `${item.Name} - $${parseFloat(item.Price).toFixed(2)}`;
                            } else if (selectId.includes('customer')) {
                                option.value = item.CustomerID;
                                option.textContent = item.Name;
                            } else if (selectId.includes('restaurant')) {
                                option.value = item.RestaurantID;
                                option.textContent = item.Name;
                            } else if (selectId.includes('agent')) {
                                option.value = item.AgentID;
                                option.textContent = item.Name;
                            }
                            select.appendChild(option);
                        });
                    }
                });
            }
        } catch (error) {
            console.error(`Error refreshing ${type} dropdowns:`, error);
        }
    }
}

// Form submission handlers
document.addEventListener('DOMContentLoaded', () => {
    // Customer form
    document.getElementById('customer-form')?.addEventListener('submit', async (e) => {
        e.preventDefault();
        const formData = new FormData(e.target);
        const data = Object.fromEntries(formData);
        await submitForm('/api/add/customer', data, 'customers');
        // Refresh customer dropdowns after adding
        await refreshDropdowns(['customers']);
    });

    // Restaurant form
    document.getElementById('restaurant-form')?.addEventListener('submit', async (e) => {
        e.preventDefault();
        const formData = new FormData(e.target);
        const data = Object.fromEntries(formData);
        const result = await submitForm('/api/add/restaurant', data, 'restaurants');
        // Refresh restaurant dropdowns after adding (even if form is closed)
        if (result !== false) {
            await refreshDropdowns(['restaurants']);
        }
    });

    // Menu Item form
    document.getElementById('menu-item-form')?.addEventListener('submit', async (e) => {
        e.preventDefault();
        const formData = new FormData(e.target);
        const data = Object.fromEntries(formData);
        data.availabilityStatus = e.target.querySelector('[name="availabilityStatus"]').checked ? 1 : 0;
        await submitForm('/api/add/menu-item', data, 'menu-items');
        // Refresh menu item dropdowns after adding
        await refreshDropdowns(['menu-items']);
    });

    // Place Order (Procedure)
    document.getElementById('order-form')?.addEventListener('submit', async (e) => {
        e.preventDefault();
        const formData = new FormData(e.target);
        const data = {
            customerId: parseInt(formData.get('customerId')),
            restaurantId: parseInt(formData.get('restaurantId')),
            agentId: formData.get('agentId') ? parseInt(formData.get('agentId')) : null
        };
        await submitProcedure('/api/procedures/place-order', data, 'orders', 'Order placed successfully!');
    });

    // Order Details (Trigger)
    document.getElementById('order-details-form')?.addEventListener('submit', async (e) => {
        e.preventDefault();
        const formData = new FormData(e.target);
        const data = {
            orderId: parseInt(formData.get('orderId')),
            itemId: parseInt(formData.get('itemId')),
            quantity: parseInt(formData.get('quantity')),
            specialInstructions: formData.get('specialInstructions')
        };
        await submitForm('/api/add/order-details', data, 'orders', 'Order item added! (Trigger: check_order_quantity)');
    });

    // Update Delivery Status (Procedure)
    document.getElementById('update-status-form')?.addEventListener('submit', async (e) => {
        e.preventDefault();
        const formData = new FormData(e.target);
        const data = {
            orderId: parseInt(formData.get('orderId')),
            status: formData.get('status')
        };
        await submitProcedure('/api/procedures/update-delivery-status', data, 'orders', 'Status updated!');
    });

    // Delivery Agent form
    document.getElementById('agent-form')?.addEventListener('submit', async (e) => {
        e.preventDefault();
        const formData = new FormData(e.target);
        const data = Object.fromEntries(formData);
        if (data.supervisorId === '') data.supervisorId = null;
        await submitForm('/api/add/delivery-agent', data, 'delivery-agents');
        // Refresh agent dropdowns after adding
        await refreshDropdowns(['agents']);
    });

    // Payment form (Trigger)
    document.getElementById('payment-form')?.addEventListener('submit', async (e) => {
        e.preventDefault();
        const formData = new FormData(e.target);
        const data = {
            orderId: parseInt(formData.get('orderId')),
            paymentMethod: formData.get('paymentMethod'),
            amount: parseFloat(formData.get('amount')),
            status: formData.get('status')
        };
        await submitForm('/api/add/payment', data, 'payments', 'Payment added! (Trigger: after_payment_insert)');
    });

    // Get Order Total (Function)
    document.getElementById('order-total-form')?.addEventListener('submit', async (e) => {
        e.preventDefault();
        const formData = new FormData(e.target);
        const orderId = formData.get('orderId');
        try {
            const response = await fetch(`/api/functions/order-total/${orderId}`);
            const result = await response.json();
            const resultDiv = document.getElementById('order-total-result');
            if (result.error) {
                resultDiv.innerHTML = `<p style="color: red;">Error: ${result.error}</p>`;
            } else {
                resultDiv.innerHTML = `<h4>Order Total (Function: get_order_total)</h4><p><strong>Order ID:</strong> ${result.orderId}</p><p><strong>Total Amount:</strong> $${result.total.toFixed(2)}</p>`;
            }
        } catch (error) {
            document.getElementById('order-total-result').innerHTML = `<p style="color: red;">Error: ${error.message}</p>`;
        }
    });

    // Review form
    document.getElementById('review-form')?.addEventListener('submit', async (e) => {
        e.preventDefault();
        const formData = new FormData(e.target);
        const data = {
            customerId: parseInt(formData.get('customerId')),
            restaurantId: formData.get('restaurantId') ? parseInt(formData.get('restaurantId')) : null,
            itemId: formData.get('itemId') ? parseInt(formData.get('itemId')) : null,
            rating: parseInt(formData.get('rating')),
            comments: formData.get('comments')
        };
        await submitForm('/api/add/review', data, 'reviews');
    });

    // Get Restaurant Rating (Function)
    document.getElementById('restaurant-rating-form')?.addEventListener('submit', async (e) => {
        e.preventDefault();
        const formData = new FormData(e.target);
        const restaurantId = formData.get('restaurantId');
        try {
            const response = await fetch(`/api/functions/restaurant-rating/${restaurantId}`);
            const result = await response.json();
            const resultDiv = document.getElementById('restaurant-rating-result');
            if (result.error) {
                resultDiv.innerHTML = `<p style="color: red;">Error: ${result.error}</p>`;
            } else {
                const stars = '★'.repeat(Math.round(result.rating)) + '☆'.repeat(5 - Math.round(result.rating));
                resultDiv.innerHTML = `<h4>Restaurant Rating (Function: get_restaurant_rating)</h4><p><strong>Restaurant ID:</strong> ${result.restaurantId}</p><p><strong>Average Rating:</strong> ${result.rating.toFixed(2)} ${stars}</p>`;
            }
        } catch (error) {
            document.getElementById('restaurant-rating-result').innerHTML = `<p style="color: red;">Error: ${error.message}</p>`;
        }
    });

    // Get Customer Orders (Procedure)
    document.getElementById('customer-orders-form')?.addEventListener('submit', async (e) => {
        e.preventDefault();
        const formData = new FormData(e.target);
        const customerId = formData.get('customerId');
        try {
            const response = await fetch(`/api/procedures/customer-orders/${customerId}`);
            const result = await response.json();
            const resultDiv = document.getElementById('customer-orders-result');
            if (result.error) {
                resultDiv.innerHTML = `<p style="color: red;">Error: ${result.error}</p>`;
            } else {
                let html = `<h4>Customer Orders (Procedure: GetCustomerOrders)</h4>`;
                if (result.length === 0) {
                    html += `<p>No orders found for this customer.</p>`;
                } else {
                    html += `<table><thead><tr><th>Order ID</th><th>Date/Time</th><th>Restaurant</th><th>Total</th><th>Status</th></tr></thead><tbody>`;
                    result.forEach(order => {
                        html += `<tr>
                            <td>${order.OrderID}</td>
                            <td>${new Date(order.OrderDateTime).toLocaleString()}</td>
                            <td>${order.Restaurant}</td>
                            <td>$${parseFloat(order.TotalAmount || 0).toFixed(2)}</td>
                            <td>${order.DeliveryStatus}</td>
                        </tr>`;
                    });
                    html += `</tbody></table>`;
                }
                resultDiv.innerHTML = html;
            }
        } catch (error) {
            document.getElementById('customer-orders-result').innerHTML = `<p style="color: red;">Error: ${error.message}</p>`;
        }
    });
});

// Generic form submission
async function submitForm(url, data, tableName, successMessage = null) {
    try {
        const response = await fetch(url, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(data)
        });
        const result = await response.json();
        
        if (result.error) {
            alert(`Error: ${result.error}`);
            return false;
        } else {
            alert(successMessage || 'Data added successfully!');
            document.querySelectorAll('.data-form').forEach(f => f.style.display = 'none');
            loadTableData(tableName);
            return true;
        }
    } catch (error) {
        alert(`Error: ${error.message}`);
        return false;
    }
}

// Procedure submission
async function submitProcedure(url, data, tableName, successMessage = null) {
    try {
        const response = await fetch(url, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(data)
        });
        const result = await response.json();
        
        if (result.error) {
            alert(`Error: ${result.error}`);
        } else {
            alert(successMessage || 'Operation completed successfully!');
            document.querySelectorAll('.data-form').forEach(f => f.style.display = 'none');
            loadTableData(tableName);
        }
    } catch (error) {
        alert(`Error: ${error.message}`);
    }
}

// Load initial data
loadTableData('customers');

