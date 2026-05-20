import type { Answer } from '../types/api'

import { api } from './http'

export async function listAnswers(conversationId: number) {
  const { data } = await api.get<Answer[]>(`/answers/conversation/${conversationId}`)
  return data
}

export async function createAnswer(conversationId: number, payload: { content: string }) {
  const { data } = await api.post<Answer>(`/answers/conversation/${conversationId}`, payload)
  return data
}

export async function markSolution(answerId: number) {
  const { data } = await api.post<Answer>(`/answers/${answerId}/mark-solution`)
  return data
}

export async function unmarkSolution(answerId: number) {
  const { data } = await api.post<Answer>(`/answers/${answerId}/unmark-solution`)
  return data
}

export async function hideAnswer(answerId: number, reason: string) {
  const { data } = await api.post<Answer>(`/answers/${answerId}/hide`, { reason })
  return data
}

export async function unhideAnswer(answerId: number, reason: string) {
  const { data } = await api.post<Answer>(`/answers/${answerId}/unhide`, { reason })
  return data
}
