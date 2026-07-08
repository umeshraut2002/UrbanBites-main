const express = require('express')
const cors = require('cors')
const morgan = require('morgan')
const connectDB = require('./config/db')
const errorHandler = require('./middlewares/errorMiddleware')
const menuRoutes = require('./routes/menuRoutes')

const app = express()

app.use(cors())
app.use(express.json())
app.use(morgan('dev'))

connectDB()

app.use('/api/menu', menuRoutes)
app.use(errorHandler)

const PORT = process.env.PORT || 5004
app.listen(PORT, () => {
  console.log(`Menu service running on port ${PORT}`)
})
