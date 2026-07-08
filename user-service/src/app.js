const express = require('express')
const cors = require('cors')
const morgan = require('morgan')
const connectDB = require('./config/db')
const errorHandler = require('./middlewares/errorMiddleware')
const userRoutes = require('./routes/userRoutes')

const app = express()

app.use(cors())
app.use(express.json())
app.use(morgan('dev'))

connectDB()

app.use('/api/users', userRoutes)
app.use(errorHandler)

const PORT = process.env.PORT || 5002
app.listen(PORT, () => {
  console.log(`User service running on port ${PORT}`)
})
