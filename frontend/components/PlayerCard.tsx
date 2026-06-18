'use client'

import { Candidate } from '@/lib/api'

interface PlayerCardProps {
  player: Candidate
}

export default function PlayerCard({ player }: PlayerCardProps) {
  const getFitScoreColor = (score: number) => {
    if (score >= 8) return 'text-green-400 border-green-400/30 bg-green-400/10'
    if (score >= 6) return 'text-yellow-400 border-yellow-400/30 bg-yellow-400/10'
    return 'text-orange-400 border-orange-400/30 bg-orange-400/10'
  }

  const formatStat = (value: number) => {
    if (value === undefined || value === null) return 'N/A'
    return value.toFixed(1)
  }

  return (
    <div className="bg-white/5 border border-white/10 rounded-lg p-4 hover:bg-white/10 transition-colors">
      <div className="flex items-start justify-between mb-3">
        {/* Player Info */}
        <div>
          <h3 className="text-lg font-bold text-white">{player.name}</h3>
          <div className="flex items-center gap-3 text-sm text-gray-400 mt-1">
            <span>{player.age} years old</span>
            <span>•</span>
            <span className="text-primary font-semibold">{player.position}</span>
            <span>•</span>
            <span>{player.team}</span>
          </div>
        </div>

        {/* Fit Score */}
        <div className={`px-3 py-1 rounded-full border ${getFitScoreColor(player.fit_score)}`}>
          <span className="text-sm font-bold">{player.fit_score}/10</span>
        </div>
      </div>

      {/* Stats Grid */}
      <div className="grid grid-cols-3 gap-3 mt-4">
        <div className="bg-white/5 rounded-lg p-2">
          <div className="text-xs text-gray-500 mb-1">Matches</div>
          <div className="text-sm font-bold">{player.stats.matches_played}</div>
        </div>

        <div className="bg-white/5 rounded-lg p-2">
          <div className="text-xs text-gray-500 mb-1">Minutes</div>
          <div className="text-sm font-bold">{player.stats.minutes}</div>
        </div>

        <div className="bg-white/5 rounded-lg p-2">
          <div className="text-xs text-gray-500 mb-1">Pass %</div>
          <div className="text-sm font-bold">{formatStat(player.stats.pass_completion_pct)}%</div>
        </div>
      </div>

      {/* Key Stats */}
      <div className="mt-3 space-y-2">
        <div className="flex justify-between items-center text-xs">
          <span className="text-gray-400">Progressive Passes/90</span>
          <span className="font-semibold text-secondary">{formatStat(player.stats.progressive_passes_per90)}</span>
        </div>

        <div className="flex justify-between items-center text-xs">
          <span className="text-gray-400">Tackles + Int/90</span>
          <span className="font-semibold text-secondary">{formatStat(player.stats.tackles_interceptions_per90)}</span>
        </div>

        {player.stats.goals > 0 && (
          <div className="flex justify-between items-center text-xs">
            <span className="text-gray-400">Goals</span>
            <span className="font-semibold text-accent">{player.stats.goals}</span>
          </div>
        )}

        {player.stats.assists > 0 && (
          <div className="flex justify-between items-center text-xs">
            <span className="text-gray-400">Assists</span>
            <span className="font-semibold text-accent">{player.stats.assists}</span>
          </div>
        )}
      </div>
    </div>
  )
}
