'use client'

import { useState, useEffect } from 'react'
import { documentsAPI, Document } from '@/lib/api'

export default function DocumentList() {
  const [documents, setDocuments] = useState<Document[]>([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')

  const fetchDocuments = async () => {
    try {
      setLoading(true)
      const docs = await documentsAPI.list()
      setDocuments(docs)
      setError('')
    } catch (err: any) {
      setError('Failed to load documents')
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    fetchDocuments()
    
    // Listen for document updates
    const handleUpdate = () => {
      fetchDocuments()
    }
    window.addEventListener('documents-updated', handleUpdate)
    
    return () => {
      window.removeEventListener('documents-updated', handleUpdate)
    }
  }, [])

  const handleDelete = async (id: number) => {
    if (!confirm('Are you sure you want to delete this document?')) {
      return
    }

    try {
      await documentsAPI.delete(id)
      fetchDocuments()
    } catch (err: any) {
      setError('Failed to delete document')
    }
  }

  if (loading) {
    return <div className="text-gray-500 text-sm">Loading documents...</div>
  }

  if (error) {
    return <div className="text-red-600 text-sm">{error}</div>
  }

  if (documents.length === 0) {
    return (
      <div className="text-gray-500 text-sm">
        No documents uploaded yet. Upload your first document to get started!
      </div>
    )
  }

  return (
    <div className="space-y-2">
      {documents.map((doc) => (
        <div
          key={doc.id}
          className="flex items-center justify-between p-3 bg-gray-50 rounded-lg hover:bg-gray-100"
        >
          <div className="flex-1 min-w-0">
            <p className="text-sm font-medium text-gray-900 truncate">
              {doc.filename}
            </p>
            <p className="text-xs text-gray-500">
              {doc.chunk_count} chunks •{' '}
              {new Date(doc.uploaded_at).toLocaleDateString()}
            </p>
          </div>
          <button
            onClick={() => handleDelete(doc.id)}
            className="ml-2 text-red-600 hover:text-red-800 text-sm"
            title="Delete document"
          >
            <svg
              className="w-5 h-5"
              fill="none"
              stroke="currentColor"
              viewBox="0 0 24 24"
            >
              <path
                strokeLinecap="round"
                strokeLinejoin="round"
                strokeWidth={2}
                d="M19 7l-.867 12.142A2 2 0 0116.138 21H7.862a2 2 0 01-1.995-1.858L5 7m5 4v6m4-6v6m1-10V4a1 1 0 00-1-1h-4a1 1 0 00-1 1v3M4 7h16"
              />
            </svg>
          </button>
        </div>
      ))}
    </div>
  )
}

