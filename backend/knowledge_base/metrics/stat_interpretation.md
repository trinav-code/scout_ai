# Statistical Interpretation Guide

## Core Principles

1. **Context is everything**: Raw stats mean nothing without context
2. **Per-90 stats are superior**: Normalize for playing time
3. **Team quality affects individual stats**: Stars at weak teams vs role players at strong teams
4. **Position-specific benchmarks**: Compare like with like
5. **Multiple seasons > single season**: Consistency matters
6. **Watch the games**: Stats don't capture everything

## Understanding Per-90 Statistics

### Why Per-90?
- Normalizes for playing time
- Compare players regardless of minutes
- Shows productivity rate

### How to Calculate:
```
Stat per 90 = (Total Stat / Minutes Played) × 90
```

### When Per-90 Misleads:
- **Very low minutes (<450)**: Small sample, stats unreliable
- **Substitute bias**: Subs may have inflated stats (fresh legs vs tired defenders)
- **Garbage time**: Stats in blow-outs less meaningful

## Expected Stats (xG, xA, xT)

### xG (Expected Goals)
**What it is**: Probability a shot results in goal based on historical data
- Shot location, angle, body part, assist type, defensive pressure

**How to use**:
- **xG per 90 >0.50** = Elite striker territory
- **Goals vs xG**: Overperforming = good finisher, underperforming = poor finisher
- **Consistent overperformance (>15%)** = elite finishing ability (rare)
- **Underperformance** = unlucky OR poor finishing

**When it misleads**:
- Doesn't account for player quality (treats Haaland shot = amateur shot)
- Penalties have very high xG (~0.79) - inflates totals
- Model quality varies by provider

### xA (Expected Assists) / xAG (xG Assisted)
**What it is**: xG value of chances created for teammates

**How to use**:
- Better than assists for judging creativity (teammates may miss)
- **xA per 90 >0.25** = Very creative player
- **Assists vs xA**: Overperforming = good teammates, underperforming = wasteful teammates

### Non-Penalty xG (npxG)
**Why it matters**:
- Penalties inflate xG (~0.79 xG each)
- Better for comparing strikers
- Shows open-play threat

**Use npxG for**:
- Striker comparisons
- Evaluating true goal threat
- Removing penalty-taker advantage

## Progressive Statistics

### Progressive Passes
**Definition**: Pass that moves ball significantly closer to opponent goal
- Typically 10+ yards forward OR into penalty area

**Why it matters**:
- Shows ball progression ability
- Breaking lines with passing
- Not just sideways/backward passing

**Benchmarks**:
- **DM/CM**: >5/90 elite, >3/90 good
- **CB**: >4/90 elite, >3/90 good
- **FB**: >4.5/90 elite, >3/90 good

### Progressive Carries
**Definition**: Dribbling that moves ball significantly toward goal

**Why it matters**:
- Beating pressure with dribbling
- Different skill from passing
- Relieves pressure on team

**Benchmarks**:
- **Wingers**: >4/90 elite, >2.5/90 good
- **CM**: >3/90 elite, >2/90 good
- **FB**: >3/90 elite, >2/90 good

### Why Progressive Stats Matter:
- **Traditional passing stats** don't distinguish quality (back pass = forward pass)
- **Progressive stats** measure actual ball advancement
- Critical for modern, possession-based teams

## Possession Statistics

### Pass Completion %
**Context critical**:
- **Defenders/DMs**: Should be >88% (simple passes)
- **Midfielders**: 82-88% (some risk)
- **Attackers**: 75-85% (more risk-taking)
- **System matters**: Possession teams have higher completion

**Red flags**:
- CB <85%: Too many errors
- DM <85%: Can't be trusted in build-up
- Winger <70%: Wasteful

### Touches per 90
**High touches** (>70):
- Involved in play constantly
- Ball-playing roles
- Possession teams

**Low touches** (<40):
- Poacher strikers (normal)
- Limited role
- Counter-attacking teams
- OR not involved enough (red flag)

**Context**: Team possession %. Lower possession = fewer touches for everyone.

## Defensive Statistics

### Tackles + Interceptions per 90
**Why combined**:
- Best defenders intercept before tackling
- High tackles alone may indicate poor positioning
- Combined stat shows total defensive actions

**Benchmarks**:
- **CB**: >4/90 elite, >3/90 good
- **FB**: >3.5/90 elite, >3/90 good
- **DM**: >5/90 elite, >4/90 good

**Context**:
- Teams with less possession: Higher defensive stats (defending more)
- Teams with high possession: Lower defensive stats (less defending needed)

### Tackle Success %
**Why it matters**:
- High tackles with low success = diving in, getting beaten
- >65% success is good
- <55% is concerning

### Clearances
**Interpretation**:
- **Very high clearances (>6/90) for CB**: May indicate poor positioning (reactive defending)
- **Moderate clearances with high interceptions**: Better positioning
- **Context**: Team defending style (deep block = more clearances)

## Creative Statistics

### Shot-Creating Actions (SCA)
**Definition**: Actions directly leading to shot
- Pass, dribble, foul drawn, defensive action

**Why better than assists**:
- Doesn't depend on teammate finishing
- Shows full creative contribution

**Benchmarks**:
- **Wingers/AM**: >4.5/90 elite, >3/90 good
- **CM**: >3/90 elite, >2/90 good
- **ST (complete)**: >3/90 good

### Key Passes
**Definition**: Pass that leads to shot attempt

**Why it matters**:
- Direct chance creation
- Not all become assists (teammate may miss)

**Benchmarks**:
- **AM**: >2.5/90 elite, >1.5/90 good
- **Wingers**: >1.5/90 elite, >1/90 good
- **CM**: >1.5/90 elite, >1/90 good

## Common Statistical Pitfalls

### 1. Sample Size Issues
- **<450 minutes**: Stats unreliable
- **<900 minutes**: Treat with caution
- **One hot streak**: Could be variance, not skill

### 2. Team Quality Bias
- **Strong teams**: Easier to have good stats (more possession, better teammates)
- **Weak teams**: Harder to have good stats BUT can inflate defensive stats
- **Adjust expectations** based on team strength

### 3. System Bias
- **Possession teams**: Higher pass completion, lower defensive stats
- **Counter teams**: Lower pass completion, higher defensive stats
- **High press**: Higher pressures, tackles high up pitch
- **Low block**: More clearances, blocks

### 4. Competition Quality
- **Weaker leagues**: Stats easier to achieve
- **Top 5 leagues**: More reliable
- **Expected adjustment**: 0.60 goals/90 in Championship ≠ 0.60 in Premier League

### 5. Opponent Quality
- **Stat padding**: Some players excel vs weak teams, disappear vs strong
- **Check big game performance**: Stats vs top 6 teams
- **Context**: Did most stats come against relegation teams?

## Statistical Red Flags

### All Positions
- **Very low pass completion** (<75% outfield): Technical issues
- **High dispossessions/turnovers**: Poor decision-making
- **Inconsistent stats** (huge variance game to game): Unreliable

### Defenders
- **Multiple errors leading to shot**: Concentration issues
- **Very low pass completion** (<82% CB): Can't play out from back
- **Very high clearances, low interceptions**: Poor positioning

### Midfielders
- **DM with <85% pass completion**: Can't be trusted in possession
- **Box-to-box with no defensive stats**: Not complete
- **Very high tackles, low success rate**: Diving in

### Attackers
- **Striker underperforming xG by >15%**: Finishing issues
- **Very low shots on target %** (<30%): Wasteful
- **Winger with very low dribble success** (<40%): Losing ball constantly

## Statistical Green Flags

### Breakout Indicators
- **Young player with elite per-90 stats**: High potential
- **Progressive stats improving season over season**: Development
- **Overperforming xG consistently**: Elite finishing
- **High success rates** (pass %, dribble %, tackle %): Efficiency

### Undervalued Players
- **High xA but low assists**: Wasteful teammates, not player's fault
- **Good stats at weak team**: Potential star
- **High shot-creating actions but low goals**: Creating for others
- **High defensive stats at strong team**: Special defender

## How to Evaluate a Player Statistically

### Step 1: Check Playing Time
- >900 minutes minimum for reliable stats
- Check if starter or substitute (sub stats can be inflated)

### Step 2: Look at Position-Specific Key Stats
- Use benchmarks from position guides
- Focus on 3-4 most important stats

### Step 3: Check Per-90 Normalization
- Always use per-90 for productivity

### Step 4: Add Context
- Team quality: Is this achieved at strong or weak team?
- System: Does system inflate/deflate these stats?
- Competition: What league?
- Opponent quality: Against who did they excel?

### Step 5: Check Trends
- Improving or declining?
- One season wonder or consistent?
- Age curve: Expected development?

### Step 6: Look for Red/Green Flags
- Any major concerns?
- Any exceptional indicators?

## Summary

**Golden Rules:**
1. **Never judge on one stat** - use combination
2. **Always use per-90** - normalize playing time
3. **Context is critical** - team, system, league matter
4. **Progressive stats > traditional** - show quality, not quantity
5. **Expected stats > raw stats** - show true contribution
6. **Watch the games** - stats don't capture everything
7. **Compare like positions** - different benchmarks for each role
8. **Season trends > single season** - consistency matters

**Best Approach:**
- Use stats to identify candidates
- Use video to confirm
- Use stats + video together for complete picture
