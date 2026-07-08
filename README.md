# UrbanBites - Food Ordering Microservices Platform

A production-ready, scalable food ordering platform built with a modern microservices architecture. UrbanBites provides a comprehensive solution for restaurants, customers, and delivery partners with a responsive React frontend and robust Node.js backend services.

## 🏗️ Architecture

**Polyrepo Microservices Architecture** with 11 independent services:

```
API Gateway (Port 4000)
├── Auth Service (5001)
├── User Service (5002)
├── Restaurant Service (5003)
├── Menu Service (5004)
├── Cart Service (5005)
├── Order Service (5006)
├── Payment Service (5007)
├── Delivery Service (5008)
├── Notification Service (5009)
└── Review Service (5010)

Frontend (Port 3000) - React + Vite + Tailwind CSS
```

## 🚀 Technology Stack

### Backend Services
- **Runtime**: Node.js 24 (Alpine)
- **Framework**: Express.js
- **Database**: MongoDB Atlas (Cloud)
- **Authentication**: JWT (JSON Web Tokens)
- **Validation**: express-validator
- **Logging**: Morgan
- **CORS**: Enabled
- **API Gateway**: http-proxy-middleware with rate limiting

### Frontend
- **Framework**: React 18
- **Build Tool**: Vite
- **Styling**: Tailwind CSS
- **HTTP Client**: Axios
- **Routing**: React Router v6
- **State Management**: React Hooks

### DevOps
- **Containerization**: Docker
- **Orchestration**: Docker Compose
- **Database**: MongoDB 7.0

## 📋 Services Overview

| Service | Port | Purpose |
|---------|------|---------|
| API Gateway | 4000 | Central entry point, routing, rate limiting |
| Auth | 5001 | User registration, login, JWT token generation |
| User | 5002 | User profile management |
| Restaurant | 5003 | Restaurant CRUD operations |
| Menu | 5004 | Menu item management |
| Cart | 5005 | Shopping cart operations |
| Order | 5006 | Order creation and management |
| Payment | 5007 | Payment processing |
| Delivery | 5008 | Delivery tracking |
| Notification | 5009 | User notifications |
| Review | 5010 | Ratings and reviews |

## 🔧 Installation & Setup

### Prerequisites
- Node.js 24+
- Docker & Docker Compose
- MongoDB Atlas account (for cloud database)

### Option 1: Using Docker Compose (Recommended)

```bash
# Clone or navigate to the project
cd UrbanBites

# Build and start all services
docker-compose up --build

# Services will be available at:
# - Frontend: http://localhost:3000
# - API Gateway: http://localhost:4000
# - Individual services: http://localhost:5001-5010
```

### Option 2: Local Development Setup

1. **Setup MongoDB Atlas**
   - Create an account at https://www.mongodb.com/cloud/atlas
   - Create a cluster and get your connection string
   - Update `.env` files with your connection string

2. **Install Dependencies**
   ```bash
   # Install for each service
   cd auth-service && npm install
   cd ../user-service && npm install
   cd ../restaurant-service && npm install
   # ... repeat for all services
   
   cd ../frontend && npm install
   ```

3. **Create .env Files**
   Each service has an `.env.example`. Copy and customize:
   ```bash
   cp auth-service/.env.example auth-service/.env
   cp api-gateway/.env.example api-gateway/.env
   # ... repeat for all services
   ```

4. **Start Services**
   ```bash
   # Terminal 1: Auth Service
   cd auth-service && npm run dev
   
   # Terminal 2: API Gateway
   cd api-gateway && npm run dev
   
   # Terminal 3: Other services (similar)
   cd user-service && npm run dev
   
   # Terminal N: Frontend
   cd frontend && npm run dev
   ```

## 📝 Environment Variables

### MongoDB Connection
```env
MONGO_URI=mongodb+srv://<username>:<password>@cluster.mongodb.net/urbanbites-<service>?retryWrites=true&w=majority
```

### API Gateway
```env
PORT=4000
JWT_SECRET=your_secret_key_here
```

### Auth Service
```env
PORT=5001
MONGO_URI=mongodb+srv://...
JWT_SECRET=your_secret_key_here
```

## 🔐 Authentication

- JWT-based authentication
- Bearer token format: `Authorization: Bearer <token>`
- Open routes: `/api/auth`, GET `/api/restaurants`, GET `/api/menu`, GET `/api/reviews`
- Protected routes require valid JWT token

## 📚 API Endpoints

### Authentication
```
POST /api/auth/register - Register new user
POST /api/auth/login - Login user
```

### Restaurants
```
GET /api/restaurants - List all restaurants
GET /api/restaurants/:id - Get restaurant details
GET /api/restaurants/search?q=query - Search restaurants
```

### Menu
```
GET /api/menu/restaurant/:restaurantId - Get menu items
POST /api/menu - Add menu item (protected)
```

### Cart
```
GET /api/cart/:userId - Get user's cart
POST /api/cart/:userId - Add item to cart
DELETE /api/cart/:userId/item/:menuItemId - Remove item
DELETE /api/cart/:userId - Clear cart
```

### Orders
```
POST /api/orders - Create order
GET /api/orders/:orderId - Get order details
GET /api/orders/user/:userId - Get user's orders
PATCH /api/orders/:orderId/status - Update order status
```

### Other Services
- **Payments**: `POST /api/payments`, `GET /api/payments/order/:orderId`
- **Delivery**: `POST /api/delivery`, `GET /api/delivery/order/:orderId`
- **Notifications**: `GET /api/notifications/user/:userId`, `PATCH /api/notifications/:notificationId/read`
- **Reviews**: `POST /api/reviews`, `GET /api/reviews/restaurant/:restaurantId`

## 🎨 Frontend Features

- **User Authentication**: Register and login pages
- **Restaurant Discovery**: Browse and search restaurants
- **Menu Browsing**: View restaurant menus
- **Shopping Cart**: Add/remove items from cart
- **Order Management**: Place orders and track status
- **Order Tracking**: Real-time delivery tracking
- **Responsive Design**: Mobile-friendly Tailwind CSS UI

## 🧪 Testing the Application

1. **Access Frontend**: http://localhost:3000
2. **Register** a new account
3. **Browse** restaurants
4. **Add items** to cart
5. **Checkout** and place order
6. **Track** order status

## 📦 Project Structure

```
UrbanBites/
├── api-gateway/
├── auth-service/
├── cart-service/
├── delivery-service/
├── frontend/
├── menu-service/
├── notification-service/
├── order-service/
├── payment-service/
├── restaurant-service/
├── review-service/
├── user-service/
├── docker-compose.yml
└── README.md
```

## 🚀 Deployment

### Using Docker Compose
```bash
docker-compose up -d
```

### Using Kubernetes
- Convert docker-compose.yml to Kubernetes manifests
- Deploy using kubectl

### Cloud Platforms
- **AWS**: ECS, ECR, RDS MongoDB Atlas
- **GCP**: Cloud Run, Cloud Build
- **Azure**: Container Instances, Azure Container Registry

## 📊 Database Schema

Each service has its own MongoDB database with specific collections:
- **Auth**: Users (authentication records)
- **User**: UserProfiles
- **Restaurant**: Restaurants
- **Menu**: MenuItems
- **Cart**: CartItems
- **Order**: Orders
- **Payment**: Payments
- **Delivery**: Deliveries
- **Notification**: Notifications
- **Review**: Reviews

## 🔒 Security Features

- JWT token authentication
- Request validation with express-validator
- CORS enabled for cross-origin requests
- Rate limiting on API Gateway (120 requests/minute)
- Environment variable management
- Error handling middleware

## 📈 Performance Optimization

- Microservices for independent scaling
- API Gateway with caching potential
- MongoDB Atlas for global distribution
- Docker containers for quick deployment
- Vite for optimized frontend builds

## 🛠️ Troubleshooting

### MongoDB Connection Issues
- Verify MongoDB Atlas IP whitelist includes your machine
- Check connection string format
- Ensure username/password are correct

### Service Not Starting
- Check logs: `docker logs <container-name>`
- Verify port availability
- Ensure dependencies are installed

### Frontend Not Loading
- Clear browser cache
- Check API Gateway is running
- Verify frontend .env configuration

## 📚 Additional Resources

- [Node.js Documentation](https://nodejs.org)
- [Express.js Guide](https://expressjs.com)
- [MongoDB Atlas](https://www.mongodb.com/cloud/atlas)
- [React Documentation](https://react.dev)
- [Vite Documentation](https://vitejs.dev)
- [Tailwind CSS](https://tailwindcss.com)

## 📝 License

MIT License - Feel free to use this project for educational and commercial purposes.

## 👥 Contributing

Contributions are welcome! Please feel free to submit issues and pull requests.

## 📞 Support

For issues and questions, please create an issue in the repository.

---

**UrbanBites** - Making food delivery simple and scalable! 🍕🍔🍜
