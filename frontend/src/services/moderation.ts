import type { ModerationLog } from '../types/api'

import { api } from './http'

export async function listModerationLogs() {
  const { data } = await api.get<ModerationLog[]>('/moderation/logs')
  return data
}
