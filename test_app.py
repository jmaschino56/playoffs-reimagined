from playoff_algorithm import PlayoffAlgorithm
import json

def test_playoff_system():
    """Test the complete playoff system"""
    print("=== MLB Playoffs Reimagined - Test Results ===\n")
    
    algorithm = PlayoffAlgorithm()
    result = algorithm.generate_reimagined_playoffs(2024)
    
    print(f"Season: {result['season']}\n")
    
    # Display division strength analysis
    print("DIVISION STRENGTH ANALYSIS")
    print("=" * 50)
    for league, divisions in result['division_rankings'].items():
        league_name = "AMERICAN LEAGUE" if "american" in league else "NATIONAL LEAGUE"
        print(f"\n{league_name}:")
        
        for i, (div_id, div_data) in enumerate(divisions, 1):
            allocation = result['wildcard_allocation'][div_id]
            win_pct = div_data['win_percentage']
            print(f"  {i}. {div_data['name']}")
            print(f"     Non-Division Record: {allocation['record']} ({win_pct:.3f})")
            print(f"     Wild Card Spots Awarded: {allocation['wildcard_spots']}")
    
    # Compare playoff formats
    print("\n\nPLAYOFF TEAMS COMPARISON")
    print("=" * 50)
    
    for league in ['american_league', 'national_league']:
        league_name = "AMERICAN LEAGUE" if "american" in league else "NATIONAL LEAGUE"
        
        trad_teams = result['traditional_playoffs'][league]['all_teams']
        reim_teams = result['reimagined_playoffs'][league]['all_teams']
        
        print(f"\n{league_name}:")
        print("\nTraditional Format:")
        for i, team in enumerate(trad_teams, 1):
            marker = "(DIV)" if team['is_division_leader'] else "(WC)"
            print(f"  {i}. {team['team_name']} ({team['wins']}-{team['losses']}) {marker}")
        
        print("\nReimagined Format:")
        for i, team in enumerate(reim_teams, 1):
            marker = "(DIV)" if team['is_division_leader'] else "(WC)"
            print(f"  {i}. {team['team_name']} ({team['wins']}-{team['losses']}) {marker}")
        
        # Show changes
        trad_team_ids = {t['team_id'] for t in trad_teams}
        reim_team_ids = {t['team_id'] for t in reim_teams}
        
        added = [t for t in reim_teams if t['team_id'] not in trad_team_ids]
        removed = [t for t in trad_teams if t['team_id'] not in reim_team_ids]
        
        if added or removed:
            print(f"\nChanges in {league_name}:")
            for team in added:
                print(f"  + ADDED: {team['team_name']} ({team['wins']}-{team['losses']})")
            for team in removed:
                print(f"  - REMOVED: {team['team_name']} ({team['wins']}-{team['losses']})")
    
    # Display bracket matchups
    print("\n\nPLAYOFF BRACKETS")
    print("=" * 50)
    
    trad_brackets = algorithm.create_bracket_matchups(result['traditional_playoffs'])
    reim_brackets = algorithm.create_bracket_matchups(result['reimagined_playoffs'])
    
    for league in ['american_league', 'national_league']:
        league_name = "AMERICAN LEAGUE" if "american" in league else "NATIONAL LEAGUE"
        
        print(f"\n{league_name} - Reimagined Format:")
        
        # Byes
        print("  Top Seeds (Bye to Division Series):")
        for i, team in enumerate(reim_brackets[league]['byes'], 1):
            print(f"    #{i} {team['team_name']} ({team['wins']}-{team['losses']})")
        
        # Wild Card Round
        print("  Wild Card Round:")
        for i, matchup in enumerate(reim_brackets[league]['wild_card_round'], 1):
            higher = matchup['higher_seed']
            lower = matchup['lower_seed']
            higher_seed = reim_brackets[league]['all_teams_seeded'].index(higher) + 1
            lower_seed = reim_brackets[league]['all_teams_seeded'].index(lower) + 1
            print(f"    Game {i}: #{higher_seed} {higher['team_name']} vs #{lower_seed} {lower['team_name']}")

if __name__ == "__main__":
    test_playoff_system()