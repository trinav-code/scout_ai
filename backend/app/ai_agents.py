"""
ScoutAI Agent System
3-agent simplified architecture for MVP.
"""

import json
import logging
import sys
from typing import Dict, List, Optional
from pathlib import Path
from openai import OpenAI
from sqlalchemy.orm import Session
from sqlalchemy import func

# Add parent directory to path so imports work when run directly
sys.path.insert(0, str(Path(__file__).parent.parent))

from app.config import settings
from app.knowledge_base import KnowledgeBase
from app.models import Player, PlayerStats, Team

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class ScoutAIAgents:
    """3-agent system for player scouting analysis."""

    def __init__(self, db: Session):
        """
        Initialize agents.

        Args:
            db: Database session
        """
        self.db = db
        self.openai_client = OpenAI(api_key=settings.openai_api_key)
        self.kb = KnowledgeBase()

    def run_query(self, user_query: str) -> Dict:
        """
        Run complete scouting query through 3-agent system.

        Args:
            user_query: Natural language query from user

        Returns:
            Complete analysis with player recommendations
        """
        logger.info(f"Processing query: {user_query}")

        # Agent 1: Query Understanding + Position Expert
        parsed_query, position_requirements = self.agent_1_parse_and_analyze(user_query)

        if not parsed_query:
            return {"error": "Could not understand query"}

        # Agent 2: Stats Retrieval + Analysis
        candidates = self.agent_2_retrieve_and_score(parsed_query, position_requirements)

        if not candidates:
            return {
                "error": "No players found matching criteria",
                "suggestions": ["Try broader age range", "Expand to more leagues", "Relax stat requirements"]
            }

        # Agent 3: Synthesis + Recommendations
        final_report = self.agent_3_synthesize(user_query, parsed_query, position_requirements, candidates)

        return final_report

    def agent_1_parse_and_analyze(self, user_query: str) -> tuple:
        """
        Agent 1: Parse query and get position requirements from knowledge base.

        Returns:
            (parsed_query_dict, position_requirements_dict)
        """
        logger.info("Agent 1: Parsing query and analyzing requirements...")

        # Query knowledge base for relevant position/tactical knowledge
        kb_results = self.kb.query(user_query, n_results=3)

        kb_context = "\n\n".join([
            f"From {r['metadata']['source_file']}:\n{r['content'][:800]}"
            for r in kb_results
        ])

        # Use LLM to parse query
        prompt = f"""You are a soccer scouting expert. Parse this scouting query and extract key requirements.

User Query: "{user_query}"

Relevant Soccer Knowledge:
{kb_context}

Extract and return JSON with:
1. "position": Position code (CB, FB, DM, CM, AM, W, ST)
2. "age_min": Minimum age (null if not specified)
3. "age_max": Maximum age (null if not specified)
4. "league": League name (null if not specified)
5. "key_attributes": List of 3-5 most important attributes for this player type
6. "priority_stats": List of 3-5 stats to prioritize (e.g., progressive_passes_per90, tackles_interceptions_per90)
7. "style_keywords": List of style keywords (e.g., progressive, defensive, creative)

ANTI-FILTERS (for finding hidden gems):
8. "exclude_big_clubs": true if query says "NOT from big clubs", "excluding top-6", "outside elite clubs", etc.
9. "exclude_elite_only": true if query says "NOT from elite clubs only" or similar
10. "max_international_caps": Number if query mentions low visibility (e.g., "under 10 caps", "not well known")
11. "min_minutes": Minimum playing time if specified (default 900)
12. "max_team_tier": Maximum team tier to include (1=elite only, 2=strong+elite, 3=mid-table+, 4=all)

Examples:
- "Find fullbacks NOT from top-6 EPL clubs" → exclude_big_clubs: true
- "Show me midfielders from mid-table teams" → max_team_tier: 3
- "Wingers with less than 5 international caps" → max_international_caps: 5

Return ONLY valid JSON, no other text.
"""

        try:
            response = self.openai_client.chat.completions.create(
                model="gpt-4o-mini",
                messages=[
                    {"role": "system", "content": "You are a soccer scouting analyst. Return only valid JSON."},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.3
            )

            parsed = json.loads(response.choices[0].message.content)
            logger.info(f"Parsed query: {parsed}")

            return parsed, {"kb_context": kb_context, "kb_results": kb_results}

        except Exception as e:
            logger.error(f"Error in Agent 1: {e}")
            return None, None

    def agent_2_retrieve_and_score(self, parsed_query: Dict, requirements: Dict) -> List[Dict]:
        """
        Agent 2: Query database and score players with anti-filters.

        Returns:
            List of candidate players with scores
        """
        logger.info("Agent 2: Retrieving and scoring players...")

        # Build database query with Team join for anti-filters
        query = self.db.query(Player, PlayerStats, Team).join(
            PlayerStats,
            Player.player_id == PlayerStats.player_id
        ).join(
            Team,
            (Player.current_team == Team.name) & (Player.league == Team.league),
            isouter=True  # Left join in case team not in DB
        ).filter(
            PlayerStats.season == "2024-25"
        )

        # Minimum minutes filter (default 900, can be overridden)
        min_minutes = parsed_query.get("min_minutes", 900)
        query = query.filter(PlayerStats.minutes >= min_minutes)

        # Apply standard filters
        if parsed_query.get("position"):
            query = query.filter(Player.position == parsed_query["position"])

        if parsed_query.get("age_min"):
            query = query.filter(Player.age >= parsed_query["age_min"])

        if parsed_query.get("age_max"):
            query = query.filter(Player.age <= parsed_query["age_max"])

        if parsed_query.get("league"):
            query = query.filter(Player.league == parsed_query["league"])

        # ANTI-FILTERS (for finding hidden gems)

        # Exclude big clubs
        if parsed_query.get("exclude_big_clubs"):
            logger.info("Anti-filter: Excluding big clubs")
            query = query.filter(
                (Team.is_big_club == 0) | (Team.is_big_club == None)
            )

        # Team tier filter (1=elite, 2=strong, 3=mid-table, 4=lower)
        if parsed_query.get("max_team_tier"):
            max_tier = parsed_query["max_team_tier"]
            logger.info(f"Anti-filter: Max team tier = {max_tier}")
            query = query.filter(
                (Team.tier >= max_tier) | (Team.tier == None)
            )

        # International caps filter (low visibility players)
        if parsed_query.get("max_international_caps") is not None:
            max_caps = parsed_query["max_international_caps"]
            logger.info(f"Anti-filter: Max international caps = {max_caps}")
            query = query.filter(
                (Player.international_caps <= max_caps) | (Player.international_caps == None)
            )

        # Execute query
        results = query.limit(100).all()  # Increased limit for better filtering

        if not results:
            logger.warning("No players found matching criteria")
            return []

        # Score players with percentile-enhanced scoring
        candidates = []
        for player, stats, team in results:
            # Calculate per-90 stats
            minutes = max(stats.minutes, 1)

            per90_stats = {
                "goals_per90": (stats.goals / minutes) * 90,
                "assists_per90": (stats.assists / minutes) * 90,
                "progressive_passes_per90": (stats.progressive_passes / minutes) * 90,
                "tackles_interceptions_per90": ((stats.tackles + stats.interceptions) / minutes) * 90,
                "progressive_carries_per90": (stats.progressive_carries / minutes) * 90,
                "shot_creating_actions_per90": (stats.shot_creating_actions / minutes) * 90,
            }

            # Get percentile rankings
            percentiles = {
                "progressive_passes": stats.percentile_progressive_passes or 0,
                "tackles_interceptions": stats.percentile_tackles_interceptions or 0,
                "progressive_carries": stats.percentile_progressive_carries or 0,
                "shot_creating_actions": stats.percentile_shot_creating_actions or 0,
                "pass_completion": stats.percentile_pass_completion or 0,
                "goals_assists": stats.percentile_goals_assists or 0,
            }

            # Enhanced scoring with percentiles
            score = self._calculate_enhanced_fit_score(
                per90_stats,
                percentiles,
                parsed_query.get("priority_stats", [])
            )

            candidates.append({
                "player_id": player.player_id,
                "name": player.name,
                "age": player.age,
                "team": player.current_team,
                "league": player.league,
                "position": player.position,
                "team_tier": team.tier if team else 3,
                "is_big_club": bool(team.is_big_club) if team else False,
                "international_caps": player.international_caps or 0,
                "stats": {
                    "minutes": stats.minutes,
                    "matches": stats.matches_played,
                    "goals": stats.goals,
                    "assists": stats.assists,
                    "pass_completion_pct": stats.pass_completion_pct,
                    **per90_stats
                },
                "percentiles": percentiles,
                "fit_score": score
            })

        # Sort by score
        candidates.sort(key=lambda x: x["fit_score"], reverse=True)

        logger.info(f"Found {len(candidates)} candidates")
        return candidates[:10]  # Top 10

    def _calculate_enhanced_fit_score(
        self,
        per90_stats: Dict,
        percentiles: Dict,
        priority_stats: List[str]
    ) -> float:
        """
        Calculate enhanced fit score using percentiles.

        Percentiles provide better context than raw stats:
        - 90th percentile = elite level
        - 70th percentile = very good
        - 50th percentile = average
        - Below 30th = weak area

        Args:
            per90_stats: Per-90 statistics
            percentiles: Percentile rankings (0-100)
            priority_stats: Stats to prioritize from query

        Returns:
            Fit score (0-10)
        """
        score = 0
        weights_sum = 0

        # Map priority stats to percentile keys
        stat_to_percentile = {
            "progressive_passes_per90": "progressive_passes",
            "progressive_passes": "progressive_passes",
            "tackles_interceptions_per90": "tackles_interceptions",
            "tackles": "tackles_interceptions",
            "defensive": "tackles_interceptions",
            "progressive_carries_per90": "progressive_carries",
            "carries": "progressive_carries",
            "shot_creating_actions_per90": "shot_creating_actions",
            "creation": "shot_creating_actions",
            "creative": "shot_creating_actions",
            "pass_completion": "pass_completion",
            "passing": "pass_completion",
            "goals": "goals_assists",
            "assists": "goals_assists",
            "goals_assists": "goals_assists"
        }

        # Score based on priority stats
        for stat in priority_stats:
            # Find matching percentile
            percentile_key = None
            for key_pattern, perc_key in stat_to_percentile.items():
                if key_pattern in stat.lower():
                    percentile_key = perc_key
                    break

            if percentile_key and percentile_key in percentiles:
                percentile_value = percentiles[percentile_key]

                # Convert percentile to 0-10 score
                # 90th percentile = 10, 0th percentile = 0
                stat_score = (percentile_value / 100) * 10

                # Higher weight for priority stats
                weight = 1.5
                score += stat_score * weight
                weights_sum += weight

        # Add bonus for non-priority percentiles (lower weight)
        for key, percentile_value in percentiles.items():
            # Skip if already counted in priority
            if not any(key in stat.lower() for stat in priority_stats):
                stat_score = (percentile_value / 100) * 10
                weight = 0.5
                score += stat_score * weight
                weights_sum += weight

        # Calculate weighted average
        if weights_sum > 0:
            score = score / weights_sum
        else:
            # Fallback: average all percentiles
            valid_percentiles = [p for p in percentiles.values() if p > 0]
            if valid_percentiles:
                score = sum(valid_percentiles) / len(valid_percentiles) / 10
            else:
                score = 5.0  # Default middle score

        return round(score, 1)

    def _calculate_fit_score(self, per90_stats: Dict, priority_stats: List[str]) -> float:
        """Calculate simple fit score based on per-90 stats (legacy, not used)."""
        # Simple scoring: sum of normalized priority stats
        score = 0

        for stat in priority_stats:
            if stat in per90_stats:
                # Normalize to 0-10 scale (rough benchmarks)
                value = per90_stats[stat]

                if "goals" in stat:
                    score += min(value / 0.5 * 10, 10)  # 0.5 goals/90 = max
                elif "assists" in stat:
                    score += min(value / 0.3 * 10, 10)
                elif "progressive_passes" in stat:
                    score += min(value / 5.0 * 10, 10)  # 5/90 = max
                elif "tackles_interceptions" in stat:
                    score += min(value / 5.0 * 10, 10)
                elif "carries" in stat:
                    score += min(value / 4.0 * 10, 10)
                elif "shot_creating" in stat:
                    score += min(value / 4.0 * 10, 10)

        # Average score
        if priority_stats:
            score = score / len(priority_stats)

        return round(score, 1)

    def agent_3_synthesize(
        self,
        original_query: str,
        parsed_query: Dict,
        requirements: Dict,
        candidates: List[Dict]
    ) -> Dict:
        """
        Agent 3: Synthesize results into final report.

        Returns:
            Complete scouting report
        """
        logger.info("Agent 3: Synthesizing final report...")

        # Prepare candidate summaries with percentile rankings
        candidate_summaries = []
        for i, c in enumerate(candidates[:5], 1):  # Top 5
            # Get top 2 percentiles for this player
            percentiles_list = [(k, v) for k, v in c['percentiles'].items() if v > 0]
            percentiles_list.sort(key=lambda x: x[1], reverse=True)
            top_percentiles = percentiles_list[:2] if percentiles_list else []

            percentile_str = ", ".join([
                f"{int(v)}th percentile in {k.replace('_', ' ')}"
                for k, v in top_percentiles
            ]) if top_percentiles else "No percentiles available"

            team_context = ""
            if c.get('is_big_club'):
                team_context = " [Big Club]"
            elif c.get('team_tier') and c['team_tier'] >= 3:
                team_context = " [Mid-table/Lower team - Hidden Gem Potential]"

            candidate_summaries.append(
                f"{i}. {c['name']} ({c['age']}, {c['team']} - {c['league']}){team_context}\n"
                f"   Fit Score: {c['fit_score']}/10\n"
                f"   Standout Rankings: {percentile_str}\n"
                f"   Key Stats: {c['stats']['progressive_passes_per90']:.1f} prog passes/90, "
                f"{c['stats']['tackles_interceptions_per90']:.1f} tackles+int/90, "
                f"{c['stats']['pass_completion_pct']:.1f}% pass completion\n"
                f"   Playing Time: {c['stats']['matches']} matches, {c['stats']['minutes']} minutes\n"
                f"   International Caps: {c.get('international_caps', 0)}"
            )

        candidates_text = "\n\n".join(candidate_summaries)

        # Build anti-filter description
        anti_filters_applied = []
        if parsed_query.get("exclude_big_clubs"):
            anti_filters_applied.append("Excluded big clubs/top-6 teams")
        if parsed_query.get("max_team_tier"):
            tier_desc = {1: "elite clubs only", 2: "strong clubs and below", 3: "mid-table and below", 4: "all teams"}
            anti_filters_applied.append(f"Team tier: {tier_desc.get(parsed_query['max_team_tier'], 'specified')}")
        if parsed_query.get("max_international_caps") is not None:
            anti_filters_applied.append(f"Max {parsed_query['max_international_caps']} international caps (low visibility)")

        anti_filters_text = "\n- ".join(anti_filters_applied) if anti_filters_applied else "None (open search)"

        # Get KB context
        kb_context = requirements.get("kb_context", "")

        # Generate synthesis
        prompt = f"""You are a professional soccer scout writing a scouting report focused on finding undervalued talent.

Original Query: "{original_query}"

Requirements Identified:
- Position: {parsed_query.get('position')}
- Age Range: {parsed_query.get('age_min', 'Any')}-{parsed_query.get('age_max', 'Any')}
- Key Attributes: {', '.join(parsed_query.get('key_attributes', []))}
- Priority Stats: {', '.join(parsed_query.get('priority_stats', []))}

Anti-Filters Applied (Hidden Gem Discovery):
- {anti_filters_text}

Top Candidates Found (Ranked by Percentile Performance):
{candidates_text}

Soccer Knowledge Context:
{kb_context[:1000]}

Write a concise scouting report (3-4 paragraphs):
1. Summary of search parameters and anti-filters used
2. Top recommendation with detailed analysis:
   - Highlight percentile rankings (e.g., "87th percentile in progressive carries")
   - Explain why this is a hidden gem (team tier, low visibility, undervalued)
   - Discuss strengths, fit for tactical system, and concerns
3. Alternative options (2-3 other strong candidates) with percentile context
4. General insights about the player pool and market opportunities

Be specific with stats, percentiles, and names. Emphasize hidden gem potential. Sound like a professional scout identifying undervalued talent.
"""

        try:
            response = self.openai_client.chat.completions.create(
                model="gpt-4o-mini",
                messages=[
                    {"role": "system", "content": "You are a professional soccer scout writing detailed reports."},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.7
            )

            synthesis = response.choices[0].message.content

            return {
                "query": original_query,
                "candidates_found": len(candidates),
                "top_candidates": candidates[:5],
                "analysis": synthesis,
                "filters_applied": {
                    "position": parsed_query.get("position"),
                    "age_range": f"{parsed_query.get('age_min', 'Any')}-{parsed_query.get('age_max', 'Any')}",
                    "league": parsed_query.get("league", "Any"),
                    "anti_filters": anti_filters_applied
                }
            }

        except Exception as e:
            logger.error(f"Error in Agent 3: {e}")
            return {
                "error": "Error generating synthesis",
                "candidates": candidates[:5]
            }


def main():
    """Test the agent system."""
    from app.database import SessionLocal

    print("="*60)
    print("ScoutAI Agent System Test")
    print("="*60)

    db = SessionLocal()
    agents = ScoutAIAgents(db)

    # Test query
    query = "Find progressive left-backs under 25 in Premier League"
    print(f"\nQuery: {query}\n")

    result = agents.run_query(query)

    if "error" in result:
        print(f"❌ Error: {result['error']}")
    else:
        print(f"✅ Found {result['candidates_found']} candidates\n")
        print("Analysis:")
        print(result["analysis"])
        print("\nTop Candidates:")
        for c in result["top_candidates"][:3]:
            print(f"  - {c['name']} ({c['age']}, {c['team']}) - Score: {c['fit_score']}/10")

    db.close()


if __name__ == "__main__":
    main()
