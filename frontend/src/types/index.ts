export interface Message {
  id: string
  role: 'user' | 'assistant'
  content: string
  sources?: Array<{
    filename: string
    document_id: number | null
  }>
  timestamp: Date
}

