import streamlit as st
import pandas as pd
import plotly.graph_objects as go
import plotly.express as px
from playoff_algorithm import PlayoffAlgorithm
from fixed_bracket import display_fixed_two_round_brackets
import requests
from PIL import Image
import io

# Page config
st.set_page_config(
    page_title="MLB Playoffs Reimagined",
    page_icon="⚾",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for MLB styling with mobile responsiveness
st.markdown("""
<style>
    /* Base styles */
    .main-header {
        font-size: 3rem;
        font-weight: bold;
        text-align: center;
        color: #041E42;
        margin-bottom: 2rem;
    }
    .bracket-container {
        background: linear-gradient(135deg, #f5f7fa 0%, #c3cfe2 100%);
        padding: 20px;
        border-radius: 10px;
        margin: 10px 0;
        box-shadow: 0 4px 8px rgba(0,0,0,0.1);
    }
    .team-card {
        background: white;
        padding: 10px;
        border-radius: 8px;
        border-left: 4px solid #041E42;
        margin: 5px 0;
        box-shadow: 0 2px 4px rgba(0,0,0,0.1);
        transition: transform 0.2s ease, box-shadow 0.2s ease;
    }
    .team-card:hover {
        transform: translateY(-2px);
        box-shadow: 0 4px 12px rgba(0,0,0,0.15);
    }
    .division-strength {
        background: #f8f9fa;
        padding: 15px;
        border-radius: 8px;
        border: 1px solid #dee2e6;
    }
    
    /* Loading states */
    .loading-spinner {
        display: flex;
        justify-content: center;
        align-items: center;
        min-height: 200px;
    }
    
    /* Accessibility improvements */
    .sr-only {
        position: absolute;
        width: 1px;
        height: 1px;
        padding: 0;
        margin: -1px;
        overflow: hidden;
        clip: rect(0,0,0,0);
        white-space: nowrap;
        border: 0;
    }
    
    /* Visual hierarchy improvements */
    .playoff-change-added {
        background: #d4edda;
        border-left: 4px solid #28a745;
        padding: 8px 12px;
        margin: 4px 0;
        border-radius: 4px;
    }
    .playoff-change-removed {
        background: #f8d7da;
        border-left: 4px solid #dc3545;
        padding: 8px 12px;
        margin: 4px 0;
        border-radius: 4px;
    }
    
    /* Better contrast for accessibility */
    .high-contrast {
        color: #000000 !important;
        background-color: #ffffff !important;
    }
    
    /* Mobile responsiveness */
    @media (max-width: 768px) {
        .main-header {
            font-size: 2rem;
        }
        .bracket-container {
            padding: 15px;
            margin: 5px 0;
        }
        .team-card {
            padding: 8px;
            font-size: 0.9rem;
        }
        /* Stack columns vertically on mobile */
        .stColumn {
            width: 100% !important;
            flex: 1 1 100% !important;
        }
        /* Improve data table display on mobile */
        [data-testid="stDataFrame"] {
            font-size: 0.8rem;
        }
        /* Better sidebar on mobile */
        .css-1d391kg {
            padding-top: 1rem;
        }
    }
    
    @media (max-width: 480px) {
        .main-header {
            font-size: 1.5rem;
            margin-bottom: 1rem;
        }
        .bracket-container {
            padding: 10px;
        }
        .team-card {
            padding: 6px;
            font-size: 0.8rem;
        }
    }
    
    /* Print styles */
    @media print {
        .main-header {
            color: #000000;
        }
        .team-card {
            box-shadow: none;
            border: 1px solid #000000;
        }
    }
</style>
""", unsafe_allow_html=True)

@st.cache_data(ttl=1800, show_spinner=False)  # Cache for 30 minutes
def load_playoff_data(season):
    """Load and cache playoff data with error handling"""
    try:
        algorithm = PlayoffAlgorithm()
        data = algorithm.generate_reimagined_playoffs(season)
        
        # Validate data structure
        required_keys = ['traditional_playoffs', 'reimagined_playoffs', 'division_rankings', 'wildcard_allocation']
        if not all(key in data for key in required_keys):
            raise ValueError("Incomplete data structure returned from API")
            
        return data
    except Exception as e:
        st.error(f"Failed to load playoff data: {str(e)}")
        # Return empty structure to prevent crashes
        return {
            'traditional_playoffs': {'american_league': {}, 'national_league': {}},
            'reimagined_playoffs': {'american_league': {}, 'national_league': {}},
            'division_rankings': {'american_league': [], 'national_league': []},
            'wildcard_allocation': {},
            'comparison': None,
            'season': season
        }

@st.cache_data(ttl=3600)  # Cache for 1 hour
def get_team_logo_url(team_id):
    """Get team logo URL with fallback options"""
    # Primary MLB logo source
    primary_url = f"https://www.mlbstatic.com/team-logos/{team_id}.svg"
    
    # Alternative sources if primary fails
    fallback_urls = [
        f"https://www.mlbstatic.com/team-logos/team-cap-on-light/{team_id}.svg",
        f"https://a.espncdn.com/i/teamlogos/mlb/500/{team_id}.png"
    ]
    
    return primary_url  # Return primary for now, fallback handled in display function

def display_team_card(team, seed_num=None, is_bye=False):
    """Display a team card with logo and info, enhanced for accessibility"""
    team_name = team['team_name']
    team_id = team['team_id']
    record = f"{team['wins']}-{team['losses']}"
    win_pct = team['win_pct']
    
    seed_text = f"#{seed_num} " if seed_num else ""
    bye_text = " (BYE 🏆)" if is_bye else ""
    
    # Calculate win percentage for better display
    try:
        win_pct_float = float(win_pct)
        win_pct_display = f"{win_pct_float:.3f}"
    except (ValueError, TypeError):
        win_pct_display = win_pct
    
    # Create columns for logo and team info
    col1, col2 = st.columns([1, 4])
    
    with col1:
        # Try to display team logo with better error handling
        try:
            logo_url = get_team_logo_url(team_id)
            st.image(
                logo_url, 
                width=60, 
                caption=f"{team_name} logo"
            )
        except Exception:
            # Better fallback with team initials or emoji
            initials = ''.join([word[0] for word in team_name.split()])
            st.markdown(f"""
            <div style="width: 60px; height: 60px; border-radius: 50%; background: #041E42; color: white; 
                        display: flex; align-items: center; justify-content: center; font-weight: bold; font-size: 0.8rem;">
                {initials if len(initials) <= 3 else '⚾'}
            </div>
            """, unsafe_allow_html=True)
    
    with col2:
        # Enhanced team card with better accessibility
        division_short = team.get('division_name', 'Unknown').replace('American League ', 'AL ').replace('National League ', 'NL ')
        
        st.markdown(f"""
        <div class="team-card" 
             role="article" 
             aria-label="Team information for {team_name}">
            <h4 style="margin: 0 0 8px 0; color: #041E42;">
                {seed_text}{team_name}{bye_text}
            </h4>
            <p style="margin: 4px 0; font-size: 0.9rem;">
                <strong>Record:</strong> 
                <span style="color: {'#28a745' if win_pct_float > 0.600 else '#dc3545' if win_pct_float < 0.400 else '#6c757d'};"
                      title="Win percentage: {win_pct_display}">
                    {record} ({win_pct_display})
                </span>
            </p>
            <p style="margin: 4px 0; font-size: 0.85rem; color: #6c757d;">
                <strong>Division:</strong> {division_short}
            </p>
        </div>
        """, unsafe_allow_html=True)

def display_bracket(bracket_data, title):
    """Display playoff bracket"""
    st.markdown(f"### {title}")
    
    for league in ['american_league', 'national_league']:
        league_name = "American League" if league == 'american_league' else "National League"
        st.markdown(f"#### {league_name}")
        
        bracket = bracket_data[league]
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.markdown("**Top Seeds (Bye to Division Series)**")
            for i, team in enumerate(bracket['byes'], 1):
                display_team_card(team, seed_num=i, is_bye=True)
        
        with col2:
            st.markdown("**Wild Card Round**")
            for i, matchup in enumerate(bracket['wild_card_round']):
                st.markdown(f"**Matchup {i+1}**")
                display_team_card(matchup['higher_seed'], 
                                 seed_num=bracket['all_teams_seeded'].index(matchup['higher_seed']) + 1)
                st.markdown("vs")
                display_team_card(matchup['lower_seed'], 
                                 seed_num=bracket['all_teams_seeded'].index(matchup['lower_seed']) + 1)
                st.markdown("---")

def display_division_strength_analysis(division_rankings, wildcard_allocation):
    """Display division strength analysis with tables"""
    st.markdown("## American League and National League Divisional Records")
    st.markdown("**Wild card spots allocated based on non-division performance:**")
    
    # Display AL and NL side by side
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("### American League")
        display_league_division_table('american_league', division_rankings, wildcard_allocation)
    
    with col2:
        st.markdown("### National League")
        display_league_division_table('national_league', division_rankings, wildcard_allocation)

def display_league_division_table(league, division_rankings, wildcard_allocation):
    """Display cleaned up division table for one league with enhanced accessibility"""
    try:
        divisions = division_rankings[league]
        
        # Create DataFrame with only required columns
        div_data = []
        for div_id, div_info in divisions:
            allocation = wildcard_allocation[div_id]
            
            # Color-code wild card spots
            wildcard_spots = allocation['wildcard_spots']
            if wildcard_spots == 2:
                spots_display = f"🏆 {wildcard_spots} (Best)"
            elif wildcard_spots == 1:
                spots_display = f"🥈 {wildcard_spots} (Second)"
            else:
                spots_display = f"❌ {wildcard_spots} (Weakest)"
                
            div_data.append({
                'Division': div_info['name'].replace('American League ', '').replace('National League ', ''),
                'Non-Divisional Record': allocation['record'],
                'Win %': f"{div_info['win_percentage']:.3f}",  # Format as .xxx
                'Wild Card Spots': spots_display
            })
        
        df = pd.DataFrame(div_data)
        
        # Add explanatory text
        st.markdown(
            f"**{league.replace('_', ' ').title()} Division Strength Rankings** "
            f"*(based on non-divisional performance)*"
        )
        
        # Display table with better configuration
        st.dataframe(
            df, 
            use_container_width=True, 
            hide_index=True,
            column_config={
                "Division": st.column_config.TextColumn(
                    "Division",
                    help="MLB Division"
                ),
                "Non-Divisional Record": st.column_config.TextColumn(
                    "Non-Div Record",
                    help="Combined wins-losses against teams outside their division"
                ),
                "Win %": st.column_config.NumberColumn(
                    "Win %",
                    help="Win percentage against non-divisional opponents",
                    format="%.3f"
                ),
                "Wild Card Spots": st.column_config.TextColumn(
                    "Wild Cards",
                    help="Number of wild card spots allocated based on division strength"
                )
            }
        )
        
    except Exception as e:
        st.error(f"❌ Error displaying division table: {str(e)}")
        st.info("💡 Please try refreshing the data.")

def display_format_comparison(comparison_data):
    """Display format comparison with AL and NL side by side"""
    st.markdown("## Format Comparison")
    
    # Display AL and NL side by side
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("### American League Changes")
        display_league_comparison('american_league', comparison_data)
    
    with col2:
        st.markdown("### National League Changes")
        display_league_comparison('national_league', comparison_data)

def display_league_comparison(league, comparison_data):
    """Display comparison changes for one league with enhanced visual indicators"""
    comparison = comparison_data[league]
    
    if comparison['teams_added'] or comparison['teams_removed']:
        if comparison['teams_added']:
            st.markdown("**Teams Added to Playoffs:**")
            for team in comparison['teams_added']:
                st.markdown(f"""
                <div class="playoff-change-added">
                    <strong>✅ {team['team_name']}</strong> ({team['wins']}-{team['losses']})
                    <span class="sr-only">Added to playoffs</span>
                </div>
                """, unsafe_allow_html=True)
        
        if comparison['teams_removed']:
            st.markdown("**Teams Removed from Playoffs:**")
            for team in comparison['teams_removed']:
                st.markdown(f"""
                <div class="playoff-change-removed">
                    <strong>❌ {team['team_name']}</strong> ({team['wins']}-{team['losses']})
                    <span class="sr-only">Removed from playoffs</span>
                </div>
                """, unsafe_allow_html=True)
    else:
        st.markdown("""
        <div style="text-align: center; padding: 20px; background: #e9ecef; border-radius: 8px; color: #6c757d;">
            <em>🔄 No changes in playoff teams</em>
        </div>
        """, unsafe_allow_html=True)

def display_detailed_standings(playoff_data):
    """Display AL and NL standings broken into divisions with mobile responsiveness"""
    st.markdown("## League Standings by Division")
    
    # Add toggle for mobile-friendly view
    mobile_view = st.checkbox(
        "📱 Mobile-friendly view (stack vertically)",
        help="Stack league tables vertically for easier mobile viewing"
    )
    
    if mobile_view:
        # Stack vertically for mobile
        st.markdown("### American League")
        display_league_standings('american_league', playoff_data)
        
        st.markdown("---")
        
        st.markdown("### National League")
        display_league_standings('national_league', playoff_data)
    else:
        # Side by side for desktop
        col1, col2 = st.columns(2)
        
        with col1:
            st.markdown("### American League")
            display_league_standings('american_league', playoff_data)
        
        with col2:
            st.markdown("### National League")
            display_league_standings('national_league', playoff_data)

def display_league_standings(league, playoff_data):
    """Display standings for one league, ordered by division strength"""
    division_rankings = playoff_data['division_rankings'][league]
    wildcard_allocation = playoff_data['wildcard_allocation']
    
    # Get playoff teams for status lookup
    traditional_teams = playoff_data['traditional_playoffs'][league]['all_teams']
    reimagined_teams = playoff_data['reimagined_playoffs'][league]['all_teams']
    
    # Create sets for easy lookup
    traditional_set = set(team['team_id'] for team in traditional_teams)
    reimagined_set = set(team['team_id'] for team in reimagined_teams)
    
    # Check if we have full team records or need to use fallback
    if 'team_records' in playoff_data:
        all_team_records = playoff_data['team_records']
        # Filter teams by league
        league_teams = [t for t in all_team_records if t['league'].lower() == league.lower()]
    else:
        # Fallback: use only playoff teams (cache issue)
        league_teams = traditional_teams + reimagined_teams
        # Remove duplicates
        seen_teams = set()
        unique_teams = []
        for team in league_teams:
            if team['team_id'] not in seen_teams:
                seen_teams.add(team['team_id'])
                unique_teams.append(team)
        league_teams = unique_teams
        
        st.warning("⚠️ Showing playoff teams only due to cached data. Click 'Refresh Data' in sidebar for complete division standings with all teams.")
    
    # Display divisions ordered by non-divisional win percentage (best to worst)
    for div_id, div_info in division_rankings:
        allocation = wildcard_allocation[div_id]
        division_name = div_info['name'].replace('American League ', '').replace('National League ', '')
        non_div_record = allocation['record']
        
        st.markdown(f"#### {division_name} ({non_div_record})")
        
        # Get all teams in this division
        div_teams = []
        for team in league_teams:
            if team.get('division_id') == div_id:
                # Determine playoff status
                old_format = "✓ Old" if team['team_id'] in traditional_set else ""
                new_format = "✓ New" if team['team_id'] in reimagined_set else ""
                playoff_status = f"{old_format} {new_format}".strip()
                
                # Safely format win percentage
                try:
                    win_pct_formatted = f"{float(team['win_pct']):.3f}"
                except (ValueError, TypeError, KeyError):
                    win_pct_formatted = "N/A"
                
                div_teams.append({
                    'Team': team['team_name'],
                    'Record': f"{team['wins']}-{team['losses']}",
                    'Win %': win_pct_formatted,
                    'Playoff Status': playoff_status if playoff_status else "—"
                })
        
        if div_teams:
            # Sort by win percentage (best to worst), handle N/A values
            div_teams.sort(key=lambda x: float(x['Win %']) if x['Win %'] != 'N/A' else 0.0, reverse=True)
            df = pd.DataFrame(div_teams)
            st.dataframe(df, use_container_width=True, hide_index=True)
        else:
            st.markdown("*No teams found in division*")
        
        st.markdown("---")

def main():
    # Title and Concept at the top
    st.markdown('<h1 class="main-header">⚾ Playoffs Reimagined</h1>', unsafe_allow_html=True)
    
    st.markdown("""
    ## Concept
    
    This system reimagines MLB playoffs by **rewarding the strongest divisions** with more wild card spots.
    
    **Traditional System:** Each league gets 3 wild card spots regardless of division strength.
    
    **Reimagined System:** Wild card spots are allocated based on division performance against non-division opponents:
    - **Best division:** 2 wild card spots
    - **Second best:** 1 wild card spot  
    - **Weakest division:** 0 wild card spots
    
    This ensures the most competitive divisions are properly represented in the playoffs.
    """)
    
    # Sidebar controls with enhanced UX
    with st.sidebar:
        st.header("Settings")
        
        # Add help text for season selection
        st.markdown("**Select a season to analyze:**")
        season = st.selectbox(
            "Season", 
            [2025, 2024, 2023, 2022], 
            index=0,
            help="Choose which MLB season to analyze with the reimagined playoff format"
        )
        
        # Enhanced refresh button with better UX
        if st.button(
            "🔄 Refresh Data", 
            help="Clear cache and reload fresh data from MLB API",
            use_container_width=True
        ):
            with st.spinner("Clearing cache..."):
                st.cache_data.clear()
                st.success("Cache cleared! Data will reload automatically.")
                st.rerun()
        
        # Add accessibility toggle
        high_contrast = st.checkbox(
            "🎯 High Contrast Mode", 
            help="Enable high contrast colors for better accessibility"
        )
        
        if high_contrast:
            st.markdown("""
            <style>
            .main-header, .team-card, .division-strength {
                filter: contrast(150%);
            }
            </style>
            """, unsafe_allow_html=True)
    
    # Enhanced loading with progress indication
    loading_container = st.container()
    with loading_container:
        with st.spinner(f"🔄 Loading {season} MLB playoff data..."):
            # Show loading skeleton
            progress_bar = st.progress(0)
            status_text = st.empty()
            
            try:
                status_text.text("Fetching team standings...")
                progress_bar.progress(25)
                
                playoff_data = load_playoff_data(season)
                
                status_text.text("Calculating division strength...")
                progress_bar.progress(50)
                
                status_text.text("Generating playoff brackets...")
                progress_bar.progress(75)
                
                status_text.text("Finalizing display...")
                progress_bar.progress(100)
                
                # Clear loading indicators
                progress_bar.empty()
                status_text.empty()
                
            except Exception as e:
                st.error(f"❌ Error loading data: {str(e)}")
                st.info("💡 Try refreshing the data or selecting a different season.")
                return
    
    # Display brackets first - Wild Card and Division Series only
    st.markdown("## Playoff Brackets")
    st.markdown("*Showing Wild Card and Division Series rounds only*")
    
    # Create bracket matchups with error handling
    try:
        algorithm = PlayoffAlgorithm()
        traditional_brackets = algorithm.create_bracket_matchups(playoff_data['traditional_playoffs'])
        reimagined_brackets = algorithm.create_bracket_matchups(playoff_data['reimagined_playoffs'])
        
        # Display fixed two-round brackets with all teams visible
        display_fixed_two_round_brackets(traditional_brackets, reimagined_brackets, playoff_data['season'])
        
    except Exception as e:
        st.error(f"❌ Error generating brackets: {str(e)}")
        st.info("💡 Please try refreshing the data.")
        return
    
    # Display division strength analysis after brackets with enhanced interactivity
    st.markdown("---")
    display_division_strength_analysis(
        playoff_data['division_rankings'], 
        playoff_data['wildcard_allocation']
    )
    
    # Add explanatory tooltips and help section
    with st.expander("💡 How Division Strength is Calculated", expanded=False):
        st.markdown("""
        **Division Strength Methodology:**
        
        1. **Non-Divisional Record**: Each division's combined wins and losses against teams outside their division
        2. **Win Percentage**: (Non-divisional wins) ÷ (Total non-divisional games)
        3. **Wild Card Allocation**: 
           - **Best division** (highest win %): 🏆 2 wild card spots
           - **Second best**: 🥈 1 wild card spot
           - **Weakest division** (lowest win %): ❌ 0 wild card spots
        
        This ensures stronger divisions get more representation in the playoffs, 
        rewarding overall competitive balance rather than just individual team performance.
        """)
    
    # Show comparison with enhanced formatting
    if playoff_data['comparison']:
        st.markdown("---")
        display_format_comparison(playoff_data['comparison'])
        
    
    # Add detailed standings with enhanced interactivity
    st.markdown("---")
    display_detailed_standings(playoff_data)
    
    # Add footer with additional information
    st.markdown("---")
    with st.expander("ℹ️ About This Analysis", expanded=False):
        col1, col2 = st.columns(2)
        
        with col1:
            st.markdown("""
            **Data Source**: MLB Stats API
            
            **Last Updated**: Real-time data from current season
            
            **Methodology**: 
            - Division strength based on non-divisional win percentage
            - Wild card allocation: 2-1-0 system
            - Traditional format maintains 3 wild cards per league
            """)
        
        with col2:
            st.markdown("""
            **Key Features**:
            - 📱 Mobile-responsive design
            - 🎯 High contrast accessibility mode
            - 🔄 Real-time data refresh
            - 📊 Interactive comparisons
            
            **Questions or Feedback?** 
            This tool demonstrates how playoff formats could reward division strength.
            """)

if __name__ == "__main__":
    main()