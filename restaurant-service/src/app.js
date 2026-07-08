const express = require('express')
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
