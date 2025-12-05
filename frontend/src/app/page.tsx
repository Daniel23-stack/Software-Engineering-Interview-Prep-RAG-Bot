'use client'

import { useEffect } from 'react'
import { useRouter } from 'next/navigation'
import { useAuth } from '@/lib/auth'
import Navbar from '@/components/Navbar'
import ChatInterface from '@/components/ChatInterface'
import FileUpload from '@/components/FileUpload'
import DocumentList from '@/components/DocumentList'

export default function Home() {
  const { isAuthenticated } = useAuth()
  const router = useRouter()

  useEffect(() => {
    if (!isAuthenticated) {
      router.push('/login')
    }
  }, [isAuthenticated, router])

  if (!isAuthenticated) {
    return null
  }

  return (
    <div className="min-h-screen bg-gray-50">
      <Navbar />
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        <div className="grid grid-cols-1 lg:grid-cols-3 gap-8">
          <div className="lg:col-span-1">
            <div className="bg-white rounded-lg shadow p-6 mb-6">
              <h2 className="text-lg font-semibold mb-4">Upload Documents</h2>
              <FileUpload />
            </div>
            <div className="bg-white rounded-lg shadow p-6">
              <h2 className="text-lg font-semibold mb-4">Your Documents</h2>
              <DocumentList />
            </div>
          </div>
          <div className="lg:col-span-2">
            <div className="bg-white rounded-lg shadow">
              <ChatInterface />
            </div>
          </div>
        </div>
      </div>
    </div>
  )
}

