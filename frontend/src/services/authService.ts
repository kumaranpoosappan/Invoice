import api from './api'
import { LoginResponse } from '../types'

export const authService = {
  async login(username: string, password: string): Promise<LoginResponse> {
    // Using form data for OAuth2 password flow
    const formData = new URLSearchParams()
    formData.append('username', username)
    formData.append('password', password)
    
    const response = await api.post<LoginResponse>('/auth/login', formData, {
      headers: {
        'Content-Type': 'application/x-www-form-urlencoded',
      },
    })
    return response.data
  },
  
  async loginJson(username: string, password: string): Promise<LoginResponse> {
    const response = await api.post<LoginResponse>('/auth/login/json', {
      username,
      password,
    })
    return response.data
  },
  
  async getCurrentUser() {
    const response = await api.get('/auth/me')
    return response.data
  },
  
  async logout() {
    const response = await api.post('/auth/logout')
    return response.data
  },
}
