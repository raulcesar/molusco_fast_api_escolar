import type { AuthToken, User } from '../types/api'

import { api } from './http'

export async function register(payload: { full_name: string; email: string; password: string }) {
  const { data } = await api.post<User>('/auth/register', payload)
  return data
}

export async function login(payload: { email: string; password: string }) {
  const { data } = await api.post<AuthToken>('/auth/login', payload)
  return data
}

export async function getMe() {
  const { data } = await api.get<User>('/auth/me')
  return data
}
