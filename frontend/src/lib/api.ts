import axios from 'axios'

const API_URL = process.env.NEXT_PUBLIC_BACKEND_API_URL || 'http://localhost:8000'

const api = axios.create({
  baseURL: API_URL,
  headers: {
    'Content-Type': 'application/json',
  },
})

// Add token to requests
api.interceptors.request.use((config) => {
  const token = localStorage.getItem('token')
  if (token) {
    config.headers.Authorization = `Bearer ${token}`
  }
  return config
})

// Handle 401 errors
api.interceptors.response.use(
  (response) => response,
  (error) => {
    if (error.response?.status === 401) {
      localStorage.removeItem('token')
      window.location.href = '/login'
    }
    return Promise.reject(error)
  }
)

export interface User {
  id: number
  email: string
}

export interface Document {
  id: number
  filename: string
  uploaded_at: string
  processed_at: string | null
  chunk_count: number
}

export interface ChatResponse {
  answer: string
  sources: Array<{
    filename: string
    document_id: number | null
  }>
  chunks_used: number
}

// Auth API
export const authAPI = {
  register: async (email: string, password: string): Promise<User> => {
    const response = await api.post('/auth/register', { email, password })
    return response.data
  },

  login: async (email: string, password: string): Promise<{ access_token: string; token_type: string }> => {
    const formData = new FormData()
    formData.append('username', email)
    formData.append('password', password)
    const response = await api.post('/auth/login', formData, {
      headers: {
        'Content-Type': 'multipart/form-data',
      },
    })
    return response.data
  },
}

// Documents API
export const documentsAPI = {
  upload: async (file: File): Promise<Document> => {
    const formData = new FormData()
    formData.append('file', file)
    const response = await api.post('/api/documents/upload', formData, {
      headers: {
        'Content-Type': 'multipart/form-data',
      },
    })
    return response.data
  },

  list: async (): Promise<Document[]> => {
    const response = await api.get('/api/documents')
    return response.data
  },

  delete: async (documentId: number): Promise<void> => {
    await api.delete(`/api/documents/${documentId}`)
  },
}

// Chat API
export const chatAPI = {
  sendMessage: async (message: string): Promise<ChatResponse> => {
    const response = await api.post('/api/chat', { message })
    return response.data
  },
}

