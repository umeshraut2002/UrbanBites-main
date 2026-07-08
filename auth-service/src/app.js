const express = require('express')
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
