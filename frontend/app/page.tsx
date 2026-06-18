'use client'

import { useState } from 'react'
import ChatInterface from '@/components/ChatInterface'

export default function Home() {
  return (
    <main className="min-h-screen bg-gradient-to-br from-dark via-dark to-blue-900/20">
      {/* Header */}
      <header className="border-b border-white/10 backdrop-blur-sm fixed top-0 w-full z-10">
        <div className="max-w-7xl mx-auto px-4 py-4 flex items-center justify-between">
          <div className="flex items-center gap-3">
            <div className="w-8 h-8 bg-gradient-to-r from-primary to-secondary rounded-lg flex items-center justify-center">
              <span className="text-xl">⚽</span>
            </div>
            <h1 className="text-2xl font-bold gradient-text">ScoutAI</h1>
          </div>
          <div className="text-sm text-gray-400">
            AI-Powered Soccer Scouting
          </div>
        </div>
      </header>

      {/* Main Content */}
      <div className="pt-20 px-4 pb-8">
        <div className="max-w-5xl mx-auto">
          {/* Hero Section */}
          <div className="text-center mb-8">
            <h2 className="text-4xl md:text-5xl font-bold mb-4 gradient-text">
              Discover Hidden Gems
            </h2>
            <p className="text-gray-400 text-lg max-w-2xl mx-auto">
              AI-powered scouting that analyzes players through position fit, tactical compatibility, and potential
            </p>
          </div>

          {/* Chat Interface */}
          <ChatInterface />
        </div>
      </div>
    </main>
  )
}
