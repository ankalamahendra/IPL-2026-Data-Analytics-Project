/*
================================================================================
IPL 2026 DATA ANALYTICS - POWER QUERY (M) TRANSFORMATIONS
File: 04_PowerBI/Power_Query_Transformations.m
Aligned with Codebasics End-to-End Cricket Analytics Workflow (Phase 6)

HOW TO USE IN POWER BI DESKTOP:
1. Open Power BI Desktop -> Home -> Transform Data (Power Query Editor).
2. Create Parameter: Manage Parameters -> New Parameter
   - Name: pDataFolder
   - Type: Text
   - Current Value: C:\IPL Data Analytics – End-to-End Performance Analysis and Best Playing XI Selection\IPL_Data_Analytics_Project\01_Data\Processed
3. For each query below (FactMatches, FactDeliveries, DimPlayer, DimTeam, DimVenue, DimDate, DimSeason):
   - Home -> New Source -> Blank Query -> View -> Advanced Editor
   - Paste the M block for that query, rename the query, and click Close & Apply.
================================================================================
*/


// =============================================================================
// PARAMETER: pDataFolder
// Purpose: Centralizes local folder path so switching machines requires 1 edit.
// =============================================================================
"C:\IPL Data Analytics – End-to-End Performance Analysis and Best Playing XI Selection\IPL_Data_Analytics_Project\01_Data\Processed" meta [IsParameterQuery=true, Type="Text", IsParameterQueryRequired=true]


// =============================================================================
// QUERY 1: FactMatches
// Source: matches.csv (74 rows)
// Purpose:
//   - Verify exact Power BI data types (locale-safe "en-US").
//   - Remove redundant audit/constant columns (venue_raw, overs_limit) to save memory.
//   - Standardize null text fields for clean BI slicers ("No Result", "None", "N/A").
//   - Add Stage Sort Order so Playoffs sort in tournament sequence rather than A-Z.
// =============================================================================
let
    Source = Csv.Document(
        File.Contents(pDataFolder & "\matches.csv"),
        [Delimiter=",", Columns=31, Encoding=65001, QuoteStyle=QuoteStyle.Csv]
    ),
    PromotedHeaders = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
    ChangedTypes = Table.TransformColumnTypes(
        PromotedHeaders,
        {
            {"match_id", Int64.Type},
            {"season", type text},
            {"match_date", type date},
            {"match_number", Int64.Type},
            {"stage", type text},
            {"city", type text},
            {"venue", type text},
            {"team1", type text},
            {"team2", type text},
            {"toss_winner", type text},
            {"toss_decision", type text},
            {"outcome_result", type text},
            {"outcome_method", type text},
            {"winner", type text},
            {"win_by_runs", Int64.Type},
            {"win_by_wickets", Int64.Type},
            {"super_over_flag", type logical},
            {"player_of_match", type text},
            {"overs_limit", Int64.Type},
            {"total_innings_played", Int64.Type},
            {"batting_first_team", type text},
            {"batting_second_team", type text},
            {"first_innings_runs", Int64.Type},
            {"first_innings_wickets", Int64.Type},
            {"second_innings_runs", Int64.Type},
            {"second_innings_wickets", Int64.Type},
            {"venue_raw", type text},
            {"match_month", type text},
            {"is_playoff", type logical},
            {"win_type", type text},
            {"toss_winner_won_match", type logical}
        },
        "en-US"
    ),
    RemovedUnusedColumns = Table.RemoveColumns(ChangedTypes, {"venue_raw", "overs_limit"}),
    ReplacedNullLabels = Table.ReplaceValue(
        Table.ReplaceValue(
            Table.ReplaceValue(RemovedUnusedColumns, null, "No Result", Replacer.ReplaceValue, {"winner"}),
            null, "None", Replacer.ReplaceValue, {"player_of_match"}
        ),
        null, "N/A", Replacer.ReplaceValue, {"batting_second_team"}
    ),
    AddedStageSortOrder = Table.AddColumn(
        ReplacedNullLabels,
        "Stage Sort Order",
        each if [stage] = "League" then 1
             else if [stage] = "Qualifier 1" then 2
             else if [stage] = "Eliminator" then 3
             else if [stage] = "Qualifier 2" then 4
             else if [stage] = "Final" then 5
             else 99,
        Int64.Type
    ),
    RenamedColumns = Table.RenameColumns(
        AddedStageSortOrder,
        {
            {"match_id", "Match ID"},
            {"season", "Season"},
            {"match_date", "Match Date"},
            {"match_number", "Match Number"},
            {"stage", "Stage"},
            {"city", "City"},
            {"venue", "Venue"},
            {"team1", "Team 1"},
            {"team2", "Team 2"},
            {"toss_winner", "Toss Winner"},
            {"toss_decision", "Toss Decision"},
            {"outcome_result", "Outcome Result"},
            {"outcome_method", "Outcome Method"},
            {"winner", "Winner"},
            {"win_by_runs", "Win By Runs"},
            {"win_by_wickets", "Win By Wickets"},
            {"super_over_flag", "Is Super Over Match"},
            {"player_of_match", "Player of the Match"},
            {"total_innings_played", "Total Innings Played"},
            {"batting_first_team", "Batting First Team"},
            {"batting_second_team", "Batting Second Team"},
            {"first_innings_runs", "First Innings Runs"},
            {"first_innings_wickets", "First Innings Wickets"},
            {"second_innings_runs", "Second Innings Runs"},
            {"second_innings_wickets", "Second Innings Wickets"},
            {"match_month", "Match Month"},
            {"is_playoff", "Is Playoff"},
            {"win_type", "Win Type"},
            {"toss_winner_won_match", "Toss Winner Won Match"}
        }
    )
in
    RenamedColumns


// =============================================================================
// QUERY 2: FactDeliveries
// Source: deliveries.csv (17,527 rows)
// Purpose:
//   - Enforce strict numeric/logical types for fast DAX aggregation.
//   - Drop internal parser columns (over_index, actual_delivery) to shrink model size.
//   - Add Batter Ball Faced Flag (1 if not wide, else 0) for direct DAX SUM().
//   - Add Match Phase Sort Order (1=Powerplay, 2=Middle, 3=Death, 4=Super Over).
//   - Replace empty wicket_kind/fielder with "None" only on non-wicket rows where helpful,
//     keeping player_dismissed_id null when no dismissal occurred.
// =============================================================================
let
    Source = Csv.Document(
        File.Contents(pDataFolder & "\deliveries.csv"),
        [Delimiter=",", Columns=39, Encoding=65001, QuoteStyle=QuoteStyle.Csv]
    ),
    PromotedHeaders = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
    ChangedTypes = Table.TransformColumnTypes(
        PromotedHeaders,
        {
            {"delivery_id", type text},
            {"match_id", Int64.Type},
            {"innings_number", Int64.Type},
            {"is_super_over", type logical},
            {"batting_team", type text},
            {"bowling_team", type text},
            {"over_index", Int64.Type},
            {"over_number", Int64.Type},
            {"ball_in_over", Int64.Type},
            {"actual_delivery", type text},
            {"batter", type text},
            {"batter_id", type text},
            {"bowler", type text},
            {"bowler_id", type text},
            {"non_striker", type text},
            {"non_striker_id", type text},
            {"batter_runs", Int64.Type},
            {"extras_runs", Int64.Type},
            {"total_runs", Int64.Type},
            {"wides", Int64.Type},
            {"noballs", Int64.Type},
            {"byes", Int64.Type},
            {"legbyes", Int64.Type},
            {"penalty", Int64.Type},
            {"is_wide", type logical},
            {"is_noball", type logical},
            {"is_legal_delivery", type logical},
            {"is_wicket", type logical},
            {"player_dismissed", type text},
            {"player_dismissed_id", type text},
            {"wicket_kind", type text},
            {"fielder", type text},
            {"is_bowler_wicket", type logical},
            {"has_replacement", type logical},
            {"match_phase", type text},
            {"is_four", type logical},
            {"is_six", type logical},
            {"bowler_runs_conceded", Int64.Type},
            {"is_dot_ball", type logical}
        },
        "en-US"
    ),
    RemovedUnusedColumns = Table.RemoveColumns(ChangedTypes, {"over_index", "actual_delivery"}),
    AddedBatterBallFlag = Table.AddColumn(
        RemovedUnusedColumns,
        "Is Ball Faced",
        each if [is_wide] then false else true,
        type logical
    ),
    AddedPhaseSortOrder = Table.AddColumn(
        AddedBatterBallFlag,
        "Phase Sort Order",
        each if [match_phase] = "Powerplay (1-6)" then 1
             else if [match_phase] = "Middle (7-15)" then 2
             else if [match_phase] = "Death (16-20)" then 3
             else 4,
        Int64.Type
    ),
    AddedSeasonColumn = Table.AddColumn(AddedPhaseSortOrder, "Season", each "2026", type text),
    RenamedColumns = Table.RenameColumns(
        AddedSeasonColumn,
        {
            {"delivery_id", "Delivery ID"},
            {"match_id", "Match ID"},
            {"innings_number", "Innings Number"},
            {"is_super_over", "Is Super Over"},
            {"batting_team", "Batting Team"},
            {"bowling_team", "Bowling Team"},
            {"over_number", "Over Number"},
            {"ball_in_over", "Ball In Over"},
            {"batter", "Batter"},
            {"batter_id", "Batter ID"},
            {"bowler", "Bowler"},
            {"bowler_id", "Bowler ID"},
            {"non_striker", "Non Striker"},
            {"non_striker_id", "Non Striker ID"},
            {"batter_runs", "Batter Runs"},
            {"extras_runs", "Extras Runs"},
            {"total_runs", "Total Runs"},
            {"wides", "Wides"},
            {"noballs", "No Balls"},
            {"byes", "Byes"},
            {"legbyes", "Leg Byes"},
            {"penalty", "Penalty"},
            {"is_wide", "Is Wide"},
            {"is_noball", "Is No Ball"},
            {"is_legal_delivery", "Is Legal Delivery"},
            {"is_wicket", "Is Wicket"},
            {"player_dismissed", "Player Dismissed"},
            {"player_dismissed_id", "Player Dismissed ID"},
            {"wicket_kind", "Wicket Kind"},
            {"fielder", "Fielder"},
            {"is_bowler_wicket", "Is Bowler Wicket"},
            {"has_replacement", "Has Replacement"},
            {"match_phase", "Match Phase"},
            {"is_four", "Is Four"},
            {"is_six", "Is Six"},
            {"bowler_runs_conceded", "Bowler Runs Conceded"},
            {"is_dot_ball", "Is Dot Ball"}
        }
    )
in
    RenamedColumns


// =============================================================================
// QUERY 3: DimPlayer
// Source: player_performance.csv (202 rows)
// Purpose:
//   - Provides unique Player Dimension keyed on Player ID.
//   - Preserves O.B overs string as text ("63.0" instead of numeric 63).
//   - Adds Player Category helper (Batter / Bowler / All-Rounder Candidate / Minimal Play)
//     based strictly on observed workload before verified role metadata is joined.
// =============================================================================
let
    Source = Csv.Document(
        File.Contents(pDataFolder & "\player_performance.csv"),
        [Delimiter=",", Columns=61, Encoding=65001, QuoteStyle=QuoteStyle.Csv]
    ),
    PromotedHeaders = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
    ChangedTypes = Table.TransformColumnTypes(
        PromotedHeaders,
        {
            {"player_id", type text},
            {"player_name", type text},
            {"teams", type text},
            {"matches_in_squad", Int64.Type},
            {"batting_innings", Int64.Type},
            {"runs_scored", Int64.Type},
            {"balls_faced", Int64.Type},
            {"fours", Int64.Type},
            {"sixes", Int64.Type},
            {"dismissals", Int64.Type},
            {"highest_score", Int64.Type},
            {"fifties", Int64.Type},
            {"hundreds", Int64.Type},
            {"not_outs", Int64.Type},
            {"boundary_runs", Int64.Type},
            {"batting_average", type number},
            {"batting_strike_rate", type number},
            {"boundary_pct", type number},
            {"pp_runs", Int64.Type},
            {"pp_balls", Int64.Type},
            {"pp_strike_rate", type number},
            {"pp_boundary_pct", type number},
            {"mid_runs", Int64.Type},
            {"mid_balls", Int64.Type},
            {"mid_strike_rate", type number},
            {"mid_boundary_pct", type number},
            {"death_runs", Int64.Type},
            {"death_balls", Int64.Type},
            {"death_strike_rate", type number},
            {"death_boundary_pct", type number},
            {"bowling_innings", Int64.Type},
            {"legal_balls_bowled", Int64.Type},
            {"runs_conceded", Int64.Type},
            {"wickets_taken", Int64.Type},
            {"dot_balls_bowled", Int64.Type},
            {"fours_conceded", Int64.Type},
            {"sixes_conceded", Int64.Type},
            {"wides_bowled", Int64.Type},
            {"noballs_bowled", Int64.Type},
            {"overs_bowled_display", type text},
            {"overs_decimal", type number},
            {"economy_rate", type number},
            {"bowling_average", type number},
            {"bowling_strike_rate", type number},
            {"dot_ball_pct", type number},
            {"pp_legal_balls", Int64.Type},
            {"pp_runs_conceded", Int64.Type},
            {"pp_wickets", Int64.Type},
            {"pp_economy_rate", type number},
            {"mid_legal_balls", Int64.Type},
            {"mid_runs_conceded", Int64.Type},
            {"mid_wickets", Int64.Type},
            {"mid_economy_rate", type number},
            {"death_legal_balls", Int64.Type},
            {"death_runs_conceded", Int64.Type},
            {"death_wickets", Int64.Type},
            {"death_economy_rate", type number},
            {"catches", Int64.Type},
            {"run_outs", Int64.Type},
            {"stumpings", Int64.Type},
            {"player_of_match_awards", Int64.Type}
        },
        "en-US"
    ),
    DeduplicatedPlayers = Table.Distinct(ChangedTypes, {"player_id"}),
    AddedWorkloadProfile = Table.AddColumn(
        DeduplicatedPlayers,
        "Workload Profile",
        each if [stumpings] > 0 then "Wicketkeeper (Observed)"
             else if [balls_faced] >= 100 and [legal_balls_bowled] >= 60 then "All-Rounder (Workload)"
             else if [balls_faced] >= 100 then "Primary Batter (Workload)"
             else if [legal_balls_bowled] >= 60 then "Primary Bowler (Workload)"
             else "Limited Workload",
        type text
    ),
    RenamedColumns = Table.RenameColumns(
        AddedWorkloadProfile,
        {
            {"player_id", "Player ID"},
            {"player_name", "Player Name"},
            {"teams", "Team"},
            {"matches_in_squad", "Matches In Squad"},
            {"batting_innings", "Batting Innings"},
            {"runs_scored", "Career Runs (2026)"},
            {"balls_faced", "Career Balls Faced (2026)"},
            {"fours", "Fours"},
            {"sixes", "Sixes"},
            {"dismissals", "Dismissals"},
            {"highest_score", "Highest Score"},
            {"fifties", "Fifties"},
            {"hundreds", "Hundreds"},
            {"not_outs", "Not Outs"},
            {"boundary_runs", "Boundary Runs"},
            {"batting_average", "Batting Average"},
            {"batting_strike_rate", "Batting Strike Rate"},
            {"boundary_pct", "Boundary %"},
            {"bowling_innings", "Bowling Innings"},
            {"legal_balls_bowled", "Legal Balls Bowled"},
            {"runs_conceded", "Runs Conceded"},
            {"wickets_taken", "Career Wickets (2026)"},
            {"dot_balls_bowled", "Dot Balls Bowled"},
            {"overs_bowled_display", "Overs Bowled"},
            {"overs_decimal", "Overs Decimal"},
            {"economy_rate", "Economy Rate"},
            {"bowling_average", "Bowling Average"},
            {"bowling_strike_rate", "Bowling Strike Rate"},
            {"dot_ball_pct", "Dot Ball %"},
            {"catches", "Catches"},
            {"run_outs", "Run Outs"},
            {"stumpings", "Stumpings"},
            {"player_of_match_awards", "POTM Awards"}
        }
    )
in
    RenamedColumns


// =============================================================================
// QUERY 4: DimTeam
// Source: team_performance.csv (10 rows)
// Purpose:
//   - Provides unique Team Dimension keyed on Team Name.
//   - Adds official short codes (RCB, GT, CSK, etc.) for compact charts and labels.
// =============================================================================
let
    Source = Csv.Document(
        File.Contents(pDataFolder & "\team_performance.csv"),
        [Delimiter=",", Columns=26, Encoding=65001, QuoteStyle=QuoteStyle.Csv]
    ),
    PromotedHeaders = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
    ChangedTypes = Table.TransformColumnTypes(
        PromotedHeaders,
        {
            {"team", type text},
            {"matches_played", Int64.Type},
            {"decisive_matches", Int64.Type},
            {"matches_won", Int64.Type},
            {"matches_lost", Int64.Type},
            {"no_results", Int64.Type},
            {"super_over_wins", Int64.Type},
            {"super_over_losses", Int64.Type},
            {"win_pct", type number},
            {"toss_wins", Int64.Type},
            {"toss_win_pct", type number},
            {"toss_bat_count", Int64.Type},
            {"toss_field_count", Int64.Type},
            {"toss_winner_match_wins", Int64.Type},
            {"toss_win_match_win_pct", type number},
            {"batting_first_matches", Int64.Type},
            {"defending_wins", Int64.Type},
            {"defending_win_pct", type number},
            {"chasing_matches", Int64.Type},
            {"chasing_wins", Int64.Type},
            {"chasing_win_pct", type number},
            {"total_runs_scored", Int64.Type},
            {"total_wickets_lost", Int64.Type},
            {"avg_first_innings_score", type number},
            {"total_runs_conceded", Int64.Type},
            {"total_wickets_taken", Int64.Type}
        },
        "en-US"
    ),
    AddedTeamCode = Table.AddColumn(
        ChangedTypes,
        "Team Code",
        each if [team] = "Chennai Super Kings" then "CSK"
             else if [team] = "Delhi Capitals" then "DC"
             else if [team] = "Gujarat Titans" then "GT"
             else if [team] = "Kolkata Knight Riders" then "KKR"
             else if [team] = "Lucknow Super Giants" then "LSG"
             else if [team] = "Mumbai Indians" then "MI"
             else if [team] = "Punjab Kings" then "PBKS"
             else if [team] = "Rajasthan Royals" then "RR"
             else if [team] = "Royal Challengers Bengaluru" then "RCB"
             else if [team] = "Sunrisers Hyderabad" then "SRH"
             else "OTH",
        type text
    ),
    DeduplicatedTeams = Table.Distinct(AddedTeamCode, {"team"}),
    RenamedColumns = Table.RenameColumns(
        DeduplicatedTeams,
        {
            {"team", "Team Name"},
            {"matches_played", "Matches Played"},
            {"decisive_matches", "Decisive Matches"},
            {"matches_won", "Matches Won"},
            {"matches_lost", "Matches Lost"},
            {"no_results", "No Results"},
            {"super_over_wins", "Super Over Wins"},
            {"super_over_losses", "Super Over Losses"},
            {"win_pct", "Win %"},
            {"toss_wins", "Toss Wins"},
            {"toss_win_pct", "Toss Win %"},
            {"toss_bat_count", "Toss Bat Count"},
            {"toss_field_count", "Toss Field Count"},
            {"toss_winner_match_wins", "Toss Winner Match Wins"},
            {"toss_win_match_win_pct", "Toss Win Match Win %"},
            {"batting_first_matches", "Batting First Matches"},
            {"defending_wins", "Defending Wins"},
            {"defending_win_pct", "Defending Win %"},
            {"chasing_matches", "Chasing Matches"},
            {"chasing_wins", "Chasing Wins"},
            {"chasing_win_pct", "Chasing Win %"},
            {"total_runs_scored", "Total Runs Scored"},
            {"total_wickets_lost", "Total Wickets Lost"},
            {"avg_first_innings_score", "Avg First Innings Score"},
            {"total_runs_conceded", "Total Runs Conceded"},
            {"total_wickets_taken", "Total Wickets Taken"}
        }
    )
in
    RenamedColumns


// =============================================================================
// QUERY 5: DimVenue
// Source: Referenced from FactMatches (13 distinct stadiums)
// Purpose: Clean Stadium & City dimension table avoiding repeated text in FactMatches.
// =============================================================================
let
    Source = FactMatches,
    SelectedCols = Table.SelectColumns(Source, {"Venue", "City"}),
    DistinctVenues = Table.Distinct(SelectedCols, {"Venue"}),
    AddedShortName = Table.AddColumn(
        DistinctVenues,
        "Venue Short Name",
        each Text.BeforeDelimiter([Venue], ","),
        type text
    ),
    SortedVenues = Table.Sort(AddedShortName, {{"City", Order.Ascending}})
in
    SortedVenues


// =============================================================================
// QUERY 6: DimDate
// Source: Generated dynamically from FactMatches date range (2026-03-28 to 2026-05-31)
// Purpose: Standard calendar table for time-intelligence and chronological match trends.
// =============================================================================
let
    StartDate = List.Min(FactMatches[Match Date]),
    EndDate = List.Max(FactMatches[Match Date]),
    DayCount = Duration.Days(EndDate - StartDate) + 1,
    DateList = List.Dates(StartDate, DayCount, #duration(1, 0, 0, 0)),
    DateTable = Table.FromList(DateList, Splitter.SplitByNothing(), {"Match Date"}, null, ExtraValues.Error),
    TypedDate = Table.TransformColumnTypes(DateTable, {{"Match Date", type date}}),
    AddedYear = Table.AddColumn(TypedDate, "Year", each Date.Year([Match Date]), Int64.Type),
    AddedMonthNum = Table.AddColumn(AddedYear, "Month Number", each Date.Month([Match Date]), Int64.Type),
    AddedMonthName = Table.AddColumn(AddedMonthNum, "Month Name", each Date.MonthName([Match Date], "en-US"), type text),
    AddedWeekNum = Table.AddColumn(AddedMonthName, "Week of Year", each Date.WeekOfYear([Match Date]), Int64.Type),
    AddedDayName = Table.AddColumn(AddedWeekNum, "Day Name", each Date.DayOfWeekName([Match Date], "en-US"), type text),
    AddedIsWeekend = Table.AddColumn(AddedDayName, "Is Weekend", each Date.DayOfWeek([Match Date], Day.Monday) >= 5, type logical)
in
    AddedIsWeekend


// =============================================================================
// QUERY 7: DimSeason
// Source: Referenced from FactMatches
// Purpose: Clean Season dimension keeping the Star Schema extensible for future seasons.
// =============================================================================
let
    Source = FactMatches,
    SelectedSeason = Table.Distinct(Table.SelectColumns(Source, {"Season"})),
    AddedLabel = Table.AddColumn(SelectedSeason, "Season Label", each "IPL " & [Season], type text),
    AddedYearInt = Table.AddColumn(AddedLabel, "Season Year", each Int64.From([Season]), Int64.Type)
in
    AddedYearInt
