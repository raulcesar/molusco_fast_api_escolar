import type { Conversation, ConversationStatus } from '../types/api'

import { api } from './http'

export async function listConversations(params: {
  q?: string
  status?: ConversationStatus
  offset?: number
  limit?: number
}) {
  const { data } = await api.get<Conversation[]>('/conversations', { params })
  return data
}

export async function getConversation(conversationId: number) {
  const { data } = await api.get<Conversation>(`/conversations/${conversationId}`)
  return data
}

export async function createConversation(payload: { title: string; content: string }) {
  const { data } = await api.post<Conversation>('/conversations', payload)
  return data
}

export async function updateConversationStatus(conversationId: number, status: ConversationStatus) {
  const { data } = await api.patch<Conversation>(`/conversations/${conversationId}/status`, { status })
  return data
}

export async function hideConversation(conversationId: number, reason: string) {
  const { data } = await api.post<Conversation>(`/conversations/${conversationId}/hide`, { reason })
  return data
}

export async function unhideConversation(conversationId: number, reason: string) {
  const { data } = await api.post<Conversation>(`/conversations/${conversationId}/unhide`, { reason })
  return data
}
