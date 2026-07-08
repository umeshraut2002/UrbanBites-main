import api from './axiosClient'

export const authAPI = {
  login: (credentials) => api.post('/api/auth/login', credentials),
  register: (data) => api.post('/api/auth/register', data),
  logout: () => localStorage.removeItem('token'),
}

export const restaurantsAPI = {
  getAll: () => api.get('/api/restaurants'),
  getOne: (id) => api.get(`/api/restaurants/${id}`),
  search: (query) => api.get(`/api/restaurants/search?q=${query}`),
}

export const menuAPI = {
  getByRestaurant: (restaurantId) => api.get(`/api/menu/restaurant/${restaurantId}`),
}

export const cartAPI = {
  get: (userId) => api.get(`/api/cart/${userId}`),
  add: (userId, item) => api.post(`/api/cart/${userId}`, item),
  remove: (userId, menuItemId) => api.delete(`/api/cart/${userId}/item/${menuItemId}`),
  clear: (userId) => api.delete(`/api/cart/${userId}`),
}

export const ordersAPI = {
  create: (orderData) => api.post('/api/orders', orderData),
  get: (orderId) => api.get(`/api/orders/${orderId}`),
  getUserOrders: (userId) => api.get(`/api/orders/user/${userId}`),
  updateStatus: (orderId, status) => api.patch(`/api/orders/${orderId}/status`, { status }),
}

export const paymentsAPI = {
  process: (paymentData) => api.post('/api/payments', paymentData),
  getByOrder: (orderId) => api.get(`/api/payments/order/${orderId}`),
}

export const deliveryAPI = {
  track: (orderId) => api.get(`/api/delivery/order/${orderId}`),
  update: (orderId, data) => api.patch(`/api/delivery/order/${orderId}`, data),
}

export const notificationsAPI = {
  get: (userId) => api.get(`/api/notifications/user/${userId}`),
  markRead: (notificationId) => api.patch(`/api/notifications/${notificationId}/read`),
}

export const reviewsAPI = {
  getByRestaurant: (restaurantId) => api.get(`/api/reviews/restaurant/${restaurantId}`),
  create: (reviewData) => api.post('/api/reviews', reviewData),
}

export const usersAPI = {
  getProfile: (userId) => api.get(`/api/users/${userId}`),
  updateProfile: (userData) => api.post('/api/users', userData),
}
