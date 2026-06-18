-- Migration: Add anti-filter and percentile fields
-- Run this to add new columns to existing database

-- Add visibility and market fields to players table
ALTER TABLE players
ADD COLUMN IF NOT EXISTS international_caps INTEGER DEFAULT 0,
ADD COLUMN IF NOT EXISTS estimated_market_value_eur INTEGER,
ADD COLUMN IF NOT EXISTS contract_expiry DATE,
ADD COLUMN IF NOT EXISTS injury_days_missed_last_season INTEGER DEFAULT 0;

-- Add index on international_caps for filtering
CREATE INDEX IF NOT EXISTS idx_players_international_caps ON players(international_caps);

-- Add team tier fields
ALTER TABLE teams
ADD COLUMN IF NOT EXISTS tier INTEGER DEFAULT 3,
ADD COLUMN IF NOT EXISTS current_league_position INTEGER,
ADD COLUMN IF NOT EXISTS is_big_club INTEGER DEFAULT 0;

-- Add team tier constraint
DO $$
BEGIN
    IF NOT EXISTS (
        SELECT 1 FROM pg_constraint WHERE conname = 'chk_team_tier'
    ) THEN
        ALTER TABLE teams ADD CONSTRAINT chk_team_tier CHECK (tier IN (1, 2, 3, 4));
    END IF;
END
$$;

-- Add indexes for anti-filter queries
CREATE INDEX IF NOT EXISTS idx_teams_tier ON teams(tier);
CREATE INDEX IF NOT EXISTS idx_teams_is_big_club ON teams(is_big_club);

-- Add percentile fields to player_stats table
ALTER TABLE player_stats
ADD COLUMN IF NOT EXISTS percentile_progressive_passes DOUBLE PRECISION,
ADD COLUMN IF NOT EXISTS percentile_tackles_interceptions DOUBLE PRECISION,
ADD COLUMN IF NOT EXISTS percentile_progressive_carries DOUBLE PRECISION,
ADD COLUMN IF NOT EXISTS percentile_shot_creating_actions DOUBLE PRECISION,
ADD COLUMN IF NOT EXISTS percentile_pass_completion DOUBLE PRECISION,
ADD COLUMN IF NOT EXISTS percentile_goals_assists DOUBLE PRECISION;

-- Add indexes for percentile-based sorting
CREATE INDEX IF NOT EXISTS idx_player_stats_percentile_prog_passes ON player_stats(percentile_progressive_passes);
CREATE INDEX IF NOT EXISTS idx_player_stats_percentile_tackles_int ON player_stats(percentile_tackles_interceptions);

COMMENT ON COLUMN players.international_caps IS 'Number of international caps (visibility metric)';
COMMENT ON COLUMN players.estimated_market_value_eur IS 'Estimated market value in EUR';
COMMENT ON COLUMN teams.tier IS 'Team tier: 1=elite, 2=strong, 3=mid-table, 4=lower';
COMMENT ON COLUMN teams.is_big_club IS 'Boolean flag: 1 if big club, 0 otherwise';
COMMENT ON COLUMN player_stats.percentile_progressive_passes IS 'Percentile rank for progressive passes/90 among position peers';
