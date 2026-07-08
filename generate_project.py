from pathlib import Path

root = Path.cwd()
files = {}

error_middleware = '''const errorHandler = (err, req, res, next) => {
  const statusCode = err.statusCode || 500
  res.status(statusCode).json({
    success: false,
    message: err.message || 'Server Error',
  })
}

module.exports = errorHandler
'''

db_template = '''const mongoose = require('mongoose')
const dotenv = require('dotenv')

dotenv.config()

const connectDB = async () => {
  try {
    const conn = await mongoose.connect(process.env.MONGO_URI, {
      useNewUrlParser: true,
      useUnifiedTopology: true,
    })
    console.log(`MongoDB connected: ${conn.connection.host}`)
  } catch (error) {
    console.error('MongoDB connection error:', error.message)
    process.exit(1)
  }
}

module.exports = connectDB
'''

files['auth-service/package.json'] = '''{
  "name": "auth-service",
  "version": "1.0.0",
  "main": "src/app.js",
  "scripts": {
    "start": "node src/app.js",
    "dev": "nodemon src.app.js"
  },
  "dependencies": {
    "bcryptjs": "^2.4.3",
    "cors": "^2.8.5",
    "dotenv": "^16.3.1",
    "express": "^4.18.2",
    "express-validator": "^7.0.1",
    "jsonwebtoken": "^9.0.2",
    "mongoose": "^7.5.3",
    "morgan": "^1.10.0"
  },
  "devDependencies": {
    "nodemon": "^3.0.1"
  }
}
'''
files['auth-service/.env.example'] = '''MONGO_URI=mongodb+srv://<username>:<password>@cluster.mongodb.net/food-app
JWT_SECRET=secret123
PORT=5001
'''
files['auth-service/Dockerfile'] = '''FROM node:18-alpine
WORKDIR /app
COPY package.json package-lock.json* ./
RUN npm install --production
COPY . .
EXPOSE 5001
CMD ["npm", "start"]
'''
files['auth-service/src/config/db.js'] = db_template
files['auth-service/src/middlewares/errorMiddleware.js'] = error_middleware
files['auth-service/src/middlewares/authMiddleware.js'] = '''const jwt = require('jsonwebtoken')
const dotenv = require('dotenv')
dotenv.config()

const protect = (req, res, next) => {
  const authHeader = req.headers.authorization
  if (!authHeader || !authHeader.startsWith('Bearer ')) {
    return res.status(401).json({ success: false, message: 'Not authorized' })
  }

  const token = authHeader.split(' ')[1]
  try {
    const decoded = jwt.verify(token, process.env.JWT_SECRET)
    req.user = decoded
    next()
  } catch (err) {
    return res.status(401).json({ success: false, message: 'Invalid token' })
  }
}

module.exports = { protect }
'''
files['auth-service/src/models/User.js'] = '''const mongoose = require('mongoose')

const UserSchema = new mongoose.Schema({
  name: { type: String, required: true },
  email: { type: String, required: true, unique: true },
  password: { type: String, required: true },
  role: { type: String, enum: ['user', 'admin', 'restaurant', 'delivery'], default: 'user' },
  createdAt: { type: Date, default: Date.now }
})

module.exports = mongoose.model('User', UserSchema)
'''
files['auth-service/src/services/authService.js'] = '''const bcrypt = require('bcryptjs')
const jwt = require('jsonwebtoken')
const User = require('../models/User')

const generateToken = (user) => {
  return jwt.sign({ id: user._id, role: user.role, email: user.email }, process.env.JWT_SECRET, {
    expiresIn: '7d',
  })
}

const registerUser = async ({ name, email, password, role }) => {
  const existing = await User.findOne({ email })
  if (existing) {
    const error = new Error('User already exists')
    error.statusCode = 400
    throw error
  }
  const salt = await bcrypt.genSalt(10)
  const hashed = await bcrypt.hash(password, salt)
  const user = await User.create({ name, email, password: hashed, role })
  return { user, token: generateToken(user) }
}

const loginUser = async ({ email, password }) => {
  const user = await User.findOne({ email })
  if (!user) {
    const error = new Error('Invalid credentials')
    error.statusCode = 401
    throw error
  }
  const verified = await bcrypt.compare(password, user.password)
  if (!verified) {
    const error = new Error('Invalid credentials')
    error.statusCode = 401
    throw error
  }
  return { user, token: generateToken(user) }
}

module.exports = { registerUser, loginUser }
'''
files['auth-service/src/controllers/authController.js'] = '''const { validationResult } = require('express-validator')
const { registerUser, loginUser } = require('../services/authService')

const register = async (req, res, next) => {
  const errors = validationResult(req)
  if (!errors.isEmpty()) {
    return res.status(400).json({ success: false, errors: errors.array() })
  }
  try {
    const { name, email, password, role } = req.body
    const { user, token } = await registerUser({ name, email, password, role })
    res.status(201).json({ success: true, data: { user, token } })
  } catch (error) {
    next(error)
  }
}

const login = async (req, res, next) => {
  const errors = validationResult(req)
  if (!errors.isEmpty()) {
    return res.status(400).json({ success: false, errors: errors.array() })
  }
  try {
    const { email, password } = req.body
    const { user, token } = await loginUser({ email, password })
    res.json({ success: true, data: { user, token } })
  } catch (error) {
    next(error)
  }
}

const profile = async (req, res, next) => {
  try {
    const user = req.user
    res.json({ success: true, data: user })
  } catch (error) {
    next(error)
  }
}

module.exports = { register, login, profile }
'''
files['auth-service/src/routes/authRoutes.js'] = '''const express = require('express')
const { body } = require('express-validator')
const { register, login, profile } = require('../controllers/authController')
const { protect } = require('../middlewares/authMiddleware')
const router = express.Router()

router.post(
  '/register',
  [
    body('name').notEmpty().withMessage('Name is required'),
    body('email').isEmail().withMessage('Valid email is required'),
    body('password').isLength({ min: 6 }).withMessage('Password must be 6+ chars'),
  ],
  register
)
router.post(
  '/login',
  [body('email').isEmail(), body('password').exists()],
  login
)
router.get('/me', protect, profile)

module.exports = router
'''
files['auth-service/src/app.js'] = '''const express = require('express')
const cors = require('cors')
const morgan = require('morgan')
const dotenv = require('dotenv')
const connectDB = require('./config/db')
const errorHandler = require('./middlewares/errorMiddleware')
const authRoutes = require('./routes/authRoutes')

dotenv.config()
connectDB()

const app = express()
app.use(cors())
app.use(express.json())
app.use(morgan('dev'))

app.use('/api/auth', authRoutes)

app.get('/', (req, res) => {
  res.json({ success: true, message: 'Auth service is running' })
})

app.use(errorHandler)
const PORT = process.env.PORT || 5001
app.listen(PORT, () => {
  console.log(`Auth service running on port ${PORT}`)
})
'''

files['user-service/package.json'] = '''{
  "name": "user-service",
  "version": "1.0.0",
  "main": "src/app.js",
  "scripts": {
    "start": "node src/app.js",
    "dev": "nodemon src/app.js"
  },
  "dependencies": {
    "cors": "^2.8.5",
    "dotenv": "^16.3.1",
    "express": "^4.18.2",
    "express-validator": "^7.0.1",
    "jsonwebtoken": "^9.0.2",
    "mongoose": "^7.5.3",
    "morgan": "^1.10.0"
  },
  "devDependencies": {
    "nodemon": "^3.0.1"
  }
}
'''
files['user-service/.env.example'] = '''MONGO_URI=mongodb+srv://<username>:<password>@cluster.mongodb.net/food-app
JWT_SECRET=secret123
PORT=5002
'''
files['user-service/Dockerfile'] = '''FROM node:18-alpine
WORKDIR /app
COPY package.json package-lock.json* ./
RUN npm install --production
COPY . .
EXPOSE 5002
CMD ["npm", "start"]
'''
files['user-service/src/config/db.js'] = db_template
files['user-service/src/middlewares/errorMiddleware.js'] = error_middleware
files['user-service/src/middlewares/authMiddleware.js'] = '''const jwt = require('jsonwebtoken')
const dotenv = require('dotenv')
dotenv.config()

const protect = (req, res, next) => {
  const authHeader = req.headers.authorization
  if (!authHeader || !authHeader.startsWith('Bearer ')) {
    return res.status(401).json({ success: false, message: 'Not authorized' })
  }
  try {
    const token = authHeader.split(' ')[1]
    const decoded = jwt.verify(token, process.env.JWT_SECRET)
    req.user = decoded
    next()
  } catch (error) {
    return res.status(401).json({ success: false, message: 'Token invalid' })
  }
}
module.exports = { protect }
'''
files['user-service/src/models/UserProfile.js'] = '''const mongoose = require('mongoose')

const UserProfileSchema = new mongoose.Schema({
  userId: { type: String, required: true, unique: true },
  name: { type: String, required: true },
  email: { type: String, required: true },
  address: { type: String, default: '' },
  role: { type: String, default: 'user' },
  updatedAt: { type: Date, default: Date.now },
})

module.exports = mongoose.model('UserProfile', UserProfileSchema)
'''
files['user-service/src/services/userService.js'] = '''const UserProfile = require('../models/UserProfile')

const getAllProfiles = async () => {
  return await UserProfile.find()
}

const getProfileById = async (id) => {
  return await UserProfile.findById(id)
}

const updateProfile = async (id, data) => {
  return await UserProfile.findByIdAndUpdate(id, data, { new: true, runValidators: true })
}

module.exports = { getAllProfiles, getProfileById, updateProfile }
'''
files['user-service/src/controllers/userController.js'] = '''const { validationResult } = require('express-validator')
const { getAllProfiles, getProfileById, updateProfile } = require('../services/userService')

const listUsers = async (req, res, next) => {
  try {
    const users = await getAllProfiles()
    res.json({ success: true, data: users })
  } catch (error) {
    next(error)
  }
}

const getUser = async (req, res, next) => {
  try {
    const user = await getProfileById(req.params.id)
    if (!user) return res.status(404).json({ success: false, message: 'User not found' })
    res.json({ success: true, data: user })
  } catch (error) {
    next(error)
  }
}

const editUser = async (req, res, next) => {
  const errors = validationResult(req)
  if (!errors.isEmpty()) {
    return res.status(400).json({ success: false, errors: errors.array() })
  }
  try {
    const user = await updateProfile(req.params.id, req.body)
    res.json({ success: true, data: user })
  } catch (error) {
    next(error)
  }
}

module.exports = { listUsers, getUser, editUser }
'''
files['user-service/src/routes/userRoutes.js'] = '''const express = require('express')
const { body } = require('express-validator')
const { listUsers, getUser, editUser } = require('../controllers/userController')
const { protect } = require('../middlewares/authMiddleware')
const router = express.Router()

router.use(protect)
router.get('/', listUsers)
router.get('/:id', getUser)
router.put(
  '/:id',
  [body('name').optional().isString(), body('address').optional().isString()],
  editUser
)

module.exports = router
'''
files['user-service/src/app.js'] = '''const express = require('express')
const cors = require('cors')
const morgan = require('morgan')
const dotenv = require('dotenv')
const connectDB = require('./config/db')
const errorHandler = require('./middlewares/errorMiddleware')
const userRoutes = require('./routes/userRoutes')

dotenv.config()
connectDB()

const app = express()
app.use(cors())
app.use(express.json())
app.use(morgan('dev'))

app.use('/api/users', userRoutes)
app.get('/', (req, res) => res.json({ success: true, message: 'User service OK' }))
app.use(errorHandler)
const PORT = process.env.PORT || 5002
app.listen(PORT, () => console.log(`User service running on port ${PORT}`))
'''

files['restaurant-service/package.json'] = '''{
  "name": "restaurant-service",
  "version": "1.0.0",
  "main": "src/app.js",
  "scripts": {
    "start": "node src/app.js",
    "dev": "nodemon src/app.js"
  },
  "dependencies": {
    "cors": "^2.8.5",
    "dotenv": "^16.3.1",
    "express": "^4.18.2",
    "express-validator": "^7.0.1",
    "mongoose": "^7.5.3",
    "morgan": "^1.10.0"
  },
  "devDependencies": {
    "nodemon": "^3.0.1"
  }
}
'''
files['restaurant-service/.env.example'] = '''MONGO_URI=mongodb+srv://<username>:<password>@cluster.mongodb.net/food-app
PORT=5003
'''
files['restaurant-service/Dockerfile'] = '''FROM node:18-alpine
WORKDIR /app
COPY package.json package-lock.json* ./
RUN npm install --production
COPY . .
EXPOSE 5003
CMD ["npm", "start"]
'''
files['restaurant-service/src/config/db.js'] = db_template
files['restaurant-service/src/middlewares/errorMiddleware.js'] = error_middleware
files['restaurant-service/src/models/Restaurant.js'] = '''const mongoose = require('mongoose')

const RestaurantSchema = new mongoose.Schema({
  name: { type: String, required: true },
  description: { type: String, default: '' },
  location: { type: String, default: '' },
  rating: { type: Number, default: 4.5 },
  createdAt: { type: Date, default: Date.now },
})

module.exports = mongoose.model('Restaurant', RestaurantSchema)
'''
files['restaurant-service/src/services/restaurantService.js'] = '''const Restaurant = require('../models/Restaurant')

const getRestaurants = async () => await Restaurant.find()
const getRestaurant = async (id) => await Restaurant.findById(id)
const createRestaurant = async (data) => await Restaurant.create(data)

module.exports = { getRestaurants, getRestaurant, createRestaurant }
'''
files['restaurant-service/src/controllers/restaurantController.js'] = '''const { validationResult } = require('express-validator')
const { getRestaurants, getRestaurant, createRestaurant } = require('../services/restaurantService')

const listRestaurants = async (req, res, next) => {
  try {
    const restaurants = await getRestaurants()
    res.json({ success: true, data: restaurants })
  } catch (error) {
    next(error)
  }
}

const getRestaurantById = async (req, res, next) => {
  try {
    const restaurant = await getRestaurant(req.params.id)
    if (!restaurant) return res.status(404).json({ success: false, message: 'Not found' })
    res.json({ success: true, data: restaurant })
  } catch (error) {
    next(error)
  }
}

const addRestaurant = async (req, res, next) => {
  const errors = validationResult(req)
  if (!errors.isEmpty()) return res.status(400).json({ success: false, errors: errors.array() })
  try {
    const restaurant = await createRestaurant(req.body)
    res.status(201).json({ success: true, data: restaurant })
  } catch (error) {
    next(error)
  }
}

module.exports = { listRestaurants, getRestaurantById, addRestaurant }
'''
files['restaurant-service/src/routes/restaurantRoutes.js'] = '''const express = require('express')
const { body } = require('express-validator')
const { listRestaurants, getRestaurantById, addRestaurant } = require('../controllers/restaurantController')
const router = express.Router()

router.get('/', listRestaurants)
router.get('/:id', getRestaurantById)
router.post(
  '/',
  [body('name').notEmpty().withMessage('Name required')],
  addRestaurant
)

module.exports = router
'''
files['restaurant-service/src/app.js'] = '''const express = require('express')
const cors = require('cors')
const morgan = require('morgan')
const dotenv = require('dotenv')
const connectDB = require('./config/db')
const errorHandler = require('./middlewares/errorMiddleware')
const restaurantRoutes = require('./routes/restaurantRoutes')

dotenv.config()
connectDB()

const app = express()
app.use(cors())
app.use(express.json())
app.use(morgan('dev'))

app.use('/api/restaurants', restaurantRoutes)
app.get('/', (req, res) => res.json({ success: true, message: 'Restaurant service OK' }))
app.use(errorHandler)
const PORT = process.env.PORT || 5003
app.listen(PORT, () => console.log(`Restaurant service running on port ${PORT}`))
'''

files['menu-service/package.json'] = '''{
  "name": "menu-service",
  "version": "1.0.0",
  "main": "src/app.js",
  "scripts": {
    "start": "node src/app.js",
    "dev": "nodemon src/app.js"
  },
  "dependencies": {
    "cors": "^2.8.5",
    "dotenv": "^16.3.1",
    "express": "^4.18.2",
    "express-validator": "^7.0.1",
    "mongoose": "^7.5.3",
    "morgan": "^1.10.0"
  },
  "devDependencies": {
    "nodemon": "^3.0.1"
  }
}
'''
files['menu-service/.env.example'] = '''MONGO_URI=mongodb+srv://<username>:<password>@cluster.mongodb.net/food-app
PORT=5004
'''
files['menu-service/Dockerfile'] = '''FROM node:18-alpine
WORKDIR /app
COPY package.json package-lock.json* ./
RUN npm install --production
COPY . .
EXPOSE 5004
CMD ["npm", "start"]
'''
files['menu-service/src/config/db.js'] = db_template
files['menu-service/src/middlewares/errorMiddleware.js'] = error_middleware
files['menu-service/src/models/MenuItem.js'] = '''const mongoose = require('mongoose')

const MenuItemSchema = new mongoose.Schema({
  restaurantId: { type: String, required: true },
  name: { type: String, required: true },
  description: { type: String, default: '' },
  price: { type: Number, required: true },
  category: { type: String, default: 'Main' },
  createdAt: { type: Date, default: Date.now },
})

module.exports = mongoose.model('MenuItem', MenuItemSchema)
'''
files['menu-service/src/services/menuService.js'] = '''const MenuItem = require('../models/MenuItem')

const getMenu = async () => await MenuItem.find()
const getMenuByRestaurant = async (restaurantId) => await MenuItem.find({ restaurantId })
const createMenuItem = async (data) => await MenuItem.create(data)

module.exports = { getMenu, getMenuByRestaurant, createMenuItem }
'''
files['menu-service/src/controllers/menuController.js'] = '''const { validationResult } = require('express-validator')
const { getMenu, getMenuByRestaurant, createMenuItem } = require('../services/menuService')

const listMenu = async (req, res, next) => {
  try {
    const items = await getMenu()
    res.json({ success: true, data: items })
  } catch (error) {
    next(error)
  }
}

const listMenuByRestaurant = async (req, res, next) => {
  try {
    const items = await getMenuByRestaurant(req.params.restaurantId)
    res.json({ success: true, data: items })
  } catch (error) {
    next(error)
  }
}

const addMenuItem = async (req, res, next) => {
  const errors = validationResult(req)
  if (!errors.isEmpty()) return res.status(400).json({ success: false, errors: errors.array() })
  try {
    const item = await createMenuItem(req.body)
    res.status(201).json({ success: true, data: item })
  } catch (error) {
    next(error)
  }
}

module.exports = { listMenu, listMenuByRestaurant, addMenuItem }
'''
files['menu-service/src/routes/menuRoutes.js'] = '''const express = require('express')
const { body } = require('express-validator')
const { listMenu, listMenuByRestaurant, addMenuItem } = require('../controllers/menuController')
const router = express.Router()

router.get('/', listMenu)
router.get('/restaurant/:restaurantId', listMenuByRestaurant)
router.post(
  '/',
  [
    body('restaurantId').notEmpty(),
    body('name').notEmpty(),
    body('price').isNumeric(),
  ],
  addMenuItem
)

module.exports = router
'''
files['menu-service/src/app.js'] = '''const express = require('express')
const cors = require('cors')
const morgan = require('morgan')
const dotenv = require('dotenv')
const connectDB = require('./config/db')
const errorHandler = require('./middlewares/errorMiddleware')
const menuRoutes = require('./routes/menuRoutes')

dotenv.config()
connectDB()

const app = express()
app.use(cors())
app.use(express.json())
app.use(morgan('dev'))

app.use('/api/menu', menuRoutes)
app.get('/', (req, res) => res.json({ success: true, message: 'Menu service OK' }))
app.use(errorHandler)
const PORT = process.env.PORT || 5004
app.listen(PORT, () => console.log(`Menu service running on port ${PORT}`))
'''

files['cart-service/package.json'] = '''{
  "name": "cart-service",
  "version": "1.0.0",
  "main": "src/app.js",
  "scripts": {
    "start": "node src/app.js",
    "dev": "nodemon src.app.js"
  },
  "dependencies": {
    "cors": "^2.8.5",
    "dotenv": "^16.3.1",
    "express": "^4.18.2",
    "express-validator": "^7.0.1",
    "mongoose": "^7.5.3",
    "morgan": "^1.10.0"
  },
  "devDependencies": {
    "nodemon": "^3.0.1"
  }
}
'''
files['cart-service/.env.example'] = '''MONGO_URI=mongodb+srv://<username>:<password>@cluster.mongodb.net/food-app
PORT=5005
'''
files['cart-service/Dockerfile'] = '''FROM node:18-alpine
WORKDIR /app
COPY package.json package-lock.json* ./
RUN npm install --production
COPY . .
EXPOSE 5005
CMD ["npm", "start"]
'''
files['cart-service/src/config/db.js'] = db_template
files['cart-service/src/middlewares/errorMiddleware.js'] = error_middleware
files['cart-service/src/models/Cart.js'] = '''const mongoose = require('mongoose')

const CartSchema = new mongoose.Schema({
  userId: { type: String, required: true, unique: true },
  items: [
    {
      itemId: String,
      name: String,
      price: Number,
      quantity: Number,
      restaurantId: String,
    },
  ],
  updatedAt: { type: Date, default: Date.now },
})

module.exports = mongoose.model('Cart', CartSchema)
'''
files['cart-service/src/services/cartService.js'] = '''const Cart = require('../models/Cart')

const getCart = async (userId) => await Cart.findOne({ userId })
const updateCart = async (userId, items) => {
  return await Cart.findOneAndUpdate({ userId }, { items, updatedAt: new Date() }, { upsert: true, new: true, setDefaultsOnInsert: true })
}
const clearCart = async (userId) => await Cart.findOneAndDelete({ userId })

module.exports = { getCart, updateCart, clearCart }
'''
files['cart-service/src/controllers/cartController.js'] = '''const { validationResult } = require('express-validator')
const { getCart, updateCart, clearCart } = require('../services/cartService')

const fetchCart = async (req, res, next) => {
  try {
    const cart = await getCart(req.params.userId)
    res.json({ success: true, data: cart || { userId: req.params.userId, items: [] } })
  } catch (error) {
    next(error)
  }
}

const saveCart = async (req, res, next) => {
  const errors = validationResult(req)
  if (!errors.isEmpty()) return res.status(400).json({ success: false, errors: errors.array() })
  try {
    const cart = await updateCart(req.params.userId, req.body.items)
    res.json({ success: true, data: cart })
  } catch (error) {
    next(error)
  }
}

const removeCart = async (req, res, next) => {
  try {
    await clearCart(req.params.userId)
    res.json({ success: true, message: 'Cart cleared' })
  } catch (error) {
    next(error)
  }
}

module.exports = { fetchCart, saveCart, removeCart }
'''
files['cart-service/src/routes/cartRoutes.js'] = '''const express = require('express')
const { body } = require('express-validator')
const { fetchCart, saveCart, removeCart } = require('../controllers/cartController')
const router = express.Router()

router.get('/:userId', fetchCart)
router.put('/:userId', [body('items').isArray()], saveCart)
router.delete('/:userId', removeCart)

module.exports = router
'''
files['cart-service/src/app.js'] = '''const express = require('express')
const cors = require('cors')
const morgan = require('morgan')
const dotenv = require('dotenv')
const connectDB = require('./config/db')
const errorHandler = require('./middlewares/errorMiddleware')
const cartRoutes = require('./routes/cartRoutes')

dotenv.config()
connectDB()

const app = express()
app.use(cors())
app.use(express.json())
app.use(morgan('dev'))

app.use('/api/cart', cartRoutes)
app.get('/', (req, res) => res.json({ success: true, message: 'Cart service OK' }))
app.use(errorHandler)
const PORT = process.env.PORT || 5005
app.listen(PORT, () => console.log(`Cart service running on port ${PORT}`))
'''

files['order-service/package.json'] = '''{
  "name": "order-service",
  "version": "1.0.0",
  "main": "src/app.js",
  "scripts": {
    "start": "node src/app.js",
    "dev": "nodemon src/app.js"
  },
  "dependencies": {
    "cors": "^2.8.5",
    "dotenv": "^16.3.1",
    "express": "^4.18.2",
    "express-validator": "^7.0.1",
    "mongoose": "^7.5.3",
    "morgan": "^1.10.0"
  },
  "devDependencies": {
    "nodemon": "^3.0.1"
  }
}
'''
files['order-service/.env.example'] = '''MONGO_URI=mongodb+srv://<username>:<password>@cluster.mongodb.net/food-app
PORT=5006
'''
files['order-service/Dockerfile'] = '''FROM node:18-alpine
WORKDIR /app
COPY package.json package-lock.json* ./
RUN npm install --production
COPY . .
EXPOSE 5006
CMD ["npm", "start"]
'''
files['order-service/src/config/db.js'] = db_template
files['order-service/src/middlewares/errorMiddleware.js'] = error_middleware
files['order-service/src/models/Order.js'] = '''const mongoose = require('mongoose')

const OrderSchema = new mongoose.Schema({
  userId: { type: String, required: true },
  restaurantId: { type: String, required: true },
  items: [
    {
      itemId: String,
      name: String,
      price: Number,
      quantity: Number,
    },
  ],
  total: { type: Number, required: true },
  status: { type: String, default: 'pending' },
  deliveryId: { type: String, default: '' },
  createdAt: { type: Date, default: Date.now },
})

module.exports = mongoose.model('Order', OrderSchema)
'''
files['order-service/src/services/orderService.js'] = '''const Order = require('../models/Order')

const createOrder = async (data) => await Order.create(data)
const getOrdersForUser = async (userId) => await Order.find({ userId })
const updateOrderStatus = async (orderId, status) => await Order.findByIdAndUpdate(orderId, { status }, { new: true })

module.exports = { createOrder, getOrdersForUser, updateOrderStatus }
'''
files['order-service/src/controllers/orderController.js'] = '''const { validationResult } = require('express-validator')
const { createOrder, getOrdersForUser, updateOrderStatus } = require('../services/orderService')

const placeOrder = async (req, res, next) => {
  const errors = validationResult(req)
  if (!errors.isEmpty()) return res.status(400).json({ success: false, errors: errors.array() })
  try {
    const order = await createOrder(req.body)
    res.status(201).json({ success: true, data: order })
  } catch (error) {
    next(error)
  }
}

const fetchOrders = async (req, res, next) => {
  try {
    const orders = await getOrdersForUser(req.params.userId)
    res.json({ success: true, data: orders })
  } catch (error) {
    next(error)
  }
}

const changeOrderStatus = async (req, res, next) => {
  const { status } = req.body
  try {
    const order = await updateOrderStatus(req.params.orderId, status)
    res.json({ success: true, data: order })
  } catch (error) {
    next(error)
  }
}

module.exports = { placeOrder, fetchOrders, changeOrderStatus }
'''
files['order-service/src/routes/orderRoutes.js'] = '''const express = require('express')
const { body } = require('express-validator')
const { placeOrder, fetchOrders, changeOrderStatus } = require('../controllers/orderController')
const router = express.Router()

router.get('/:userId', fetchOrders)
router.post(
  '/',
  [
    body('userId').notEmpty(),
    body('restaurantId').notEmpty(),
    body('items').isArray({ min: 1 }),
    body('total').isNumeric(),
  ],
  placeOrder
)
router.put('/:orderId/status', [body('status').notEmpty()], changeOrderStatus)

module.exports = router
'''
files['order-service/src/app.js'] = '''const express = require('express')
const cors = require('cors')
const morgan = require('morgan')
const dotenv = require('dotenv')
const connectDB = require('./config/db')
const errorHandler = require('./middlewares/errorMiddleware')
const orderRoutes = require('./routes/orderRoutes')

dotenv.config()
connectDB()

const app = express()
app.use(cors())
app.use(express.json())
app.use(morgan('dev'))

app.use('/api/orders', orderRoutes)
app.get('/', (req, res) => res.json({ success: true, message: 'Order service OK' }))
app.use(errorHandler)
const PORT = process.env.PORT || 5006
app.listen(PORT, () => console.log(`Order service running on port ${PORT}`))
'''

files['payment-service/package.json'] = '''{
  "name": "payment-service",
  "version": "1.0.0",
  "main": "src/app.js",
  "scripts": {
    "start": "node src/app.js",
    "dev": "nodemon src/app.js"
  },
  "dependencies": {
    "cors": "^2.8.5",
    "dotenv": "^16.3.1",
    "express": "^4.18.2",
    "express-validator": "^7.0.1",
    "mongoose": "^7.5.3",
    "morgan": "^1.10.0"
  },
  "devDependencies": {
    "nodemon": "^3.0.1"
  }
}
'''
files['payment-service/.env.example'] = '''MONGO_URI=mongodb+srv://<username>:<password>@cluster.mongodb.net/food-app
PORT=5007
'''
files['payment-service/Dockerfile'] = '''FROM node:18-alpine
WORKDIR /app
COPY package.json package-lock.json* ./
RUN npm install --production
COPY . .
EXPOSE 5007
CMD ["npm", "start"]
'''
files['payment-service/src/config/db.js'] = db_template
files['payment-service/src/middlewares/errorMiddleware.js'] = error_middleware
files['payment-service/src/models/Payment.js'] = '''const mongoose = require('mongoose')

const PaymentSchema = new mongoose.Schema({
  orderId: { type: String, required: true },
  userId: { type: String, required: true },
  amount: { type: Number, required: true },
  status: { type: String, default: 'paid' },
  createdAt: { type: Date, default: Date.now },
})

module.exports = mongoose.model('Payment', PaymentSchema)
'''
files['payment-service/src/services/paymentService.js'] = '''const Payment = require('../models/Payment')

const capturePayment = async (data) => await Payment.create(data)
const getPayment = async (orderId) => await Payment.findOne({ orderId })

module.exports = { capturePayment, getPayment }
'''
files['payment-service/src/controllers/paymentController.js'] = '''const { validationResult } = require('express-validator')
const { capturePayment, getPayment } = require('../services/paymentService')

const processPayment = async (req, res, next) => {
  const errors = validationResult(req)
  if (!errors.isEmpty()) return res.status(400).json({ success: false, errors: errors.array() })
  try {
    const payment = await capturePayment(req.body)
    res.status(201).json({ success: true, data: payment })
  } catch (error) {
    next(error)
  }
}

const fetchPayment = async (req, res, next) => {
  try {
    const payment = await getPayment(req.params.orderId)
    if (!payment) return res.status(404).json({ success: false, message: 'Payment not found' })
    res.json({ success: true, data: payment })
  } catch (error) {
    next(error)
  }
}

module.exports = { processPayment, fetchPayment }
'''
files['payment-service/src/routes/paymentRoutes.js'] = '''const express = require('express')
const { body } = require('express-validator')
const { processPayment, fetchPayment } = require('../controllers/paymentController')
const router = express.Router()

router.post(
  '/capture',
  [body('orderId').notEmpty(), body('userId').notEmpty(), body('amount').isNumeric()],
  processPayment
)
router.get('/:orderId', fetchPayment)

module.exports = router
'''
files['payment-service/src/app.js'] = '''const express = require('express')
const cors = require('cors')
const morgan = require('morgan')
const dotenv = require('dotenv')
const connectDB = require('./config/db')
const errorHandler = require('./middlewares/errorMiddleware')
const paymentRoutes = require('./routes/paymentRoutes')

dotenv.config()
connectDB()

const app = express()
app.use(cors())
app.use(express.json())
app.use(morgan('dev'))

app.use('/api/payments', paymentRoutes)
app.get('/', (req, res) => res.json({ success: true, message: 'Payment service OK' }))
app.use(errorHandler)
const PORT = process.env.PORT || 5007
app.listen(PORT, () => console.log(`Payment service running on port ${PORT}`))
'''

files['delivery-service/package.json'] = '''{
  "name": "delivery-service",
  "version": "1.0.0",
  "main": "src/app.js",
  "scripts": {
    "start": "node src/app.js",
    "dev": "nodemon src/app.js"
  },
  "dependencies": {
    "cors": "^2.8.5",
    "dotenv": "^16.3.1",
    "express": "^4.18.2",
    "express-validator": "^7.0.1",
    "mongoose": "^7.5.3",
    "morgan": "^1.10.0"
  },
  "devDependencies": {
    "nodemon": "^3.0.1"
  }
}
'''
files['delivery-service/.env.example'] = '''MONGO_URI=mongodb+srv://<username>:<password>@cluster.mongodb.net/food-app
PORT=5008
'''
files['delivery-service/Dockerfile'] = '''FROM node:18-alpine
WORKDIR /app
COPY package.json package-lock.json* ./
RUN npm install --production
COPY . .
EXPOSE 5008
CMD ["npm", "start"]
'''
files['delivery-service/src/config/db.js'] = db_template
files['delivery-service/src/middlewares/errorMiddleware.js'] = error_middleware
files['delivery-service/src/models/DeliveryTask.js'] = '''const mongoose = require('mongoose')

const DeliveryTaskSchema = new mongoose.Schema({
  orderId: { type: String, required: true },
  deliveryPersonId: { type: String, required: true },
  status: { type: String, default: 'assigned' },
  eta: { type: String, default: '20 mins' },
  updatedAt: { type: Date, default: Date.now },
})

module.exports = mongoose.model('DeliveryTask', DeliveryTaskSchema)
'''
files['delivery-service/src/services/deliveryService.js'] = '''const DeliveryTask = require('../models/DeliveryTask')

const getTask = async (deliveryId) => await DeliveryTask.findById(deliveryId)
const assignDelivery = async (data) => await DeliveryTask.create(data)
const updateDeliveryStatus = async (orderId, status) => await DeliveryTask.findOneAndUpdate({ orderId }, { status, updatedAt: new Date() }, { new: true })

module.exports = { getTask, assignDelivery, updateDeliveryStatus }
'''
files['delivery-service/src/controllers/deliveryController.js'] = '''const { validationResult } = require('express-validator')
const { getTask, assignDelivery, updateDeliveryStatus } = require('../services/deliveryService')

const fetchDelivery = async (req, res, next) => {
  try {
    const delivery = await getTask(req.params.deliveryId)
    if (!delivery) return res.status(404).json({ success: false, message: 'Task not found' })
    res.json({ success: true, data: delivery })
  } catch (error) {
    next(error)
  }
}

const createDelivery = async (req, res, next) => {
  const errors = validationResult(req)
  if (!errors.isEmpty()) return res.status(400).json({ success: false, errors: errors.array() })
  try {
    const task = await assignDelivery(req.body)
    res.status(201).json({ success: true, data: task })
  } catch (error) {
    next(error)
  }
}

const changeDeliveryStatus = async (req, res, next) => {
  const { status } = req.body
  try {
    const task = await updateDeliveryStatus(req.params.orderId, status)
    res.json({ success: true, data: task })
  } catch (error) {
    next(error)
  }
}

module.exports = { fetchDelivery, createDelivery, changeDeliveryStatus }
'''
files['delivery-service/src/routes/deliveryRoutes.js'] = '''const express = require('express')
const { body } = require('express-validator')
const { fetchDelivery, createDelivery, changeDeliveryStatus } = require('../controllers/deliveryController')
const router = express.Router()

router.get('/:deliveryId', fetchDelivery)
router.post(
  '/',
  [body('orderId').notEmpty(), body('deliveryPersonId').notEmpty()],
  createDelivery
)
router.put('/:orderId/status', [body('status').notEmpty()], changeDeliveryStatus)

module.exports = router
'''
files['delivery-service/src/app.js'] = '''const express = require('express')
const cors = require('cors')
const morgan = require('morgan')
const dotenv = require('dotenv')
const connectDB = require('./config/db')
const errorHandler = require('./middlewares/errorMiddleware')
const deliveryRoutes = require('./routes/deliveryRoutes')

dotenv.config()
connectDB()

const app = express()
app.use(cors())
app.use(express.json())
app.use(morgan('dev'))

app.use('/api/delivery', deliveryRoutes)
app.get('/', (req, res) => res.json({ success: true, message: 'Delivery service OK' }))
app.use(errorHandler)
const PORT = process.env.PORT || 5008
app.listen(PORT, () => console.log(`Delivery service running on port ${PORT}`))
'''

files['notification-service/package.json'] = '''{
  "name": "notification-service",
  "version": "1.0.0",
  "main": "src/app.js",
  "scripts": {
    "start": "node src/app.js",
    "dev": "nodemon src.app.js"
  },
  "dependencies": {
    "cors": "^2.8.5",
    "dotenv": "^16.3.1",
    "express": "^4.18.2",
    "express-validator": "^7.0.1",
    "mongoose": "^7.5.3",
    "morgan": "^1.10.0"
  },
  "devDependencies": {
    "nodemon": "^3.0.1"
  }
}
'''
files['notification-service/.env.example'] = '''MONGO_URI=mongodb+srv://<username>:<password>@cluster.mongodb.net/food-app
PORT=5009
'''
files['notification-service/Dockerfile'] = '''FROM node:18-alpine
WORKDIR /app
COPY package.json package-lock.json* ./
RUN npm install --production
COPY . .
EXPOSE 5009
CMD ["npm", "start"]
'''
files['notification-service/src/config/db.js'] = db_template
files['notification-service/src/middlewares/errorMiddleware.js'] = error_middleware
files['notification-service/src/models/Notification.js'] = '''const mongoose = require('mongoose')

const NotificationSchema = new mongoose.Schema({
  userId: { type: String, required: true },
  message: { type: String, required: true },
  read: { type: Boolean, default: false },
  createdAt: { type: Date, default: Date.now },
})

module.exports = mongoose.model('Notification', NotificationSchema)
'''
files['notification-service/src/services/notificationService.js'] = '''const Notification = require('../models/Notification')

const sendNotification = async (data) => await Notification.create(data)
const getNotifications = async (userId) => await Notification.find({ userId }).sort({ createdAt: -1 })

module.exports = { sendNotification, getNotifications }
'''
files['notification-service/src/controllers/notificationController.js'] = '''const { validationResult } = require('express-validator')
const { sendNotification, getNotifications } = require('../services/notificationService')

const createNotification = async (req, res, next) => {
  const errors = validationResult(req)
  if (!errors.isEmpty()) return res.status(400).json({ success: false, errors: errors.array() })
  try {
    const notification = await sendNotification(req.body)
    res.status(201).json({ success: true, data: notification })
  } catch (error) {
    next(error)
  }
}

const listNotifications = async (req, res, next) => {
  try {
    const notifications = await getNotifications(req.params.userId)
    res.json({ success: true, data: notifications })
  } catch (error) {
    next(error)
  }
}

module.exports = { createNotification, listNotifications }
'''
files['notification-service/src/routes/notificationRoutes.js'] = '''const express = require('express')
const { body } = require('express-validator')
const { createNotification, listNotifications } = require('../controllers/notificationController')
const router = express.Router()

router.post(
  '/',
  [body('userId').notEmpty(), body('message').notEmpty()],
  createNotification
)
router.get('/:userId', listNotifications)

module.exports = router
'''
files['notification-service/src/app.js'] = '''const express = require('express')
const cors = require('cors')
const morgan = require('morgan')
const dotenv = require('dotenv')
const connectDB = require('./config/db')
const errorHandler = require('./middlewares/errorMiddleware')
const notificationRoutes = require('./routes/notificationRoutes')

dotenv.config()
connectDB()

const app = express()
app.use(cors())
app.use(express.json())
app.use(morgan('dev'))

app.use('/api/notifications', notificationRoutes)
app.get('/', (req, res) => res.json({ success: true, message: 'Notification service OK' }))
app.use(errorHandler)
const PORT = process.env.PORT || 5009
app.listen(PORT, () => console.log(`Notification service running on port ${PORT}`))
'''

files['review-service/package.json'] = '''{
  "name": "review-service",
  "version": "1.0.0",
  "main": "src/app.js",
  "scripts": {
    "start": "node src/app.js",
    "dev": "nodemon src.app.js"
  },
  "dependencies": {
    "cors": "^2.8.5",
    "dotenv": "^16.3.1",
    "express": "^4.18.2",
    "express-validator": "^7.0.1",
    "mongoose": "^7.5.3",
    "morgan": "^1.10.0"
  },
  "devDependencies": {
    "nodemon": "^3.0.1"
  }
}
'''
files['review-service/.env.example'] = '''MONGO_URI=mongodb+srv://<username>:<password>@cluster.mongodb.net/food-app
PORT=5010
'''
files['review-service/Dockerfile'] = '''FROM node:18-alpine
WORKDIR /app
COPY package.json package-lock.json* ./
RUN npm install --production
COPY . .
EXPOSE 5010
CMD ["npm", "start"]
'''
files['review-service/src/config/db.js'] = db_template
files['review-service/src/middlewares/errorMiddleware.js'] = error_middleware
files['review-service/src/models/Review.js'] = '''const mongoose = require('mongoose')

const ReviewSchema = new mongoose.Schema({
  userId: { type: String, required: true },
  restaurantId: { type: String, required: true },
  rating: { type: Number, required: true, min: 1, max: 5 },
  comment: { type: String, default: '' },
  createdAt: { type: Date, default: Date.now },
})

module.exports = mongoose.model('Review', ReviewSchema)
'''
files['review-service/src/services/reviewService.js'] = '''const Review = require('../models/Review')

const postReview = async (data) => await Review.create(data)
const getReviewsForRestaurant = async (restaurantId) => await Review.find({ restaurantId }).sort({ createdAt: -1 })

module.exports = { postReview, getReviewsForRestaurant }
'''
files['review-service/src/controllers/reviewController.js'] = '''const { validationResult } = require('express-validator')
const { postReview, getReviewsForRestaurant } = require('../services/reviewService')

const createReview = async (req, res, next) => {
  const errors = validationResult(req)
  if (!errors.isEmpty()) return res.status(400).json({ success: false, errors: errors.array() })
  try {
    const review = await postReview(req.body)
    res.status(201).json({ success: true, data: review })
  } catch (error) {
    next(error)
  }
}

const listReviews = async (req, res, next) => {
  try {
    const reviews = await getReviewsForRestaurant(req.params.restaurantId)
    res.json({ success: true, data: reviews })
  } catch (error) {
    next(error)
  }
}

module.exports = { createReview, listReviews }
'''
files['review-service/src/routes/reviewRoutes.js'] = '''const express = require('express')
const { body } = require('express-validator')
const { createReview, listReviews } = require('../controllers/reviewController')
const router = express.Router()

router.get('/:restaurantId', listReviews)
router.post(
  '/',
  [
    body('userId').notEmpty(),
    body('restaurantId').notEmpty(),
    body('rating').isInt({ min: 1, max: 5 }),
  ],
  createReview
)

module.exports = router
'''
files['review-service/src/app.js'] = '''const express = require('express')
const cors = require('cors')
const morgan = require('morgan')
const dotenv = require('dotenv')
const connectDB = require('./config/db')
const errorHandler = require('./middlewares/errorMiddleware')
const reviewRoutes = require('./routes/reviewRoutes')

dotenv.config()
connectDB()

const app = express()
app.use(cors())
app.use(express.json())
app.use(morgan('dev'))

app.use('/api/reviews', reviewRoutes)
app.get('/', (req, res) => res.json({ success: true, message: 'Review service OK' }))
app.use(errorHandler)
const PORT = process.env.PORT || 5010
app.listen(PORT, () => console.log(`Review service running on port ${PORT}`))
'''

files['api-gateway/package.json'] = '''{
  "name": "api-gateway",
  "version": "1.0.0",
  "main": "src/app.js",
  "scripts": {
    "start": "node src/app.js",
    "dev": "nodemon src/app.js"
  },
  "dependencies": {
    "cors": "^2.8.5",
    "dotenv": "^16.3.1",
    "express": "^4.18.2",
    "express-rate-limit": "^6.10.0",
    "http-proxy-middleware": "^2.0.6",
    "jsonwebtoken": "^9.0.2",
    "morgan": "^1.10.0"
  },
  "devDependencies": {
    "nodemon": "^3.0.1"
  }
}
'''
files['api-gateway/.env.example'] = '''PORT=4000
JWT_SECRET=secret123
'''
files['api-gateway/Dockerfile'] = '''FROM node:18-alpine
WORKDIR /app
COPY package.json package-lock.json* ./
RUN npm install --production
COPY . .
EXPOSE 4000
CMD ["npm", "start"]
'''
files['api-gateway/src/middlewares/logMiddleware.js'] = '''const logger = (req, res, next) => {
  console.log(`[API-GATEWAY] ${req.method} ${req.originalUrl}`)
  next()
}
module.exports = logger
'''
files['api-gateway/src/middlewares/authMiddleware.js'] = '''const jwt = require('jsonwebtoken')
const dotenv = require('dotenv')

dotenv.config()

const openRoutes = [
  '/api/auth',
  '/api/restaurants',
  '/api/menu',
  '/api/reviews',
]

const verifyToken = (req, res, next) => {
  const isOpen = openRoutes.some((path) => req.originalUrl.startsWith(path)) && req.method === 'GET'
  if (isOpen) return next()
  if (req.originalUrl.startsWith('/api/auth')) return next()

  const header = req.headers.authorization
  if (!header || !header.startsWith('Bearer ')) {
    return res.status(401).json({ success: false, message: 'Authentication required' })
  }
  const token = header.split(' ')[1]
  try {
    const decoded = jwt.verify(token, process.env.JWT_SECRET)
    req.user = decoded
    next()
  } catch (err) {
    return res.status(401).json({ success: false, message: 'Invalid token' })
  }
}

module.exports = { verifyToken }
'''
files['api-gateway/src/app.js'] = '''const express = require('express')
const cors = require('cors')
const morgan = require('morgan')
const dotenv = require('dotenv')
const rateLimit = require('express-rate-limit')
const { createProxyMiddleware } = require('http-proxy-middleware')
const logger = require('./middlewares/logMiddleware')
const { verifyToken } = require('./middlewares/authMiddleware')

dotenv.config()
const app = express()
app.use(cors())
app.use(express.json())
app.use(morgan('dev'))
app.use(logger)
app.use(verifyToken)
app.use(
  rateLimit({
    windowMs: 60 * 1000,
    max: 120,
    standardHeaders: true,
    legacyHeaders: false,
  })
)

const proxyTable = {
  '/api/auth': 'http://localhost:5001',
  '/api/users': 'http://localhost:5002',
  '/api/restaurants': 'http://localhost:5003',
  '/api/menu': 'http://localhost:5004',
  '/api/cart': 'http://localhost:5005',
  '/api/orders': 'http://localhost:5006',
  '/api/payments': 'http://localhost:5007',
  '/api/delivery': 'http://localhost:5008',
  '/api/notifications': 'http://localhost:5009',
  '/api/reviews': 'http://localhost:5010',
}

Object.entries(proxyTable).forEach(([path, target]) => {
  app.use(
    path,
    createProxyMiddleware({
      target,
      changeOrigin: true,
      pathRewrite: (pathReq, req) => pathReq,
    })
  )
})

app.get('/', (req, res) => res.json({ success: true, message: 'API Gateway is running' }))

const PORT = process.env.PORT || 4000
app.listen(PORT, () => console.log(`API Gateway running on port ${PORT}`))
'''

files['frontend-app/package.json'] = '''{
  "name": "frontend-app",
  "version": "1.0.0",
  "private": true,
  "type": "module",
  "scripts": {
    "dev": "vite",
    "build": "vite build",
    "preview": "vite preview"
  },
  "dependencies": {
    "axios": "^1.5.1",
    "react": "^18.3.1",
    "react-dom": "^18.3.1",
    "react-router-dom": "^6.16.0"
  },
  "devDependencies": {
    "@vitejs/plugin-react": "^4.3.1",
    "autoprefixer": "^10.4.20",
    "postcss": "^8.4.41",
    "tailwindcss": "^3.4.5",
    "vite": "^5.4.1"
  }
}
'''
files['frontend-app/.env.example'] = '''VITE_API_URL=http://localhost:4000/api
'''
files['frontend-app/vite.config.js'] = '''import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'

export default defineConfig({
  plugins: [react()],
})
'''
files['frontend-app/postcss.config.js'] = '''export default {
  plugins: {
    tailwindcss: {},
    autoprefixer: {},
  },
}
'''
files['frontend-app/tailwind.config.js'] = '''export default {
  content: ['./index.html', './src/**/*.{js,jsx}'],
  theme: {
    extend: {
      colors: {
        primary: '#FF6B00',
        secondary: '#FFA94D',
        background: '#FFF4E6',
      },
    },
  },
  plugins: [],
}
'''
files['frontend-app/index.html'] = '''<!DOCTYPE html>
<html lang="en">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=device-width, initial-scale=1.0" />
    <title>Urban Bites</title>
  </head>
  <body class="bg-background text-gray-900">
    <div id="root"></div>
    <script type="module" src="/src/main.jsx"></script>
  </body>
</html>
'''
files['frontend-app/src/main.jsx'] = '''import React from 'react'
import ReactDOM from 'react-dom/client'
import App from './App'
import './index.css'

ReactDOM.createRoot(document.getElementById('root')).render(
  <React.StrictMode>
    <App />
  </React.StrictMode>
)
'''
files['frontend-app/src/index.css'] = '''@tailwind base;
@tailwind components;
@tailwind utilities;

:root {
  color-scheme: light;
}

body {
  @apply bg-background text-gray-900 min-h-screen;
}
'''
files['frontend-app/src/App.jsx'] = '''import { useEffect, useState } from 'react'
import { BrowserRouter as Router, Routes, Route, Navigate } from 'react-router-dom'
import axios from 'axios'
import Navbar from './components/Navbar'
import Home from './pages/Home'
import AuthPage from './pages/AuthPage'
import CartPage from './pages/CartPage'
import OrdersPage from './pages/OrdersPage'
import AdminDashboard from './pages/AdminDashboard'
import DeliveryDashboard from './pages/DeliveryDashboard'
import Toast from './components/Toast'

const api = axios.create({ baseURL: import.meta.env.VITE_API_URL })

function App() {
  const [user, setUser] = useState(JSON.parse(localStorage.getItem('urbanbites_user')) || null)
  const [token, setToken] = useState(localStorage.getItem('urbanbites_token') || '')
  const [toast, setToast] = useState(null)
  const [cart, setCart] = useState(JSON.parse(localStorage.getItem('urbanbites_cart')) || [])

  useEffect(() => {
    if (token) {
      api.defaults.headers.common.Authorization = `Bearer ${token}`
    }
  }, [token])

  useEffect(() => {
    localStorage.setItem('urbanbites_cart', JSON.stringify(cart))
  }, [cart])

  const handleLogin = (userData, accessToken) => {
    setUser(userData)
    setToken(accessToken)
    localStorage.setItem('urbanbites_user', JSON.stringify(userData))
    localStorage.setItem('urbanbites_token', accessToken)
    setToast({ type: 'success', message: 'Logged in successfully' })
  }

  const handleLogout = () => {
    setUser(null)
    setToken('')
    setCart([])
    localStorage.removeItem('urbanbites_user')
    localStorage.removeItem('urbanbites_token')
    localStorage.removeItem('urbanbites_cart')
    setToast({ type: 'info', message: 'Logged out' })
  }

  const addToCart = (item) => {
    setCart((current) => {
      const existing = current.find((cartItem) => cartItem.itemId === item.itemId)
      if (existing) {
        return current.map((cartItem) =>
          cartItem.itemId === item.itemId
            ? { ...cartItem, quantity: cartItem.quantity + 1 }
            : cartItem
        )
      }
      return [...current, { ...item, quantity: 1 }]
    })
    setToast({ type: 'success', message: 'Added to cart' })
  }

  const updateCartItem = (itemId, quantity) => {
    setCart((current) => current.map((item) => (item.itemId === itemId ? { ...item, quantity } : item)))
  }

  const clearCart = () => {
    setCart([])
  }

  const showToast = (message, type = 'success') => {
    setToast({ message, type })
  }

  return (
    <Router>
      <div className="min-h-screen bg-background">
        <Navbar user={user} onLogout={handleLogout} />
        <div className="mx-auto max-w-7xl px-4 py-6">
          <Routes>
            <Route path="/" element={<Home addToCart={addToCart} showToast={showToast} />} />
            <Route path="/login" element={<AuthPage onLogin={handleLogin} />} />
            <Route
              path="/cart"
              element={
                <CartPage
                  cart={cart}
                  user={user}
                  clearCart={clearCart}
                  updateCartItem={updateCartItem}
                  api={api}
                  showToast={showToast}
                />
              }
            />
            <Route path="/orders" element={<OrdersPage user={user} api={api} showToast={showToast} />} />
            <Route path="/admin" element={user?.role === 'admin' ? <AdminDashboard api={api} /> : <Navigate to="/" />} />
            <Route path="/delivery" element={user?.role === 'delivery' ? <DeliveryDashboard api={api} user={user} /> : <Navigate to="/" />} />
            <Route path="*" element={<div className="text-center py-20 text-xl">Page not found</div>} />
          </Routes>
        </div>
        {toast && <Toast message={toast.message} type={toast.type} onClose={() => setToast(null)} />}
      </div>
    </Router>
  )
}

export default App
'''
files['frontend-app/src/components/Navbar.jsx'] = '''import { Link } from 'react-router-dom'

const Navbar = ({ user, onLogout }) => {
  return (
    <header className="bg-white shadow-sm">
      <div className="mx-auto flex max-w-7xl items-center justify-between px-4 py-4">
        <Link to="/" className="text-2xl font-bold text-primary">
          Urban Bites
        </Link>
        <div className="flex items-center gap-4">
          <Link to="/" className="text-sm font-medium text-gray-700 hover:text-primary">
            Restaurants
          </Link>
          {user && (
            <>
              <Link to="/cart" className="text-sm text-gray-700 hover:text-primary">
                Cart
              </Link>
              <Link to="/orders" className="text-sm text-gray-700 hover:text-primary">
                Orders
              </Link>
            </>
          )}
          {user?.role === 'admin' && (
            <Link to="/admin" className="text-sm text-gray-700 hover:text-primary">
              Admin
            </Link>
          )}
          {user?.role === 'delivery' && (
            <Link to="/delivery" className="text-sm text-gray-700 hover:text-primary">
              Delivery
            </Link>
          )}
          {!user ? (
            <Link to="/login" className="rounded-full bg-primary px-4 py-2 text-white shadow-sm hover:bg-orange-600">
              Login
            </Link>
          ) : (
            <button onClick={onLogout} className="rounded-full bg-secondary px-4 py-2 text-white shadow-sm hover:bg-orange-500">
              Logout
            </button>
          )}
        </div>
      </div>
    </header>
  )
}

export default Navbar
'''
files['frontend-app/src/components/Toast.jsx'] = '''import { useEffect } from 'react'

const Toast = ({ message, type = 'success', onClose }) => {
  useEffect(() => {
    const timer = setTimeout(onClose, 3200)
    return () => clearTimeout(timer)
  }, [onClose])

  return (
    <div className="fixed bottom-6 right-6 z-50 max-w-sm rounded-xl border border-orange-200 bg-white p-4 shadow-xl">
      <div className="font-semibold text-sm uppercase tracking-wide text-orange-600">{type}</div>
      <p className="mt-2 text-sm text-gray-700">{message}</p>
    </div>
  )
}

export default Toast
'''
files['frontend-app/src/pages/Home.jsx'] = '''import { useEffect, useState } from 'react'
import axios from 'axios'
import RestaurantCard from '../components/RestaurantCard'

const Home = ({ addToCart, showToast }) => {
  const [restaurants, setRestaurants] = useState([])
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    const fetchRestaurants = async () => {
      try {
        const response = await axios.get(`${import.meta.env.VITE_API_URL}/restaurants`)
        setRestaurants(response.data.data)
      } catch (error) {
        showToast('Unable to load restaurants', 'error')
      } finally {
        setLoading(false)
      }
    }
    fetchRestaurants()
  }, [])

  return (
    <div>
      <div className="mb-6 flex flex-col gap-2">
        <h1 className="text-3xl font-bold text-primary">Explore Nearby Restaurants</h1>
        <p className="text-gray-600">Choose from top restaurants, add favorites to cart and place your order.</p>
      </div>
      <div className="grid gap-6 md:grid-cols-2 xl:grid-cols-3">
        {loading
          ? Array.from({ length: 6 }).map((_, idx) => (
              <div key={idx} className="h-56 animate-pulse rounded-3xl bg-white p-6 shadow-sm"></div>
            ))
          : restaurants.map((restaurant) => (
              <RestaurantCard key={restaurant._id} restaurant={restaurant} addToCart={addToCart} showToast={showToast} />
            ))}
      </div>
    </div>
  )
}

export default Home
'''
files['frontend-app/src/components/RestaurantCard.jsx'] = '''const RestaurantCard = ({ restaurant, addToCart, showToast }) => {
  const sampleItem = {
    itemId: `${restaurant._id}-item-1`,
    restaurantId: restaurant._id,
    name: `${restaurant.name} Special`,
    price: 12.99,
  }

  return (
    <div className="rounded-3xl border border-orange-100 bg-white p-6 shadow-sm">
      <div className="mb-4 flex items-center justify-between">
        <div>
          <h2 className="text-xl font-semibold text-gray-900">{restaurant.name}</h2>
          <p className="text-sm text-gray-500">{restaurant.location || 'City center'}</p>
        </div>
        <div className="rounded-full bg-orange-100 px-3 py-1 text-sm font-bold text-orange-700">{restaurant.rating?.toFixed(1)}</div>
      </div>
      <p className="mb-6 text-gray-600">{restaurant.description || 'Delicious meals with fast delivery.'}</p>
      <button
        onClick={() => {
          addToCart(sampleItem)
          showToast('Item added to cart')
        }}
        className="rounded-2xl bg-primary px-5 py-3 text-white shadow hover:bg-orange-600"
      >
        Add signature dish
      </button>
    </div>
  )
}

export default RestaurantCard
'''
files['frontend-app/src/pages/AuthPage.jsx'] = '''import { useState } from 'react'
import axios from 'axios'
import { useNavigate } from 'react-router-dom'

const AuthPage = ({ onLogin }) => {
  const [isRegister, setIsRegister] = useState(false)
  const [form, setForm] = useState({ name: '', email: '', password: '', role: 'user' })
  const [message, setMessage] = useState('')
  const navigate = useNavigate()

  const handleChange = (event) => {
    setForm({ ...form, [event.target.name]: event.target.value })
  }

  const handleSubmit = async (event) => {
    event.preventDefault()
    try {
      const endpoint = isRegister ? '/auth/register' : '/auth/login'
      const response = await axios.post(`${import.meta.env.VITE_API_URL}${endpoint}`, form)
      const { user, token } = response.data.data
      onLogin(user, token)
      navigate('/')
    } catch (error) {
      setMessage(error.response?.data?.message || 'Authentication failed')
    }
  }

  return (
    <div className="mx-auto max-w-xl rounded-3xl bg-white p-8 shadow-xl">
      <h1 className="text-3xl font-bold text-primary">{isRegister ? 'Create account' : 'Login'}</h1>
      <p className="mb-6 text-gray-600">{isRegister ? 'Join Urban Bites to order your favorite meals.' : 'Sign in to manage orders and deliveries.'}</p>
      <form onSubmit={handleSubmit} className="space-y-4">
        {isRegister && (
          <input
            name="name"
            value={form.name}
            onChange={handleChange}
            placeholder="Full name"
            className="w-full rounded-2xl border border-orange-200 px-4 py-3"
            required
          />
        )}
        <input
          name="email"
          type="email"
          value={form.email}
          onChange={handleChange}
          placeholder="Email address"
          className="w-full rounded-2xl border border-orange-200 px-4 py-3"
          required
        />
        <input
          name="password"
          type="password"
          value={form.password}
          onChange={handleChange}
          placeholder="Password"
          className="w-full rounded-2xl border border-orange-200 px-4 py-3"
          required
        />
        {isRegister && (
          <select name="role" value={form.role} onChange={handleChange} className="w-full rounded-2xl border border-orange-200 px-4 py-3">
            <option value="user">User</option>
            <option value="admin">Admin</option>
            <option value="restaurant">Restaurant</option>
            <option value="delivery">Delivery</option>
          </select>
        )}
        <button type="submit" className="w-full rounded-2xl bg-primary px-4 py-3 text-white shadow hover:bg-orange-600">
          {isRegister ? 'Register' : 'Login'}
        </button>
      </form>
      {message && <p className="mt-4 text-sm text-red-600">{message}</p>}
      <div className="mt-6 text-center text-sm text-gray-600">
        <button onClick={() => setIsRegister((value) => !value)} className="font-semibold text-orange-600">
          {isRegister ? 'Already have an account? Login' : 'Create a new account'}
        </button>
      </div>
    </div>
  )
}

export default AuthPage
'''
files['frontend-app/src/pages/CartPage.jsx'] = '''import { useMemo } from 'react'

const CartPage = ({ cart, user, clearCart, updateCartItem, api, showToast }) => {
  const total = useMemo(() => cart.reduce((sum, item) => sum + item.price * item.quantity, 0), [cart])

  const handlePlaceOrder = async () => {
    if (!user) return showToast('Please login first', 'error')
    if (!cart.length) return showToast('Cart is empty', 'error')
    try {
      const orderPayload = {
        userId: user.id || user._id || user.email,
        restaurantId: cart[0]?.restaurantId || 'default',
        items: cart,
        total,
      }
      await api.post('/orders', orderPayload)
      clearCart()
      showToast('Order placed successfully')
    } catch (error) {
      showToast('Unable to place order', 'error')
    }
  }

  return (
    <div>
      <h1 className="mb-4 text-3xl font-bold text-primary">Your Cart</h1>
      <div className="space-y-4">
        {cart.length === 0 ? (
          <div className="rounded-3xl border border-orange-100 bg-white p-10 text-center text-gray-600">Your cart is empty.</div>
        ) : (
          cart.map((item) => (
            <div key={item.itemId} className="rounded-3xl border border-orange-100 bg-white p-6 shadow-sm">
              <div className="flex items-center justify-between gap-4">
                <div>
                  <h2 className="font-semibold text-gray-900">{item.name}</h2>
                  <p className="text-sm text-gray-600">Qty: {item.quantity}</p>
                </div>
                <div className="text-lg font-semibold text-primary">${(item.price * item.quantity).toFixed(2)}</div>
              </div>
              <div className="mt-3 flex items-center gap-3">
                <button
                  onClick={() => updateCartItem(item.itemId, Math.max(item.quantity - 1, 1))}
                  className="rounded-full border border-orange-200 px-3 py-1 text-orange-600"
                >
                  -
                </button>
                <button
                  onClick={() => updateCartItem(item.itemId, item.quantity + 1)}
                  className="rounded-full border border-orange-200 px-3 py-1 text-orange-600"
                >
                  +
                </button>
              </div>
            </div>
          ))
        )}
      </div>
      {cart.length > 0 && (
        <div className="mt-8 rounded-3xl bg-white p-6 shadow-sm">
          <div className="flex items-center justify-between text-lg font-semibold">
            <span>Total</span>
            <span>${total.toFixed(2)}</span>
          </div>
          <button onClick={handlePlaceOrder} className="mt-6 w-full rounded-2xl bg-primary px-4 py-3 text-white shadow hover:bg-orange-600">
            Place Order
          </button>
        </div>
      )}
    </div>
  )
}

export default CartPage
'''
files['frontend-app/src/pages/OrdersPage.jsx'] = '''import { useEffect, useState } from 'react'

const OrdersPage = ({ user, api, showToast }) => {
  const [orders, setOrders] = useState([])
  const [loading, setLoading] = useState(false)

  useEffect(() => {
    if (!user) return
    const fetchOrders = async () => {
      setLoading(true)
      try {
        const userId = user.id || user._id || user.email
        const response = await api.get(`/orders/${userId}`)
        setOrders(response.data.data)
      } catch (error) {
        showToast('Unable to load orders', 'error')
      } finally {
        setLoading(false)
      }
    }
    fetchOrders()
  }, [user])

  if (!user) {
    return <div className="rounded-3xl bg-white p-10 text-center text-gray-600">Please login to view your orders.</div>
  }

  return (
    <div>
      <h1 className="mb-4 text-3xl font-bold text-primary">My Orders</h1>
      {loading ? (
        <div className="space-y-4">
          {Array.from({ length: 3 }).map((_, idx) => (
            <div key={idx} className="h-28 animate-pulse rounded-3xl bg-white p-6"></div>
          ))}
        </div>
      ) : orders.length === 0 ? (
        <div className="rounded-3xl bg-white p-10 text-center text-gray-600">No orders yet.</div>
      ) : (
        <div className="space-y-4">
          {orders.map((order) => (
            <div key={order._id} className="rounded-3xl border border-orange-100 bg-white p-6 shadow-sm">
              <div className="flex items-center justify-between">
                <div>
                  <p className="text-sm text-gray-500">Order ID: {order._id}</p>
                  <h2 className="text-xl font-semibold text-gray-900">{order.status.toUpperCase()}</h2>
                </div>
                <span className="rounded-full bg-orange-100 px-3 py-1 text-sm text-orange-700">${order.total.toFixed(2)}</span>
              </div>
              <p className="mt-4 text-sm text-gray-600">Placed on {new Date(order.createdAt).toLocaleDateString()}</p>
            </div>
          ))}
        </div>
      )}
    </div>
  )
}

export default OrdersPage
'''
files['frontend-app/src/pages/AdminDashboard.jsx'] = '''import { useEffect, useState } from 'react'

const AdminDashboard = ({ api }) => {
  const [stats, setStats] = useState({ restaurants: 0, orders: 0 })

  useEffect(() => {
    const loadStats = async () => {
      try {
        const restaurants = await api.get('/restaurants')
        const orders = await api.get('/orders/user')
        setStats({ restaurants: restaurants.data.data.length, orders: orders.data.data.length })
      } catch (error) {
        // no-op
      }
    }
    loadStats()
  }, [])

  return (
    <div>
      <h1 className="mb-4 text-3xl font-bold text-primary">Admin Dashboard</h1>
      <div className="grid gap-6 md:grid-cols-2">
        <div className="rounded-3xl bg-white p-6 shadow-sm">
          <p className="text-sm uppercase tracking-[0.2em] text-orange-500">Restaurants</p>
          <p className="mt-4 text-4xl font-bold text-gray-900">{stats.restaurants}</p>
        </div>
        <div className="rounded-3xl bg-white p-6 shadow-sm">
          <p className="text-sm uppercase tracking-[0.2em] text-orange-500">Orders</p>
          <p className="mt-4 text-4xl font-bold text-gray-900">{stats.orders}</p>
        </div>
      </div>
    </div>
  )
}

export default AdminDashboard
'''
files['frontend-app/src/pages/DeliveryDashboard.jsx'] = '''import { useEffect, useState } from 'react'

const DeliveryDashboard = ({ user, api }) => {
  const [tasks, setTasks] = useState([])

  useEffect(() => {
    const fetchTasks = async () => {
      try {
        if (!user) return
        const response = await api.get(`/delivery/${user.id || user._id || user.email}`)
        setTasks([response.data.data])
      } catch (error) {
        setTasks([])
      }
    }
    fetchTasks()
  }, [user])

  return (
    <div>
      <h1 className="mb-4 text-3xl font-bold text-primary">Delivery Dashboard</h1>
      {tasks.length === 0 ? (
        <div className="rounded-3xl bg-white p-10 text-center text-gray-600">No delivery tasks assigned yet.</div>
      ) : (
        <div className="space-y-4">
          {tasks.map((task) => (
            <div key={task._id} className="rounded-3xl bg-white p-6 shadow-sm">
              <p className="text-sm text-orange-500">Order: {task.orderId}</p>
              <h2 className="mt-2 text-2xl font-semibold text-gray-900">{task.status}</h2>
              <p className="mt-2 text-gray-600">ETA: {task.eta}</p>
            </div>
          ))}
        </div>
      )}
    </div>
  )
}

export default DeliveryDashboard
'''

files['docker-compose.yml'] = '''version: '3.8'
services:
  api-gateway:
    build: ./api-gateway
    ports:
      - '4000:4000'
    env_file:
      - ./api-gateway/.env.example
  auth-service:
    build: ./auth-service
    ports:
      - '5001:5001'
    env_file:
      - ./auth-service/.env.example
  user-service:
    build: ./user-service
    ports:
      - '5002:5002'
    env_file:
      - ./user-service/.env.example
  restaurant-service:
    build: ./restaurant-service
    ports:
      - '5003:5003'
    env_file:
      - ./restaurant-service/.env.example
  menu-service:
    build: ./menu-service
    ports:
      - '5004:5004'
    env_file:
      - ./menu-service/.env.example
  cart-service:
    build: ./cart-service
    ports:
      - '5005:5005'
    env_file:
      - ./cart-service/.env.example
  order-service:
    build: ./order-service
    ports:
      - '5006:5006'
    env_file:
      - ./order-service/.env.example
  payment-service:
    build: ./payment-service
    ports:
      - '5007:5007'
    env_file:
      - ./payment-service/.env.example
  delivery-service:
    build: ./delivery-service
    ports:
      - '5008:5008'
    env_file:
      - ./delivery-service/.env.example
  notification-service:
    build: ./notification-service
    ports:
      - '5009:5009'
    env_file:
      - ./notification-service/.env.example
  review-service:
    build: ./review-service
    ports:
      - '5010:5010'
    env_file:
      - ./review-service/.env.example
  frontend:
    build: ./frontend-app
    ports:
      - '5173:5173'
    env_file:
      - ./frontend-app/.env.example
'''
files['README.md'] = '''# Urban Bites - Food Ordering & Delivery Platform

## Project Overview
Urban Bites is a modern food ordering and delivery mini-platform built with a microservices architecture. It includes a React + Tailwind frontend, an Express API gateway, and multiple backend services for auth, users, restaurants, menus, cart, orders, payments, delivery, notifications, and reviews.

## Architecture
Frontend → API Gateway → Microservices → MongoDB Atlas

## Tech Stack
- React + Vite + Tailwind CSS
- Node.js + Express
- MongoDB Atlas
- Mongoose
- JWT Authentication
- Docker + Docker Compose

## Microservices
- `api-gateway`
- `auth-service`
- `user-service`
- `restaurant-service`
- `menu-service`
- `cart-service`
- `order-service`
- `payment-service`
- `delivery-service`
- `notification-service`
- `review-service`
- `frontend-app`

## Setup Guide
1. Create MongoDB Atlas cluster.
2. Create a database user and whitelist your IP address.
3. Copy `.env.example` files in each service and update with your Atlas connection values.
4. Install dependencies for each project.

## MongoDB Atlas Setup
Use a connection string like:

```bash
MONGO_URI=mongodb+srv://<username>:<password>@cluster.mongodb.net/food-app
JWT_SECRET=secret123
PORT=5001
```

## Install Dependencies
Each service and frontend app needs dependencies installed. Example:

```bash
cd auth-service
npm install
```

For the frontend:

```bash
cd frontend-app
npm install
```

## Run Services
Run the API gateway and backend services individually or use Docker Compose.

### Local Node
```bash
cd auth-service && npm run dev
cd user-service && npm run dev
cd restaurant-service && npm run dev
cd menu-service && npm run dev
cd cart-service && npm run dev
cd order-service && npm run dev
cd payment-service && npm run dev
cd delivery-service && npm run dev
cd notification-service && npm run dev
cd review-service && npm run dev
cd api-gateway && npm run dev
```

### Frontend
```bash
cd frontend-app
npm run dev
```

## API Endpoints
- `POST /api/auth/register`
- `POST /api/auth/login`
- `GET /api/restaurants`
- `GET /api/menu`
- `PUT /api/cart/:userId`
- `POST /api/orders`
- `POST /api/payments/capture`
- `GET /api/reviews/:restaurantId`

## Screenshots (UI Description)
- Orange-themed home page with restaurant cards.
- Responsive navbar with login/logout and role-aware links.
- Cart page with item controls and order checkout.
- Orders page with status cards.
- Admin and delivery dashboards for service users.

## Future Improvements
- Add real restaurant menu browsing
- Connect payment service to Stripe
- Add role-based admin endpoints
- Add WebSocket order tracking
- Add end-to-end tests
'''

for path, content in files.items():
    full_path = root / path
    full_path.parent.mkdir(parents=True, exist_ok=True)
    with open(full_path, 'w', encoding='utf-8') as fh:
        fh.write(content)

print('Project files generated successfully.')
