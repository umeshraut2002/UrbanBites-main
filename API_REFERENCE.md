# UrbanBites API Reference

## API Gateway (Port 4000)

All requests go through the API Gateway at `http://localhost:4000`

### Authentication Headers

```
Authorization: Bearer <JWT_TOKEN>
Content-Type: application/json
```

---

## 🔐 Auth Service (Internal Port 5001)

### Register User
```
POST /api/auth/register
Content-Type: application/json

{
  "name": "John Doe",
  "email": "john@example.com",
  "password": "password123"
}

Response: { token, userId, message }
```

### Login User
```
POST /api/auth/login
Content-Type: application/json

{
  "email": "john@example.com",
  "password": "password123"
}

Response: { token, userId, message }
```

---

## 👤 User Service (Internal Port 5002)

### Get User Profile
```
GET /api/users/:userId
Authorization: Bearer <token>

Response: { _id, userId, name, email, phone, address, preferences }
```

### Create/Update User Profile
```
POST /api/users
Authorization: Bearer <token>
Content-Type: application/json

{
  "userId": "user123",
  "name": "John Doe",
  "email": "john@example.com",
  "phone": "+1234567890",
  "address": {
    "street": "123 Main St",
    "city": "New York",
    "state": "NY",
    "postalCode": "10001",
    "country": "USA"
  },
  "preferences": {
    "deliveryInstructions": "Ring bell twice",
    "favoriteCuisine": "Italian"
  }
}

Response: { _id, userId, name, email, ... }
```

### Delete User Profile
```
DELETE /api/users/:userId
Authorization: Bearer <token>

Response: Status 204
```

---

## 🏪 Restaurant Service (Internal Port 5003)

### Get All Restaurants
```
GET /api/restaurants
(No auth required for GET)

Response: [ { _id, name, address, rating, cuisine } ]
```

### Get Single Restaurant
```
GET /api/restaurants/:id
(No auth required)

Response: { _id, name, address, rating, cuisine, phone, description }
```

### Search Restaurants
```
GET /api/restaurants/search?q=query
(No auth required)

Response: [ { matching restaurants } ]
```

### Create Restaurant (Protected)
```
POST /api/restaurants
Authorization: Bearer <token>

{
  "name": "Pizza Palace",
  "address": "456 Oak Ave",
  "rating": 4.5,
  "cuisine": "Italian",
  "phone": "+1234567890",
  "description": "Best pizzas in town"
}

Response: { _id, name, address, ... }
```

### Update Restaurant
```
PUT /api/restaurants/:id
Authorization: Bearer <token>

{ updated fields }

Response: { _id, name, ... }
```

### Delete Restaurant
```
DELETE /api/restaurants/:id
Authorization: Bearer <token>

Response: Status 204
```

---

## 📋 Menu Service (Internal Port 5004)

### Get Menu Items by Restaurant
```
GET /api/menu/restaurant/:restaurantId
(No auth required)

Response: [ { _id, name, description, price, category, available } ]
```

### Create Menu Item
```
POST /api/menu
Authorization: Bearer <token>

{
  "restaurantId": "rest123",
  "name": "Margherita Pizza",
  "description": "Classic pizza with tomato and mozzarella",
  "price": 12.99,
  "category": "Pizza",
  "available": true
}

Response: { _id, restaurantId, name, price, ... }
```

### Update Menu Item
```
PUT /api/menu/:id
Authorization: Bearer <token>

{ updated fields }

Response: { _id, name, price, ... }
```

### Delete Menu Item
```
DELETE /api/menu/:id
Authorization: Bearer <token>

Response: Status 204
```

---

## 🛒 Cart Service (Internal Port 5005)

### Get Cart
```
GET /api/cart/:userId
Authorization: Bearer <token>

Response: { _id, userId, items: [ { menuItemId, quantity, restaurantId } ] }
```

### Add Item to Cart
```
POST /api/cart/:userId
Authorization: Bearer <token>

{
  "menuItemId": "item123",
  "quantity": 2,
  "restaurantId": "rest123"
}

Response: { _id, userId, items: [ ... ] }
```

### Remove Item from Cart
```
DELETE /api/cart/:userId/item/:menuItemId
Authorization: Bearer <token>

Response: { _id, userId, items: [ ... ] }
```

### Clear Cart
```
DELETE /api/cart/:userId
Authorization: Bearer <token>

Response: { _id, userId, items: [] }
```

---

## 📦 Order Service (Internal Port 5006)

### Create Order
```
POST /api/orders
Authorization: Bearer <token>

{
  "userId": "user123",
  "restaurantId": "rest123",
  "items": [
    { "menuItemId": "item1", "name": "Pizza", "quantity": 2, "price": 12.99 }
  ],
  "total": 25.98,
  "deliveryAddress": {
    "street": "789 Pine St",
    "city": "New York",
    "state": "NY"
  }
}

Response: { _id, userId, status: "pending", total, items, createdAt }
```

### Get Order by ID
```
GET /api/orders/:orderId
Authorization: Bearer <token>

Response: { _id, userId, status, total, items, deliveryAddress, ... }
```

### Get User's Orders
```
GET /api/orders/user/:userId
Authorization: Bearer <token>

Response: [ { _id, status, total, createdAt }, ... ]
```

### Update Order Status
```
PATCH /api/orders/:orderId/status
Authorization: Bearer <token>

{ "status": "confirmed" }

Status options: pending, confirmed, preparing, out-for-delivery, delivered, cancelled

Response: { _id, userId, status, ... }
```

---

## 💳 Payment Service (Internal Port 5007)

### Process Payment
```
POST /api/payments
Authorization: Bearer <token>

{
  "orderId": "order123",
  "userId": "user123",
  "amount": 25.98,
  "currency": "USD",
  "provider": "stripe"
}

Response: { _id, orderId, status: "completed", amount, transactionId }
```

### Get Payment by Order
```
GET /api/payments/order/:orderId
Authorization: Bearer <token>

Response: { _id, orderId, amount, status, transactionId, ... }
```

---

## 🚚 Delivery Service (Internal Port 5008)

### Schedule Delivery
```
POST /api/delivery
Authorization: Bearer <token>

{
  "orderId": "order123",
  "driver": {
    "name": "John Driver",
    "vehicle": "Honda Civic",
    "contact": "+1234567890"
  },
  "location": { "lat": 40.7128, "lng": -74.0060 },
  "etaMinutes": 30
}

Response: { _id, orderId, status: "assigned", driver, ... }
```

### Track Delivery
```
GET /api/delivery/order/:orderId
Authorization: Bearer <token>

Response: { _id, orderId, status, driver, location, etaMinutes }
```

### Update Delivery Status
```
PATCH /api/delivery/order/:orderId
Authorization: Bearer <token>

{
  "status": "en-route",
  "location": { "lat": 40.7130, "lng": -74.0065 }
}

Status options: assigned, picked-up, en-route, delivered, cancelled

Response: { _id, orderId, status, ... }
```

---

## 🔔 Notification Service (Internal Port 5009)

### Send Notification
```
POST /api/notifications
Authorization: Bearer <token>

{
  "userId": "user123",
  "message": "Your order has been confirmed",
  "type": "order"
}

Types: order, payment, delivery, promotion

Response: { _id, userId, message, type, read: false, createdAt }
```

### Get User Notifications
```
GET /api/notifications/user/:userId
Authorization: Bearer <token>

Response: [ { _id, message, type, read, createdAt }, ... ]
```

### Mark Notification as Read
```
PATCH /api/notifications/:notificationId/read
Authorization: Bearer <token>

Response: { _id, userId, message, read: true, ... }
```

---

## ⭐ Review Service (Internal Port 5010)

### Create Review
```
POST /api/reviews
Authorization: Bearer <token>

{
  "restaurantId": "rest123",
  "userId": "user123",
  "rating": 5,
  "comment": "Excellent food and service!"
}

Response: { _id, restaurantId, userId, rating, comment, approved: true }
```

### Get Reviews by Restaurant
```
GET /api/reviews/restaurant/:restaurantId
(No auth required)

Response: [ { _id, userId, rating, comment, createdAt }, ... ]
```

### Get User's Reviews
```
GET /api/reviews/user/:userId
Authorization: Bearer <token>

Response: [ { _id, restaurantId, rating, comment }, ... ]
```

---

## 📊 Error Responses

All services return error responses in this format:

```json
{
  "message": "Error description",
  "statusCode": 400
}
```

### Common Status Codes

- `200` - OK
- `201` - Created
- `204` - No Content
- `400` - Bad Request
- `401` - Unauthorized
- `404` - Not Found
- `500` - Server Error

---

## 🔄 API Flow Example

### Complete User Journey

1. **Register**
   ```
   POST /api/auth/register
   → Get JWT token and userId
   ```

2. **View Restaurants**
   ```
   GET /api/restaurants
   (No auth needed)
   ```

3. **View Menu**
   ```
   GET /api/menu/restaurant/:restaurantId
   (No auth needed)
   ```

4. **Add to Cart**
   ```
   POST /api/cart/:userId
   Authorization: Bearer <token>
   ```

5. **Place Order**
   ```
   POST /api/orders
   Authorization: Bearer <token>
   ```

6. **Process Payment**
   ```
   POST /api/payments
   Authorization: Bearer <token>
   ```

7. **Schedule Delivery**
   ```
   POST /api/delivery
   Authorization: Bearer <token>
   ```

8. **Track Delivery**
   ```
   GET /api/delivery/order/:orderId
   Authorization: Bearer <token>
   ```

9. **Leave Review**
   ```
   POST /api/reviews
   Authorization: Bearer <token>
   ```

---

## 🧪 Testing with cURL

### Register
```bash
curl -X POST http://localhost:4000/api/auth/register \
  -H "Content-Type: application/json" \
  -d '{"name":"John","email":"john@test.com","password":"pass123"}'
```

### Get Restaurants
```bash
curl http://localhost:4000/api/restaurants
```

### Get Menu
```bash
curl http://localhost:4000/api/menu/restaurant/rest123
```

### Add to Cart (with token)
```bash
curl -X POST http://localhost:4000/api/cart/user123 \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -d '{"menuItemId":"item1","quantity":2,"restaurantId":"rest123"}'
```

---

## 📌 Important Notes

1. **Authentication**: Most endpoints (except GET for public resources) require JWT token
2. **CORS**: Frontend can access API Gateway at port 4000
3. **Rate Limiting**: 120 requests per minute on API Gateway
4. **Database**: Each service has separate MongoDB database
5. **Timestamps**: All responses include `createdAt` and `updatedAt` (ISO 8601 format)

---

For more information, see README.md and QUICKSTART.md
