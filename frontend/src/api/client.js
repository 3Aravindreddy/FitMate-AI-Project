// Centralized API client
const API_BASE = import.meta.env.VITE_API_BASE_URL || '/api'

async function request(path, options = {}) {
  const response = await fetch(`${API_BASE}${path}`, {
    headers: { 'Content-Type': 'application/json', ...(options.headers || {}) },
    ...options,
  })
  if (!response.ok) {
    let message = `Error ${response.status}`
    try {
      const payload = await response.json()
      if (Array.isArray(payload.detail)) {
        message = payload.detail.map((e) => e.msg || 'Invalid input').join(' ')
      } else if (payload.detail) {
        message = payload.detail
      }
    } catch { /* non-JSON error */ }
    const error = new Error(message)
    error.status = response.status
    throw error
  }
  return response.json()
}

export const api = {
  getHealth: () => request('/health'),
  signup: (data) => request('/auth/signup', { method: 'POST', body: JSON.stringify(data) }),
  login: (data) => request('/auth/login', { method: 'POST', body: JSON.stringify(data) }),
  listProfiles: () => request('/profiles'),
  getProfile: (userId) => request(`/profiles/${userId}`),
  createProfile: (data) => request('/profiles', { method: 'POST', body: JSON.stringify(data) }),
  updateProfile: (userId, data) => request(`/profiles/${userId}`, { method: 'PATCH', body: JSON.stringify(data) }),
  generateRecommendation: (data) => request('/recommendations', { method: 'POST', body: JSON.stringify(data) }),
  getLatestRecommendation: (userId) => request(`/recommendations/latest/${userId}`),
  modifyRecommendation: (id, data) => request(`/recommendations/${id}/modify`, { method: 'POST', body: JSON.stringify(data) }),
  recordCompletion: (data) => request('/completions', { method: 'POST', body: JSON.stringify(data) }),
  getActivitySummary: (userId) => request(`/completions/${userId}`),
  getChatHistory: (userId) => request(`/chat/${userId}`),
  sendChatMessage: (data) => request('/chat', { method: 'POST', body: JSON.stringify(data) }),
}
