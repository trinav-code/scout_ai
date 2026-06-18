'use client'

import { useState, useRef, useEffect } from 'react'
import { api, SearchResponse } from '@/lib/api'
import PlayerCard from './PlayerCard'

interface Message {
  id: string
  type: 'user' | 'ai' | 'loading'
  content: string
  searchResults?: SearchResponse
}

export default function ChatInterface() {
  const [messages, setMessages] = useState<Message[]>([])
  const [input, setInput] = useState('')
  const [isLoading, setIsLoading] = useState(false)
  const messagesEndRef = useRef<HTMLDivElement>(null)

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' })
  }

  useEffect(() => {
    scrollToBottom()
  }, [messages])

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault()
    if (!input.trim() || isLoading) return

    const userQuery = input.trim()
    setInput('')

    // Add user message
    const userMessage: Message = {
      id: Date.now().toString(),
      type: 'user',
      content: userQuery
    }
    setMessages(prev => [...prev, userMessage])

    // Add loading message
    const loadingMessage: Message = {
      id: (Date.now() + 1).toString(),
      type: 'loading',
      content: 'Analyzing players...'
    }
    setMessages(prev => [...prev, loadingMessage])
    setIsLoading(true)

    try {
      // Call API
      const results = await api.search({ query: userQuery, max_results: 5 })

      // Remove loading message and add AI response
      setMessages(prev => {
        const filtered = prev.filter(m => m.type !== 'loading')
        return [...filtered, {
          id: (Date.now() + 2).toString(),
          type: 'ai',
          content: results.analysis,
          searchResults: results
        }]
      })
    } catch (error: any) {
      console.error('Search error:', error)

      // Remove loading and add error message
      setMessages(prev => {
        const filtered = prev.filter(m => m.type !== 'loading')
        return [...filtered, {
          id: (Date.now() + 2).toString(),
          type: 'ai',
          content: `Error: ${error.response?.data?.detail || error.message || 'Failed to search players. Make sure the backend is running.'}`
        }]
      })
    } finally {
      setIsLoading(false)
    }
  }

  const exampleQueries = [
    "Find progressive fullbacks under 25",
    "Show me young creative midfielders",
    "Find goal-scoring wingers",
    "Progressive center backs who can pass"
  ]

  return (
    <div className="glass rounded-2xl p-6 max-w-5xl mx-auto">
      {/* Messages Area */}
      <div className="mb-6 space-y-6 max-h-[500px] overflow-y-auto pr-2">
        {messages.length === 0 ? (
          <div className="text-center py-12">
            <div className="text-6xl mb-4">⚽</div>
            <h3 className="text-xl font-semibold mb-2 text-gray-300">
              Start Your Search
            </h3>
            <p className="text-gray-500 mb-6">
              Ask me anything about soccer players...
            </p>

            {/* Example Queries */}
            <div className="grid grid-cols-1 md:grid-cols-2 gap-3 max-w-2xl mx-auto">
              {exampleQueries.map((query, idx) => (
                <button
                  key={idx}
                  onClick={() => setInput(query)}
                  className="text-left p-3 rounded-lg bg-white/5 hover:bg-white/10 transition-colors border border-white/10 text-sm"
                >
                  <span className="text-primary">→</span> {query}
                </button>
              ))}
            </div>
          </div>
        ) : (
          messages.map((message) => (
            <div
              key={message.id}
              className={`flex ${message.type === 'user' ? 'justify-end' : 'justify-start'}`}
            >
              <div
                className={`max-w-[80%] ${
                  message.type === 'user'
                    ? 'bg-primary/20 border-primary/30'
                    : message.type === 'loading'
                    ? 'bg-yellow-500/10 border-yellow-500/30'
                    : 'bg-white/5 border-white/10'
                } border rounded-lg p-4`}
              >
                {message.type === 'loading' ? (
                  <div className="flex items-center gap-2">
                    <div className="w-2 h-2 bg-yellow-500 rounded-full animate-pulse"></div>
                    <div className="w-2 h-2 bg-yellow-500 rounded-full animate-pulse delay-100"></div>
                    <div className="w-2 h-2 bg-yellow-500 rounded-full animate-pulse delay-200"></div>
                    <span className="ml-2 text-sm text-gray-400">{message.content}</span>
                  </div>
                ) : (
                  <>
                    <div className="whitespace-pre-wrap text-gray-200 text-sm leading-relaxed">
                      {message.content}
                    </div>

                    {/* Player Cards */}
                    {message.searchResults && message.searchResults.top_candidates.length > 0 && (
                      <div className="mt-6 space-y-4">
                        <div className="text-sm font-semibold text-gray-400 uppercase">
                          Top Candidates ({message.searchResults.candidates_found} found)
                        </div>
                        <div className="grid grid-cols-1 gap-3">
                          {message.searchResults.top_candidates.map((candidate) => (
                            <PlayerCard key={candidate.player_id} player={candidate} />
                          ))}
                        </div>
                      </div>
                    )}
                  </>
                )}
              </div>
            </div>
          ))
        )}
        <div ref={messagesEndRef} />
      </div>

      {/* Input Area */}
      <form onSubmit={handleSubmit} className="flex gap-3">
        <input
          type="text"
          value={input}
          onChange={(e) => setInput(e.target.value)}
          placeholder="Ask about players... (e.g., 'Find progressive fullbacks under 25')"
          disabled={isLoading}
          className="flex-1 bg-white/5 border border-white/20 rounded-lg px-4 py-3 focus:outline-none focus:border-primary transition-colors disabled:opacity-50"
        />
        <button
          type="submit"
          disabled={isLoading || !input.trim()}
          className="bg-primary hover:bg-primary/80 disabled:bg-gray-600 disabled:cursor-not-allowed px-6 py-3 rounded-lg font-semibold transition-colors"
        >
          {isLoading ? 'Searching...' : 'Search'}
        </button>
      </form>

      {/* Tips */}
      <div className="mt-4 text-xs text-gray-500 text-center">
        Try asking about: position, age, league, playing style, or specific attributes
      </div>
    </div>
  )
}
