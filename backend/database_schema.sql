-- ScoutAI Database Schema (Optimized for Free Tier - 500MB Supabase)
-- Only current season, essential stats only, Premier League focus

-- ============================================
-- CORE TABLES
-- ============================================

-- Players Table
CREATE TABLE IF NOT EXISTS players (
    player_id SERIAL PRIMARY KEY,
    name VARCHAR(255) NOT NULL,
    full_name VARCHAR(255),
    date_of_birth DATE,
    age INTEGER,
    nationality VARCHAR(100),
    position VARCHAR(50) NOT NULL,
    position_detail VARCHAR(100),
    current_team VARCHAR(255) NOT NULL,
    league VARCHAR(100) NOT NULL,
    shirt_number INTEGER,
    preferred_foot VARCHAR(10),
    photo_url VARCHAR(500),
    fbref_id VARCHAR(50) UNIQUE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

    -- Indexes for common queries
    CONSTRAINT chk_position CHECK (position IN ('GK', 'CB', 'FB', 'WB', 'DM', 'CM', 'AM', 'W', 'ST')),
    CONSTRAINT chk_foot CHECK (preferred_foot IN ('left', 'right', 'both'))
);

CREATE INDEX idx_players_name ON players(name);
CREATE INDEX idx_players_position ON players(position);
CREATE INDEX idx_players_age ON players(age);
CREATE INDEX idx_players_league ON players(league);
CREATE INDEX idx_players_team ON players(current_team);
CREATE INDEX idx_players_pos_age ON players(position, age);

-- Player Stats Table (Season Aggregates - ESSENTIAL STATS ONLY)
CREATE TABLE IF NOT EXISTS player_stats (
    stat_id SERIAL PRIMARY KEY,
    player_id INTEGER NOT NULL REFERENCES players(player_id) ON DELETE CASCADE,
    season VARCHAR(10) NOT NULL DEFAULT '2024-25',
    competition VARCHAR(100) NOT NULL,
    team VARCHAR(255) NOT NULL,

    -- Playing Time
    matches_played INTEGER DEFAULT 0,
    starts INTEGER DEFAULT 0,
    minutes INTEGER DEFAULT 0,

    -- Scoring (8 stats)
    goals INTEGER DEFAULT 0,
    assists INTEGER DEFAULT 0,
    non_penalty_goals INTEGER DEFAULT 0,
    penalty_kicks_made INTEGER DEFAULT 0,
    xg FLOAT DEFAULT 0,
    non_penalty_xg FLOAT DEFAULT 0,
    xg_assist FLOAT DEFAULT 0,

    -- Shooting (4 stats)
    shots_total INTEGER DEFAULT 0,
    shots_on_target INTEGER DEFAULT 0,
    shots_on_target_pct FLOAT DEFAULT 0,

    -- Passing (10 stats)
    passes_completed INTEGER DEFAULT 0,
    passes_attempted INTEGER DEFAULT 0,
    pass_completion_pct FLOAT DEFAULT 0,
    progressive_passes INTEGER DEFAULT 0,
    key_passes INTEGER DEFAULT 0,
    passes_into_final_third INTEGER DEFAULT 0,
    passes_into_penalty_area INTEGER DEFAULT 0,
    crosses INTEGER DEFAULT 0,

    -- Progressive Actions (3 stats)
    progressive_carries INTEGER DEFAULT 0,
    progressive_passes_received INTEGER DEFAULT 0,

    -- Creation (2 stats)
    shot_creating_actions INTEGER DEFAULT 0,
    goal_creating_actions INTEGER DEFAULT 0,

    -- Defensive (10 stats)
    tackles INTEGER DEFAULT 0,
    tackles_won INTEGER DEFAULT 0,
    interceptions INTEGER DEFAULT 0,
    blocks INTEGER DEFAULT 0,
    clearances INTEGER DEFAULT 0,
    aerials_won INTEGER DEFAULT 0,
    aerials_lost INTEGER DEFAULT 0,

    -- Possession (8 stats)
    touches INTEGER DEFAULT 0,
    touches_att_3rd INTEGER DEFAULT 0,
    touches_att_pen_area INTEGER DEFAULT 0,
    dribbles_completed INTEGER DEFAULT 0,
    dribbles_attempted INTEGER DEFAULT 0,
    carries INTEGER DEFAULT 0,
    carry_distance INTEGER DEFAULT 0,
    carry_progressive_distance INTEGER DEFAULT 0,

    -- Discipline (3 stats)
    yellow_cards INTEGER DEFAULT 0,
    red_cards INTEGER DEFAULT 0,
    fouls_committed INTEGER DEFAULT 0,

    -- Per 90 Stats (calculated, most important ones)
    goals_per90 FLOAT GENERATED ALWAYS AS (CASE WHEN minutes > 0 THEN (goals::FLOAT / minutes) * 90 ELSE 0 END) STORED,
    assists_per90 FLOAT GENERATED ALWAYS AS (CASE WHEN minutes > 0 THEN (assists::FLOAT / minutes) * 90 ELSE 0 END) STORED,
    xg_per90 FLOAT GENERATED ALWAYS AS (CASE WHEN minutes > 0 THEN (xg::FLOAT / minutes) * 90 ELSE 0 END) STORED,
    progressive_passes_per90 FLOAT GENERATED ALWAYS AS (CASE WHEN minutes > 0 THEN (progressive_passes::FLOAT / minutes) * 90 ELSE 0 END) STORED,
    tackles_interceptions_per90 FLOAT GENERATED ALWAYS AS (CASE WHEN minutes > 0 THEN ((tackles + interceptions)::FLOAT / minutes) * 90 ELSE 0 END) STORED,

    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

    -- Ensure one stat row per player per season per competition
    CONSTRAINT unique_player_season_comp UNIQUE (player_id, season, competition)
);

CREATE INDEX idx_stats_player_season ON player_stats(player_id, season);
CREATE INDEX idx_stats_competition ON player_stats(competition);
CREATE INDEX idx_stats_minutes ON player_stats(minutes);
CREATE INDEX idx_stats_goals_per90 ON player_stats(goals_per90);
CREATE INDEX idx_stats_xg_per90 ON player_stats(xg_per90);
CREATE INDEX idx_stats_prog_passes ON player_stats(progressive_passes_per90);

-- Teams Table (Lightweight)
CREATE TABLE IF NOT EXISTS teams (
    team_id SERIAL PRIMARY KEY,
    name VARCHAR(255) UNIQUE NOT NULL,
    league VARCHAR(100) NOT NULL,
    country VARCHAR(100),
    stadium VARCHAR(255),
    manager VARCHAR(255),

    -- Playing style (optional, can add later)
    formation_primary VARCHAR(20),
    avg_possession_pct FLOAT,

    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_teams_league ON teams(league);

-- Competitions Table
CREATE TABLE IF NOT EXISTS competitions (
    competition_id SERIAL PRIMARY KEY,
    name VARCHAR(100) UNIQUE NOT NULL,
    country VARCHAR(100),
    level VARCHAR(50) NOT NULL,
    tier INTEGER DEFAULT 1,

    CONSTRAINT chk_level CHECK (level IN ('domestic_league', 'domestic_cup', 'continental', 'international'))
);

-- Insert default competitions
INSERT INTO competitions (name, country, level, tier) VALUES
('Premier League', 'England', 'domestic_league', 1),
('La Liga', 'Spain', 'domestic_league', 1),
('Bundesliga', 'Germany', 'domestic_league', 1),
('Serie A', 'Italy', 'domestic_league', 1),
('Ligue 1', 'France', 'domestic_league', 1)
ON CONFLICT (name) DO NOTHING;

-- ============================================
-- HELPER VIEWS
-- ============================================

-- View for players with significant playing time (450+ minutes = ~5 games)
CREATE OR REPLACE VIEW active_players AS
SELECT
    p.*,
    ps.minutes,
    ps.matches_played,
    ps.goals_per90,
    ps.assists_per90,
    ps.xg_per90,
    ps.progressive_passes_per90,
    ps.pass_completion_pct,
    ps.tackles_interceptions_per90
FROM players p
JOIN player_stats ps ON p.player_id = ps.player_id
WHERE ps.season = '2024-25'
  AND ps.minutes >= 450
ORDER BY ps.minutes DESC;

-- ============================================
-- DATA QUALITY FUNCTIONS
-- ============================================

-- Function to update updated_at timestamp
CREATE OR REPLACE FUNCTION update_updated_at_column()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = CURRENT_TIMESTAMP;
    RETURN NEW;
END;
$$ language 'plpgsql';

-- Trigger for players table
CREATE TRIGGER update_players_updated_at BEFORE UPDATE ON players
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

-- Trigger for teams table
CREATE TRIGGER update_teams_updated_at BEFORE UPDATE ON teams
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

-- ============================================
-- METADATA TABLE (Track scraping status)
-- ============================================

CREATE TABLE IF NOT EXISTS scraping_metadata (
    id SERIAL PRIMARY KEY,
    source VARCHAR(50) NOT NULL,
    league VARCHAR(100),
    last_scraped TIMESTAMP,
    status VARCHAR(50),
    players_scraped INTEGER DEFAULT 0,
    errors TEXT,

    CONSTRAINT unique_source_league UNIQUE (source, league)
);

-- ============================================
-- COMMENTS
-- ============================================

COMMENT ON TABLE players IS 'Core player information';
COMMENT ON TABLE player_stats IS 'Season aggregate statistics (current season only for MVP)';
COMMENT ON TABLE teams IS 'Team information';
COMMENT ON TABLE scraping_metadata IS 'Tracks data freshness and scraping status';

COMMENT ON COLUMN player_stats.season IS 'Format: YYYY-YY (e.g., 2024-25)';
COMMENT ON COLUMN player_stats.minutes IS 'Total minutes played in competition';
