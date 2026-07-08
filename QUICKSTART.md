# UrbanBites Project - Quick Start Guide

## ✅ Project Complete!

Your production-ready microservices food ordering platform is now fully generated with all 11 services, frontend, and Docker configuration.

## 📂 Project Structure

```
UrbanBites/
├── 🔐 auth-service/               (Port 5001) - User authentication & JWT
├── 👤 user-service/               (Port 5002) - User profiles
├── 🏪 restaurant-service/         (Port 5003) - Restaurant management
├── 📋 menu-service/               (Port 5004) - Menu items
├── 🛒 cart-service/               (Port 5005) - Shopping cart
├── 📦 order-service/              (Port 5006) - Orders
├── 💳 payment-service/            (Port 5007) - Payments
├── 🚚 delivery-service/           (Port 5008) - Delivery tracking
├── 🔔 notification-service/       (Port 5009) - Notifications
├── ⭐ review-service/             (Port 5010) - Reviews & ratings
├── 🌐 api-gateway/                (Port 4000) - Central gateway
├── ⚛️ frontend/                   (Port 3000) - React + Tailwind UI
├── 🐳 docker-compose.yml          - Full stack orchestration
├── 📖 README.md                   - Comprehensive documentation
└── .gitignore                     - Git configuration
```

## 🚀 Getting Started

### Quick Start with Docker (Recommended)

```bash
cd UrbanBites
docker-compose up --build
```

Then access:
- **Frontend**: http://localhost:3000
- **API Gateway**: http://localhost:4000
- **MongoDB**: mongodb://admin:password@localhost:27017

### Development Setup

1. Install dependencies for each service:
```bash
for dir in auth-service user-service restaurant-service menu-service cart-service order-service payment-service delivery-service notification-service review-service api-gateway; do
  cd $dir && npm install && cd ..
done
cd frontend && npm install && cd ..
```

2. Update MongoDB connection in `.env` files

3. Start services in separate terminals:
```bash
# Terminal 1
cd auth-service && npm run dev

# Terminal 2
cd api-gateway && npm run dev

# Terminal 3
cd user-service && npm run dev

# ... repeat for other services

# Final terminal
cd frontend && npm run dev
```

## 🏗️ Architecture Overview

```
┌─────────────────────────────────────────┐
│         React Frontend (Port 3000)      │
│    Vite + Tailwind CSS + Axios         │
└──────────────────┬──────────────────────┘
                   │
                   ▼
         ┌─────────────────────┐
         │   API Gateway       │
         │    (Port 4000)      │
         │  Rate Limiting      │
         │  JWT Verification   │
         └────────────┬────────┘
                      │
        ┌─────────────────────────────────────┐
        │     Microservices (Ports 5001-5010) │
        ├─────────────────────────────────────┤
        │  Auth │ User │ Restaurant │ Menu   │
        │  Cart │ Order │ Payment │ Delivery│
        │  Notification │ Review │          │
        └────────────┬─────────────────────┘
                     │
          ┌──────────────────────┐
          │   MongoDB Atlas      │
          │   (Cloud Database)   │
          └──────────────────────┘
```

## 🔑 Key Features

✅ **Microservices Architecture** - Independent, scalable services
✅ **API Gateway Pattern** - Centralized routing and authentication
✅ **JWT Authentication** - Secure token-based auth
✅ **MongoDB Atlas Integration** - Cloud database support
✅ **Docker & Docker Compose** - Easy containerization
✅ **React + Vite + Tailwind** - Modern, fast frontend
✅ **Rate Limiting** - Protect APIs with request throttling
✅ **Error Handling** - Comprehensive error middleware
✅ **CORS Enabled** - Cross-origin request support
✅ **Production Ready** - Best practices implemented

## 💾 Database Collections

Each service has its own MongoDB database:

- **auth-service**: Users
- **user-service**: UserProfiles
- **restaurant-service**: Restaurants
- **menu-service**: MenuItems
- **cart-service**: CartItems
- **order-service**: Orders
- **payment-service**: Payments
- **delivery-service**: Deliveries
- **notification-service**: Notifications
- **review-service**: Reviews

## 🔐 API Authentication

All endpoints (except public ones) require JWT token:

```javascript
// Public endpoints
GET /api/auth/register
GET /api/auth/login
GET /api/restaurants
GET /api/menu/restaurant/:id
GET /api/reviews/restaurant/:id

// Protected endpoints require:
// Authorization: Bearer <token>
```

## 🎨 Frontend Pages

- **Login/Register** - User authentication
- **Restaurants** - Browse & search restaurants
- **Menu** - View restaurant menus
- **Cart** - Manage shopping cart
- **Orders** - View order history & tracking
- **Delivery** - Real-time delivery tracking

## 📦 Environment Configuration

### MongoDB Connection
Create `.env` files in each service with:
```env
MONGO_URI=mongodb+srv://<username>:<password>@cluster.mongodb.net/urbanbites-<service>?retryWrites=true&w=majority
PORT=<service-port>
JWT_SECRET=your_secret_key
```

## 🧪 Testing the Platform

1. **Register** at http://localhost:3000
2. **Browse** restaurants (public endpoint)
3. **Login** with your credentials
4. **Add items** to cart
5. **Checkout** and place order
6. **Track** delivery status
7. **Leave review** for restaurant

## 📊 Services Communication

```
Frontend
  ├─ POST /api/auth/register (public)
  ├─ POST /api/auth/login (public)
  ├─ GET /api/restaurants (public)
  ├─ GET /api/menu/restaurant/:id (public)
  ├─ POST /api/cart/:userId (protected)
  ├─ POST /api/orders (protected)
  ├─ GET /api/orders/user/:userId (protected)
  ├─ GET /api/delivery/order/:orderId (protected)
  └─ POST /api/reviews (protected)

API Gateway (4000)
  ├─ Route /api/auth → Auth Service (5001)
  ├─ Route /api/users → User Service (5002)
  ├─ Route /api/restaurants → Restaurant Service (5003)
  ├─ Route /api/menu → Menu Service (5004)
  ├─ Route /api/cart → Cart Service (5005)
  ├─ Route /api/orders → Order Service (5006)
  ├─ Route /api/payments → Payment Service (5007)
  ├─ Route /api/delivery → Delivery Service (5008)
  ├─ Route /api/notifications → Notification Service (5009)
  └─ Route /api/reviews → Review Service (5010)
```

## 🚀 Deployment Options

### Docker Compose
```bash
docker-compose up -d
```

### Kubernetes
Convert docker-compose.yml to K8s manifests and deploy

### Cloud Platforms
- **AWS**: ECR + ECS
- **GCP**: Cloud Run + Cloud Build
- **Azure**: Container Registry + Container Instances
- **Heroku**: Container deployments
- **DigitalOcean**: App Platform

## 📝 Important Notes

⚠️ **Before Production**:
1. Update JWT_SECRET in api-gateway/.env
2. Configure real MongoDB Atlas credentials
3. Enable HTTPS/TLS
4. Setup proper CORS for frontend domain
5. Configure rate limiting thresholds
6. Setup monitoring and logging
7. Enable database backups
8. Configure CI/CD pipelines

## 🔗 Useful Links

- [MongoDB Atlas](https://www.mongodb.com/cloud/atlas)
- [Node.js Docs](https://nodejs.org)
- [Express.js Guide](https://expressjs.com)
- [React Documentation](https://react.dev)
- [Vite Guide](https://vitejs.dev)
- [Docker Docs](https://docs.docker.com)

## ❓ Troubleshooting

**Port already in use**: Change port in .env or docker-compose.yml
**MongoDB connection failed**: Check Atlas IP whitelist & credentials
**Frontend not loading**: Verify API Gateway is running
**CORS errors**: Check API Gateway CORS configuration

## 📞 Support & Questions

Refer to the comprehensive README.md for detailed documentation on:
- API endpoints
- Database schemas
- Architecture details
- Deployment guides
- Security features

---

**Your UrbanBites platform is ready to go! 🎉**

Start with `docker-compose up --build` and enjoy your scalable food ordering system!
