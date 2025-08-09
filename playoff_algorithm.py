from mlb_data import MLBDataCollector
from typing import Dict, List, Tuple
import pandas as pd

class PlayoffAlgorithm:
    def __init__(self):
        self.data_collector = MLBDataCollector()
    
    def generate_reimagined_playoffs(self, season: int = 2024) -> Dict:
        """Generate the reimagined playoff format"""
        # Get all data
        standings_data = self.data_collector.get_standings(season)
        division_strength = self.data_collector.calculate_division_strength(standings_data)
        division_rankings = self.data_collector.get_division_rankings(division_strength)
        wildcard_allocation = self.data_collector.allocate_wildcard_spots(division_rankings)
        team_records = self.data_collector.get_team_records(standings_data)
        
        # Generate both traditional and reimagined playoff teams
        traditional_playoffs = self._get_traditional_playoffs(team_records)
        reimagined_playoffs = self._get_reimagined_playoffs(team_records, wildcard_allocation)
        
        return {
            'season': season,
            'team_records': team_records,  # Add all team records
            'division_strength': division_strength,
            'division_rankings': division_rankings,
            'wildcard_allocation': wildcard_allocation,
            'traditional_playoffs': traditional_playoffs,
            'reimagined_playoffs': reimagined_playoffs,
            'comparison': self._compare_formats(traditional_playoffs, reimagined_playoffs)
        }
    
    def _get_traditional_playoffs(self, teams: List[Dict]) -> Dict:
        """Get traditional playoff teams (3 division winners + 3 wild cards per league)"""
        al_teams = [t for t in teams if 'american' in t['league'].lower()]
        nl_teams = [t for t in teams if 'national' in t['league'].lower()]
        
        def get_league_playoffs(league_teams):
            # Division winners
            division_winners = []
            divisions = set(t['division_id'] for t in league_teams)
            
            for div_id in divisions:
                div_teams = [t for t in league_teams if t['division_id'] == div_id]
                div_teams.sort(key=lambda x: float(x['win_pct']), reverse=True)
                division_winners.append(div_teams[0])
            
            # Wild cards (best non-division winners)
            non_winners = [t for t in league_teams if not t['is_division_leader']]
            non_winners.sort(key=lambda x: float(x['win_pct']), reverse=True)
            wild_cards = non_winners[:3]
            
            # Sort all playoff teams by record for seeding
            all_playoff_teams = division_winners + wild_cards
            all_playoff_teams.sort(key=lambda x: float(x['win_pct']), reverse=True)
            
            return {
                'division_winners': division_winners,
                'wild_cards': wild_cards,
                'all_teams': all_playoff_teams
            }
        
        return {
            'american_league': get_league_playoffs(al_teams),
            'national_league': get_league_playoffs(nl_teams)
        }
    
    def _get_reimagined_playoffs(self, teams: List[Dict], wildcard_allocation: Dict) -> Dict:
        """Get reimagined playoff teams with redistributed wild cards"""
        al_teams = [t for t in teams if 'american' in t['league'].lower()]
        nl_teams = [t for t in teams if 'national' in t['league'].lower()]
        
        def get_league_playoffs(league_teams, league_name):
            # Division winners (same as traditional)
            division_winners = []
            divisions = set(t['division_id'] for t in league_teams)
            
            for div_id in divisions:
                div_teams = [t for t in league_teams if t['division_id'] == div_id]
                div_teams.sort(key=lambda x: float(x['win_pct']), reverse=True)
                division_winners.append(div_teams[0])
            
            # Redistributed wild cards
            wild_cards = []
            for div_id in divisions:
                # Get number of wild card spots for this division
                spots = wildcard_allocation.get(div_id, {}).get('wildcard_spots', 0)
                
                if spots > 0:
                    # Get non-division winners from this division
                    div_teams = [t for t in league_teams if t['division_id'] == div_id and not t['is_division_leader']]
                    div_teams.sort(key=lambda x: float(x['win_pct']), reverse=True)
                    
                    # Add top teams from this division as wild cards
                    for i in range(min(spots, len(div_teams))):
                        wild_cards.append(div_teams[i])
            
            # Sort wild cards by record
            wild_cards.sort(key=lambda x: float(x['win_pct']), reverse=True)
            wild_cards = wild_cards[:3]  # Ensure we don't exceed 3 wild cards
            
            # Sort all playoff teams by record for seeding
            all_playoff_teams = division_winners + wild_cards
            all_playoff_teams.sort(key=lambda x: float(x['win_pct']), reverse=True)
            
            return {
                'division_winners': division_winners,
                'wild_cards': wild_cards,
                'all_teams': all_playoff_teams
            }
        
        return {
            'american_league': get_league_playoffs(al_teams, 'american_league'),
            'national_league': get_league_playoffs(nl_teams, 'national_league')
        }
    
    def _compare_formats(self, traditional: Dict, reimagined: Dict) -> Dict:
        """Compare traditional vs reimagined playoff formats"""
        comparison = {
            'american_league': {
                'teams_changed': [],
                'teams_added': [],
                'teams_removed': []
            },
            'national_league': {
                'teams_changed': [],
                'teams_added': [],
                'teams_removed': []
            }
        }
        
        for league in ['american_league', 'national_league']:
            trad_teams = {t['team_id'] for t in traditional[league]['all_teams']}
            reim_teams = {t['team_id'] for t in reimagined[league]['all_teams']}
            
            comparison[league]['teams_added'] = [
                t for t in reimagined[league]['all_teams'] 
                if t['team_id'] not in trad_teams
            ]
            comparison[league]['teams_removed'] = [
                t for t in traditional[league]['all_teams'] 
                if t['team_id'] not in reim_teams
            ]
        
        return comparison
    
    def create_bracket_matchups(self, playoff_teams: Dict) -> Dict:
        """Create playoff bracket with bye system"""
        brackets = {}
        
        for league in ['american_league', 'national_league']:
            teams = playoff_teams[league]['all_teams']
            
            # Top 2 teams get byes
            byes = teams[:2]
            
            # Remaining 4 teams play in wild card round
            remaining = teams[2:]
            
            # Matchups: 3v6, 4v5
            if len(remaining) >= 4:
                wild_card_matchups = [
                    {'higher_seed': remaining[0], 'lower_seed': remaining[3]},  # 3v6
                    {'higher_seed': remaining[1], 'lower_seed': remaining[2]}   # 4v5
                ]
            else:
                wild_card_matchups = []
            
            brackets[league] = {
                'byes': byes,
                'wild_card_round': wild_card_matchups,
                'all_teams_seeded': teams
            }
        
        return brackets