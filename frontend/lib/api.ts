import axios from 'axios'

const API_BASE_URL = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000'

export interface SearchRequest {
  query: string
  max_results?: number
}

export interface PlayerStats {
  minutes: number
  matches_played: number
  goals: number
  assists: number
  pass_completion_pct: number
  progressive_passes_per90: number
  tackles_interceptions_per90: number
  [key: string]: number
}

export interface Candidate {
  player_id: number
  name: string
  age: number
  team: string
  league: string
  position: string
  stats: PlayerStats
  fit_score: number
}

export interface SearchResponse {
  query: string
  candidates_found: number
  top_candidates: Candidate[]
  analysis: string
  filters_applied: Record<string, any>
}

export const api = {
  async search(request: SearchRequest): Promise<SearchResponse> {
    const response = await axios.post(`${API_BASE_URL}/api/search`, request)
    return response.data
  },

  async getHealth() {
    const response = await axios.get(`${API_BASE_URL}/api/health`)
    return response.data
  },

  async getStats() {
    const response = await axios.get(`${API_BASE_URL}/api/stats`)
    return response.data
  }
}
