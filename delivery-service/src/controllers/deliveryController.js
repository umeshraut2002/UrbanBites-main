const {
  createDelivery,
  getDeliveryByOrder,
  updateDeliveryStatus,
} = require('../services/deliveryService')

const scheduleDelivery = async (req, res, next) => {
  try {
    const delivery = await createDelivery(req.body)
    res.status(201).json(delivery)
  } catch (error) {
    next(error)
  }
}

const fetchDelivery = async (req, res, next) => {
  try {
    const delivery = await getDeliveryByOrder(req.params.orderId)
    if (!delivery) {
      return res.status(404).json({ message: 'Delivery not found' })
    }
    res.json(delivery)
  } catch (error) {
    next(error)
  }
}

const updateDelivery = async (req, res, next) => {
  try {
    const delivery = await updateDeliveryStatus(req.params.orderId, req.body)
    res.json(delivery)
  } catch (error) {
    next(error)
  }
}

module.exports = {
  scheduleDelivery,
  fetchDelivery,
  updateDelivery,
}
