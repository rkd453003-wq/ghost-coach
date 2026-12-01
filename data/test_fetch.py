"""Offline tests for the parsing in fetch_nba.py (no network needed)."""
from fetch_nba import (
    contest_buckets,
    defender_rating,
    height_inches,
    league_from_averages,
    league_playtypes,
    order_lineup,
    parse_team_shot_locations,
    pick_lineup,
    playtype_table,
    plusminus,
    result_rows,
    zone_stats,
)


def test_zone_stats_merges_corners_and_skips_backcourt():
    shots = [
        {"SHOT_ZONE_BASIC": "Left Corner 3", "SHOT_MADE_FLAG": 1},
        {"SHOT_ZONE_BASIC": "Right Corner 3", "SHOT_MADE_FLAG": 0},
        {"SHOT_ZONE_BASIC": "Restricted Area", "SHOT_MADE_FLAG": 1},
        {"SHOT_ZONE_BASIC": "Backcourt", "SHOT_MADE_FLAG": 0},
    ]
    z = zone_stats(shots)
    assert z["CORNER3"] == {"fg": 0.5, "att": 2}
    assert z["RA"] == {"fg": 1.0, "att": 1}
    assert "MID" not in z


def test_league_averages():
    rows = [
        {"SHOT_ZONE_BASIC": "Mid-Range", "FGM": 40, "FGA": 100},
        {"SHOT_ZONE_BASIC": "Mid-Range", "FGM": 44, "FGA": 100},
    ]
    assert league_from_averages(rows) == {"MID": 0.42}


def test_parse_team_shot_locations_two_row_header():
    raw = {
        "resultSets": {
            "headers": [
                {"name": "SHOT_CATEGORY", "columnsToSkip": 2, "columnSpan": 3,
                 "columnNames": ["Restricted Area", "Left Corner 3", "Right Corner 3", "Corner 3"]},
                {"name": "columns", "columnNames": ["TEAM_ID", "TEAM_NAME",
                                                    "OPP_FGM", "OPP_FGA", "OPP_FG_PCT",
                                                    "OPP_FGM", "OPP_FGA", "OPP_FG_PCT",
                                                    "OPP_FGM", "OPP_FGA", "OPP_FG_PCT",
                                                    "OPP_FGM", "OPP_FGA", "OPP_FG_PCT"]},
            ],
            "rowSet": [[1, "Team", 60, 100, 0.6, 4, 10, 0.4, 2, 10, 0.2, 6, 20, 0.3]],
        }
    }
    assert parse_team_shot_locations(raw) == {1: {"RA": 0.6, "CORNER3": 0.3}}


def test_defender_rating_is_clamped():
    assert defender_rating(-0.04) == 0.96
    assert defender_rating(0.5) == 1.15
    assert defender_rating(None) == 1.0


def test_lineup_orders_guards_first():
    players = [{"position": "C"}, {"position": "G"}, {"position": "F"}, {"position": "G-F"}, {"position": "F-C"}]
    assert [p["position"] for p in order_lineup(players)] == ["G", "G-F", "F", "F-C", "C"]


def test_height_inches():
    assert height_inches("6-8") == 80
    assert height_inches("7-0") == 84
    assert height_inches(None) is None
    assert height_inches("") is None


def test_result_rows_by_name():
    raw = {"resultSets": [
        {"name": "Other", "headers": ["A"], "rowSet": [[1]]},
        {"name": "ClosestDefenderShooting", "headers": ["X", "Y"], "rowSet": [[1, 2], [3, 4]]},
    ]}
    assert result_rows(raw, "ClosestDefenderShooting") == [{"X": 1, "Y": 2}, {"X": 3, "Y": 4}]
    assert result_rows(raw) == [{"A": 1}]
    assert result_rows(raw, "Missing") == []


def test_playtype_table_and_league():
    rows = [
        {"TEAM_ID": 1, "PLAY_TYPE": "Spotup", "PPP": 1.1, "POSS": 100, "PTS": 110},
        {"TEAM_ID": 2, "PLAY_TYPE": "Spotup", "PPP": 0.9, "POSS": 300, "PTS": 270},
        {"TEAM_ID": 2, "PLAY_TYPE": "Cut", "PPP": 1.3, "POSS": 0, "PTS": 0},
    ]
    assert playtype_table(rows, "TEAM_ID") == {1: {"Spotup": {"ppp": 1.1, "poss": 100}}, 2: {"Spotup": {"ppp": 0.9, "poss": 300}}}
    assert league_playtypes(rows) == {"Spotup": 0.95}


def test_contest_buckets():
    rows = [
        {"CLOSE_DEF_DIST_RANGE": "0-2 Feet - Very Tight", "FG3M": 30, "FG3A": 100, "FGM": 90, "FGA": 150},
        {"CLOSE_DEF_DIST_RANGE": "0-2 Feet - Very Tight", "FG3M": 10, "FG3A": 0},
        {"CLOSE_DEF_DIST_RANGE": "6+ Feet - Wide Open", "FG3M": 45, "FG3A": 100},
        {"CLOSE_DEF_DIST_RANGE": "Unknown", "FG3M": 1, "FG3A": 1},
    ]
    assert contest_buckets(rows) == {"tight": {"fg": 0.3, "att": 100}, "wide": {"fg": 0.45, "att": 100}}


def test_playtype_names_are_normalised():
    rows = [{"TEAM_ID": 1, "PLAY_TYPE": "PRRollMan", "PPP": 1.2, "POSS": 50, "PTS": 60}]
    assert playtype_table(rows, "TEAM_ID") == {1: {"PRRollman": {"ppp": 1.2, "poss": 50}}}
    assert league_playtypes(rows) == {"PRRollman": 1.2}


def test_plusminus_column_by_category():
    assert plusminus({"PCT_PLUSMINUS": -0.02}) == -0.02
    assert plusminus({"PLUSMINUS": 0.015}) == 0.015
    assert plusminus({"NS_FG3_PCT": 0.35, "FG3_PLUSMINUS": -0.03}) == -0.03
    assert plusminus({"D_FG_PCT": 0.4}) is None


def test_lineup_always_has_a_big():
    ps = [{"PLAYER_ID": i} for i in range(8)]
    pos = {0: "G", 1: "G", 2: "G", 3: "F", 4: "G-F", 5: "F", 6: "C", 7: "C"}
    assert [p["PLAYER_ID"] for p in pick_lineup(ps, pos)] == [0, 1, 2, 3, 6]
    pos[2] = "F-C"
    assert [p["PLAYER_ID"] for p in pick_lineup(ps, pos)] == [0, 1, 2, 3, 4]
