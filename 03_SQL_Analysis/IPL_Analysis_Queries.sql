-- ============================================================================
-- IPL 2026 DATA ANALYTICS - OPTIONAL MYSQL ANALYTICAL MODULE
-- File: 03_SQL_Analysis/IPL_Analysis_Queries.sql
-- Target Engine: MySQL 8.0+
-- Data Sources:
--   - 01_Data/Processed/matches.csv (74 rows)
--   - 01_Data/Processed/deliveries.csv (17,527 rows)
--   - 01_Data/Metadata/player_roles.csv (202 rows)
-- ============================================================================

CREATE DATABASE IF NOT EXISTS ipl_analytics_2026;
USE ipl_analytics_2026;

-- ----------------------------------------------------------------------------
-- 1. SCHEMA DEFINITION (DDL)
-- ----------------------------------------------------------------------------

DROP TABLE IF EXISTS deliveries;
DROP TABLE IF EXISTS matches;
DROP TABLE IF EXISTS player_roles;

CREATE TABLE matches (
    match_id INT PRIMARY KEY,
    season VARCHAR(10) NOT NULL,
    match_date DATE NOT NULL,
    match_number INT NULL,
    stage VARCHAR(30) NOT NULL,
    city VARCHAR(50) NOT NULL,
    venue VARCHAR(120) NOT NULL,
    team1 VARCHAR(60) NOT NULL,
    team2 VARCHAR(60) NOT NULL,
    toss_winner VARCHAR(60) NULL,
    toss_decision VARCHAR(15) NULL,
    outcome_result VARCHAR(20) NOT NULL,
    outcome_method VARCHAR(20) NOT NULL,
    winner VARCHAR(60) NULL,
    win_by_runs INT NULL,
    win_by_wickets INT NULL,
    super_over_flag TINYINT(1) NOT NULL,
    player_of_match VARCHAR(80) NULL,
    overs_limit INT NOT NULL,
    total_innings_played INT NOT NULL,
    batting_first_team VARCHAR(60) NULL,
    batting_second_team VARCHAR(60) NULL,
    first_innings_runs INT NULL,
    first_innings_wickets INT NULL,
    second_innings_runs INT NULL,
    second_innings_wickets INT NULL,
    venue_raw VARCHAR(120) NULL,
    match_month VARCHAR(20) NOT NULL,
    is_playoff TINYINT(1) NOT NULL,
    win_type VARCHAR(30) NOT NULL,
    toss_winner_won_match TINYINT(1) NOT NULL
);

CREATE TABLE deliveries (
    delivery_id VARCHAR(40) PRIMARY KEY,
    match_id INT NOT NULL,
    innings_number INT NOT NULL,
    is_super_over TINYINT(1) NOT NULL,
    batting_team VARCHAR(60) NOT NULL,
    bowling_team VARCHAR(60) NOT NULL,
    over_index INT NOT NULL,
    over_number INT NOT NULL,
    ball_in_over INT NOT NULL,
    actual_delivery VARCHAR(10) NULL,
    batter VARCHAR(80) NOT NULL,
    batter_id VARCHAR(20) NOT NULL,
    bowler VARCHAR(80) NOT NULL,
    bowler_id VARCHAR(20) NOT NULL,
    non_striker VARCHAR(80) NOT NULL,
    non_striker_id VARCHAR(20) NOT NULL,
    batter_runs INT NOT NULL,
    extras_runs INT NOT NULL,
    total_runs INT NOT NULL,
    wides INT NOT NULL,
    noballs INT NOT NULL,
    byes INT NOT NULL,
    legbyes INT NOT NULL,
    penalty INT NOT NULL,
    is_wide TINYINT(1) NOT NULL,
    is_noball TINYINT(1) NOT NULL,
    is_legal_delivery TINYINT(1) NOT NULL,
    is_wicket TINYINT(1) NOT NULL,
    player_dismissed VARCHAR(80) NULL,
    player_dismissed_id VARCHAR(20) NULL,
    wicket_kind VARCHAR(40) NULL,
    fielder VARCHAR(80) NULL,
    is_bowler_wicket TINYINT(1) NOT NULL,
    has_replacement TINYINT(1) NOT NULL,
    match_phase VARCHAR(30) NOT NULL,
    is_four TINYINT(1) NOT NULL,
    is_six TINYINT(1) NOT NULL,
    bowler_runs_conceded INT NOT NULL,
    is_dot_ball TINYINT(1) NOT NULL,
    CONSTRAINT fk_deliveries_match FOREIGN KEY (match_id) REFERENCES matches(match_id)
);

CREATE TABLE player_roles (
    player_id VARCHAR(20) PRIMARY KEY,
    player_name VARCHAR(80) NOT NULL,
    team VARCHAR(60) NOT NULL,
    observed_batting_slot VARCHAR(30) NOT NULL,
    avg_entry_over DECIMAL(5,2) NULL,
    opener_pct DECIMAL(5,3) NOT NULL,
    stumping_verified_wk TINYINT(1) NOT NULL,
    bowling_style VARCHAR(20) NOT NULL,
    primary_role VARCHAR(40) NOT NULL,
    role_verification_status VARCHAR(60) NOT NULL
);

-- ============================================================================
-- DATA IMPORT NOTE:
-- In MySQL Workbench, use "Table Data Import Wizard" to load matches.csv,
-- deliveries.csv, and player_roles.csv, OR enable local_infile and run
-- LOAD DATA LOCAL INFILE (converting Python True/False strings to 1/0 if needed).
-- ============================================================================


-- ----------------------------------------------------------------------------
-- QUERY 1: Top 10 Run Scorers (SELECT, WHERE, GROUP BY, HAVING, Aggregations)
-- Applies official balls-faced rule (exclude wides; isolate regular innings)
-- ----------------------------------------------------------------------------
SELECT
    batter AS player_name,
    MAX(batting_team) AS team,
    SUM(batter_runs) AS total_runs,
    SUM(CASE WHEN is_wide = 0 THEN 1 ELSE 0 END) AS balls_faced,
    ROUND(
        SUM(batter_runs) * 100.0 / NULLIF(SUM(CASE WHEN is_wide = 0 THEN 1 ELSE 0 END), 0),
        2
    ) AS strike_rate,
    SUM(is_four) AS fours,
    SUM(is_six) AS sixes
FROM deliveries
WHERE is_super_over = 0
GROUP BY batter_id, batter
HAVING SUM(CASE WHEN is_wide = 0 THEN 1 ELSE 0 END) >= 150
ORDER BY total_runs DESC, strike_rate DESC
LIMIT 10;


-- ----------------------------------------------------------------------------
-- QUERY 2: Top 10 Wicket-Takers & Economy (GROUP BY, HAVING, Bowling Rules)
-- Excludes wides/no-balls from legal balls and non-bowler dismissals
-- ----------------------------------------------------------------------------
SELECT
    bowler AS player_name,
    MAX(bowling_team) AS team,
    SUM(is_bowler_wicket) AS wickets_taken,
    SUM(is_legal_delivery) AS legal_balls,
    CONCAT(FLOOR(SUM(is_legal_delivery) / 6), '.', MOD(SUM(is_legal_delivery), 6)) AS overs_display,
    SUM(bowler_runs_conceded) AS runs_conceded,
    ROUND(SUM(bowler_runs_conceded) / (SUM(is_legal_delivery) / 6.0), 2) AS economy_rate,
    ROUND(SUM(is_legal_delivery) * 1.0 / NULLIF(SUM(is_bowler_wicket), 0), 2) AS bowling_strike_rate
FROM deliveries
WHERE is_super_over = 0
GROUP BY bowler_id, bowler
HAVING SUM(is_legal_delivery) >= 180
ORDER BY wickets_taken DESC, economy_rate ASC
LIMIT 10;


-- ----------------------------------------------------------------------------
-- QUERY 3: Batting Average & Strike Rate Rankings (CTEs + DENSE_RANK)
-- Accurately separates batter dismissals (excluding 'retired hurt')
-- ----------------------------------------------------------------------------
WITH batting_agg AS (
    SELECT
        batter_id AS player_id,
        batter AS player_name,
        SUM(batter_runs) AS total_runs,
        SUM(CASE WHEN is_wide = 0 THEN 1 ELSE 0 END) AS balls_faced
    FROM deliveries
    WHERE is_super_over = 0
    GROUP BY batter_id, batter
),
dismissal_agg AS (
    SELECT
        player_dismissed_id AS player_id,
        COUNT(*) AS dismissals
    FROM deliveries
    WHERE is_super_over = 0
      AND is_wicket = 1
      AND wicket_kind <> 'retired hurt'
    GROUP BY player_dismissed_id
)
SELECT
    b.player_name,
    b.total_runs,
    b.balls_faced,
    COALESCE(d.dismissals, 0) AS dismissals,
    ROUND(b.total_runs * 1.0 / NULLIF(d.dismissals, 0), 2) AS batting_average,
    ROUND(b.total_runs * 100.0 / NULLIF(b.balls_faced, 0), 2) AS strike_rate,
    DENSE_RANK() OVER (ORDER BY (b.total_runs * 1.0 / NULLIF(d.dismissals, 0)) DESC) AS avg_rank,
    DENSE_RANK() OVER (ORDER BY (b.total_runs * 100.0 / NULLIF(b.balls_faced, 0)) DESC) AS sr_rank
FROM batting_agg b
LEFT JOIN dismissal_agg d ON b.player_id = d.player_id
WHERE b.balls_faced >= 150
ORDER BY batting_average DESC
LIMIT 15;


-- ----------------------------------------------------------------------------
-- QUERY 4: Top 3 Phase-Wise Batting Specialists (CTE + ROW_NUMBER Window)
-- Identifies elite scorers in Powerplay (1-6), Middle (7-15), and Death (16-20)
-- ----------------------------------------------------------------------------
WITH phase_batting AS (
    SELECT
        match_phase,
        batter AS player_name,
        MAX(batting_team) AS team,
        SUM(batter_runs) AS phase_runs,
        SUM(CASE WHEN is_wide = 0 THEN 1 ELSE 0 END) AS phase_balls,
        ROUND(
            SUM(batter_runs) * 100.0 / NULLIF(SUM(CASE WHEN is_wide = 0 THEN 1 ELSE 0 END), 0),
            2
        ) AS phase_sr
    FROM deliveries
    WHERE is_super_over = 0
    GROUP BY match_phase, batter_id, batter
    HAVING SUM(CASE WHEN is_wide = 0 THEN 1 ELSE 0 END) >= 50
),
ranked_phases AS (
    SELECT
        *,
        ROW_NUMBER() OVER (PARTITION BY match_phase ORDER BY phase_sr DESC, phase_runs DESC) AS phase_rank
    FROM phase_batting
)
SELECT
    match_phase,
    phase_rank,
    player_name,
    team,
    phase_runs,
    phase_balls,
    phase_sr
FROM ranked_phases
WHERE phase_rank <= 3
ORDER BY
    CASE match_phase
        WHEN 'Powerplay (1-6)' THEN 1
        WHEN 'Middle (7-15)' THEN 2
        ELSE 3
    END,
    phase_rank;


-- ----------------------------------------------------------------------------
-- QUERY 5: Role-Based Player Evaluation (LEFT JOIN with player_roles)
-- Preserves all players from player_roles while attaching bowling/batting KPIs
-- ----------------------------------------------------------------------------
WITH bat_summary AS (
    SELECT
        batter_id,
        SUM(batter_runs) AS runs_scored,
        SUM(CASE WHEN is_wide = 0 THEN 1 ELSE 0 END) AS balls_faced
    FROM deliveries
    WHERE is_super_over = 0
    GROUP BY batter_id
),
bowl_summary AS (
    SELECT
        bowler_id,
        SUM(is_bowler_wicket) AS wickets_taken,
        SUM(is_legal_delivery) AS legal_balls,
        SUM(bowler_runs_conceded) AS runs_conceded
    FROM deliveries
    WHERE is_super_over = 0
    GROUP BY bowler_id
)
SELECT
    pr.player_name,
    pr.team,
    pr.primary_role,
    pr.bowling_style,
    COALESCE(ba.runs_scored, 0) AS runs_scored,
    COALESCE(ba.balls_faced, 0) AS balls_faced,
    COALESCE(bw.wickets_taken, 0) AS wickets_taken,
    ROUND(bw.runs_conceded / NULLIF(bw.legal_balls / 6.0, 0), 2) AS economy_rate
FROM player_roles pr
LEFT JOIN bat_summary ba ON pr.player_id = ba.batter_id
LEFT JOIN bowl_summary bw ON pr.player_id = bw.bowler_id
WHERE pr.primary_role = 'All-Rounder'
ORDER BY wickets_taken DESC, runs_scored DESC;


-- ----------------------------------------------------------------------------
-- QUERY 6: Venue Scoring Profiles vs. Tournament Benchmark (Subquery)
-- Compares each venue's Avg 1st Innings Score against overall tournament avg
-- ----------------------------------------------------------------------------
SELECT
    venue,
    city,
    COUNT(*) AS decisive_matches,
    ROUND(AVG(first_innings_runs), 2) AS avg_1st_innings,
    ROUND(
        AVG(first_innings_runs) - (
            SELECT AVG(first_innings_runs)
            FROM matches
            WHERE outcome_result <> 'no result'
        ),
        2
    ) AS diff_vs_league_avg,
    ROUND(
        SUM(CASE WHEN win_type = 'Chasing (Wickets)' THEN 1 ELSE 0 END) * 100.0 / COUNT(*),
        1
    ) AS chasing_win_pct
FROM matches
WHERE outcome_result <> 'no result'
GROUP BY venue, city
ORDER BY avg_1st_innings DESC;


-- ----------------------------------------------------------------------------
-- QUERY 7: IPL 2026 Franchise Standings (CTE + UNION ALL + RANK)
-- ----------------------------------------------------------------------------
WITH team_matches AS (
    SELECT team1 AS team, winner, outcome_result FROM matches
    UNION ALL
    SELECT team2 AS team, winner, outcome_result FROM matches
)
SELECT
    team,
    COUNT(*) AS matches_played,
    SUM(CASE WHEN outcome_result = 'no result' THEN 1 ELSE 0 END) AS no_results,
    SUM(CASE WHEN winner = team AND outcome_result <> 'no result' THEN 1 ELSE 0 END) AS wins,
    SUM(CASE WHEN winner <> team AND outcome_result <> 'no result' THEN 1 ELSE 0 END) AS losses,
    ROUND(
        SUM(CASE WHEN winner = team AND outcome_result <> 'no result' THEN 1 ELSE 0 END) * 100.0
        / NULLIF(SUM(CASE WHEN outcome_result <> 'no result' THEN 1 ELSE 0 END), 0),
        2
    ) AS win_pct,
    RANK() OVER (
        ORDER BY
            SUM(CASE WHEN winner = team AND outcome_result <> 'no result' THEN 1 ELSE 0 END) DESC,
            (SUM(CASE WHEN winner = team AND outcome_result <> 'no result' THEN 1 ELSE 0 END) * 1.0
             / NULLIF(SUM(CASE WHEN outcome_result <> 'no result' THEN 1 ELSE 0 END), 0)) DESC
    ) AS standings_rank
FROM team_matches
GROUP BY team
ORDER BY wins DESC, win_pct DESC;


-- ----------------------------------------------------------------------------
-- QUERY 8: Match-by-Match Cumulative Runs & Rolling Average (Window Functions)
-- Tracks tournament progression for Orange Cap leader V Suryavanshi
-- ----------------------------------------------------------------------------
WITH player_match_runs AS (
    SELECT
        m.match_date,
        d.match_id,
        d.batter AS player_name,
        SUM(d.batter_runs) AS match_runs,
        SUM(CASE WHEN d.is_wide = 0 THEN 1 ELSE 0 END) AS match_balls
    FROM deliveries d
    INNER JOIN matches m ON d.match_id = m.match_id
    WHERE d.is_super_over = 0
      AND d.batter = 'V Suryavanshi'
    GROUP BY m.match_date, d.match_id, d.batter
)
SELECT
    match_date,
    match_id,
    match_runs,
    match_balls,
    SUM(match_runs) OVER (ORDER BY match_date, match_id) AS cumulative_season_runs,
    ROUND(
        AVG(match_runs) OVER (ORDER BY match_date, match_id ROWS BETWEEN 2 PRECEDING AND CURRENT ROW),
        2
    ) AS rolling_3_innings_avg
FROM player_match_runs
ORDER BY match_date, match_id;


-- ----------------------------------------------------------------------------
-- QUERY 9: Batting Consistency (30+ Knock Rate via Nested CTE)
-- ----------------------------------------------------------------------------
WITH innings_totals AS (
    SELECT
        batter_id,
        batter AS player_name,
        match_id,
        innings_number,
        SUM(batter_runs) AS innings_runs,
        SUM(CASE WHEN is_wide = 0 THEN 1 ELSE 0 END) AS innings_balls
    FROM deliveries
    WHERE is_super_over = 0
    GROUP BY batter_id, batter, match_id, innings_number
)
SELECT
    player_name,
    COUNT(*) AS innings_batted,
    SUM(innings_runs) AS total_runs,
    SUM(CASE WHEN innings_runs >= 30 THEN 1 ELSE 0 END) AS knocks_30_plus,
    SUM(CASE WHEN innings_runs >= 50 THEN 1 ELSE 0 END) AS knocks_50_plus,
    ROUND(SUM(CASE WHEN innings_runs >= 30 THEN 1 ELSE 0 END) * 100.0 / COUNT(*), 1) AS pct_30_plus
FROM innings_totals
GROUP BY batter_id, player_name
HAVING SUM(innings_balls) >= 150
ORDER BY pct_30_plus DESC, total_runs DESC
LIMIT 10;


-- ----------------------------------------------------------------------------
-- QUERY 10: Stage-Wise Chasing vs. Defending & Toss Win Impact (INNER JOIN)
-- ----------------------------------------------------------------------------
SELECT
    m.stage,
    COUNT(DISTINCT m.match_id) AS decisive_matches,
    SUM(CASE WHEN m.win_type = 'Chasing (Wickets)' THEN 1 ELSE 0 END) AS chasing_wins,
    SUM(CASE WHEN m.win_type = 'Defending (Runs)' THEN 1 ELSE 0 END) AS defending_wins,
    SUM(CASE WHEN m.toss_winner_won_match = 1 THEN 1 ELSE 0 END) AS toss_winner_wins,
    ROUND(AVG(m.first_innings_runs), 2) AS avg_1st_innings_score
FROM matches m
WHERE m.outcome_result <> 'no result'
GROUP BY m.stage
ORDER BY
    CASE m.stage
        WHEN 'League' THEN 1
        WHEN 'Qualifier 1' THEN 2
        WHEN 'Eliminator' THEN 3
        WHEN 'Qualifier 2' THEN 4
        WHEN 'Final' THEN 5
    END;
