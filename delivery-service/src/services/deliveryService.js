const Delivery = require('../models/Delivery')

const createDelivery = async (data) => {
  const delivery = new Delivery(data)
  return await delivery.save()
}

const getDeliveryByOrder = async (orderId) => {
  return await Delivery.findOne({ orderId })
}

const updateDeliveryStatus = async (orderId, data) => {
  return await Delivery.findOneAndUpdate({ orderId }, data, { new: true })
}

module.exports = {
  createDelivery,
  getDeliveryByOrder,
  updateDeliveryStatus,
}
