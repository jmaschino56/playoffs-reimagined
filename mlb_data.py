import requests
import pandas as pd
from typing import Dict, List, Tuple
import json

class MLBDataCollector:
    def __init__(self):
        self.base_url = "https://statsapi.mlb.com/api/v1"
        
    def get_standings(self, season: int = 2024) -> Dict:
        """Get standings for both leagues with division records"""
        al_url = f"{self.base_url}/standings?leagueId=103&season={season}"
        nl_url = f"{self.base_url}/standings?leagueId=104&season={season}"
        
        al_response = requests.get(al_url)
        nl_response = requests.get(nl_url)
        
        return {
            'american_league': al_response.json(),
            'national_league': nl_response.json()
        }
    
    def calculate_division_strength(self, standings_data: Dict) -> Dict:
        """Calculate each division's strength based on non-division record"""
        division_strength = {}
        
        for league_name, league_data in standings_data.items():
            for division_data in league_data['records']:
                division_id = division_data['division']['id']
                # Get division name from the API or create from ID mapping
                division_names = {
                    200: "American League West",
                    201: "American League East", 
                    202: "American League Central",
                    203: "National League West",
                    204: "National League East",
                    205: "National League Central"
                }
                division_name = division_names.get(division_id, f"Division {division_id}")
                
                total_wins = 0
                total_losses = 0
                teams_in_division = []
                
                for team_record in division_data['teamRecords']:
                    team_name = team_record['team']['name']
                    team_id = team_record['team']['id']
                    teams_in_division.append({'name': team_name, 'id': team_id})
                    
                    # Calculate non-division record
                    non_division_wins = 0
                    non_division_losses = 0
                    
                    for div_record in team_record['records']['divisionRecords']:
                        if div_record['division']['id'] != division_id:
                            non_division_wins += div_record['wins']
                            non_division_losses += div_record['losses']
                    
                    total_wins += non_division_wins
                    total_losses += non_division_losses
                
                win_pct = total_wins / (total_wins + total_losses) if (total_wins + total_losses) > 0 else 0
                
                division_strength[division_id] = {
                    'name': division_name,
                    'league': league_name,
                    'non_division_wins': total_wins,
                    'non_division_losses': total_losses,
                    'win_percentage': win_pct,
                    'teams': teams_in_division
                }
        
        return division_strength
    
    def get_division_rankings(self, division_strength: Dict) -> Dict:
        """Rank divisions by non-division win percentage within each league"""
        al_divisions = []
        nl_divisions = []
        
        for div_id, div_data in division_strength.items():
            if 'american' in div_data['league'].lower():
                al_divisions.append((div_id, div_data))
            else:
                nl_divisions.append((div_id, div_data))
        
        # Sort by win percentage descending
        al_divisions.sort(key=lambda x: x[1]['win_percentage'], reverse=True)
        nl_divisions.sort(key=lambda x: x[1]['win_percentage'], reverse=True)
        
        return {
            'american_league': al_divisions,
            'national_league': nl_divisions
        }
    
    def allocate_wildcard_spots(self, division_rankings: Dict) -> Dict:
        """Allocate wild card spots: best division gets 2, second gets 1, worst gets 0"""
        allocation = {}
        
        for league, divisions in division_rankings.items():
            for i, (div_id, div_data) in enumerate(divisions):
                if i == 0:  # Best division
                    wildcard_spots = 2
                elif i == 1:  # Second best
                    wildcard_spots = 1
                else:  # Worst division
                    wildcard_spots = 0
                
                allocation[div_id] = {
                    'division_name': div_data['name'],
                    'league': league,
                    'wildcard_spots': wildcard_spots,
                    'win_percentage': div_data['win_percentage'],
                    'record': f"{div_data['non_division_wins']}-{div_data['non_division_losses']}"
                }
        
        return allocation
    
    def get_team_records(self, standings_data: Dict) -> List[Dict]:
        """Extract team records with key playoff information"""
        teams = []
        
        for league_name, league_data in standings_data.items():
            for division_data in league_data['records']:
                division_id = division_data['division']['id']
                # Get division name from the API or create from ID mapping
                division_names = {
                    200: "American League West",
                    201: "American League East", 
                    202: "American League Central",
                    203: "National League West",
                    204: "National League East",
                    205: "National League Central"
                }
                division_name = division_names.get(division_id, f"Division {division_id}")
                
                for team_record in division_data['teamRecords']:
                    teams.append({
                        'team_id': team_record['team']['id'],
                        'team_name': team_record['team']['name'],
                        'league': league_name,
                        'division_id': division_id,
                        'division_name': division_name,
                        'wins': team_record['wins'],
                        'losses': team_record['losses'],
                        'win_pct': team_record['winningPercentage'],
                        'division_rank': team_record['divisionRank'],
                        'league_rank': team_record.get('leagueRank', 99),
                        'is_division_leader': team_record.get('divisionLeader', False),
                        'clinch_indicator': team_record.get('clinchIndicator', '')
                    })
        
        return teams