export type UserRole = 'student' | 'teacher' | 'admin'

export type ConversationStatus = 'open' | 'resolved' | 'locked' | 'hidden'

export interface AuthToken {
  access_token: string
  token_type: string
}

export interface User {
  id: number
  full_name: string
  email: string
  role: UserRole
  is_active: boolean
  created_at: string
}

export interface Conversation {
  id: number
  title: string
  content: string
  author_id: number
  status: ConversationStatus
  created_at: string
  updated_at: string
}

export interface Answer {
  id: number
  content: string
  author_id: number
  conversation_id: number
  is_solution: boolean
  is_hidden: boolean
  created_at: string
  updated_at: string
}

export interface ModerationLog {
  id: number
  action: string
  target_type: string
  target_id: number
  reason: string
  moderator_id: number
  created_at: string
}
