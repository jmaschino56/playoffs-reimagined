import streamlit as st

def display_fixed_two_round_brackets(traditional_brackets, reimagined_brackets, season=2024):
    """Display clean two-round brackets without HTML component issues"""
    
    # Enhanced CSS with mobile responsiveness and accessibility
    st.markdown("""
    <style>
    .bracket-header {
        text-align: center;
        background: linear-gradient(135deg, #041E42 0%, #1F4788 100%);
        color: white;
        padding: 20px;
        border-radius: 15px;
        margin: 20px 0;
        box-shadow: 0 4px 15px rgba(4, 30, 66, 0.3);
    }
    .postseason-title {
        font-size: 32px;
        font-weight: 900;
        letter-spacing: 2px;
        margin-bottom: 5px;
    }
    .season-year {
        font-size: 18px;
        color: #D4AF37;
        font-weight: bold;
    }
    .round-container {
        border: 3px solid #041E42;
        border-radius: 15px;
        padding: 20px;
        margin: 10px;
        background: linear-gradient(135deg, #f8f9fa 0%, #ffffff 100%);
        box-shadow: 0 4px 12px rgba(0,0,0,0.1);
        transition: transform 0.2s ease;
    }
    .round-container:hover {
        transform: translateY(-2px);
        box-shadow: 0 6px 20px rgba(0,0,0,0.15);
    }
    .round-title {
        text-align: center;
        font-size: 16px;
        font-weight: bold;
        color: #041E42;
        margin-bottom: 20px;
        background: #D4AF37;
        padding: 8px;
        border-radius: 20px;
        box-shadow: 0 2px 4px rgba(0,0,0,0.1);
    }
    .team-logo-circle {
        width: 80px;
        height: 80px;
        border-radius: 50%;
        border: 4px solid;
        background: white;
        display: flex;
        align-items: center;
        justify-content: center;
        margin: 10px auto;
        box-shadow: 0 4px 10px rgba(0,0,0,0.2);
        transition: transform 0.2s ease, box-shadow 0.2s ease;
    }
    .team-logo-circle:hover {
        transform: scale(1.05);
        box-shadow: 0 6px 15px rgba(0,0,0,0.3);
    }
    .al-border { border-color: #C41E3A !important; }
    .nl-border { border-color: #1F4788 !important; }
    .team-details {
        text-align: center;
        margin-top: 8px;
    }
    .team-name-text {
        font-size: 12px;
        font-weight: bold;
        color: #041E42;
        margin-bottom: 3px;
    }
    .team-record-text {
        font-size: 10px;
        color: #666;
    }
    .matchup-box {
        border: 2px solid #e9ecef;
        border-radius: 10px;
        padding: 15px;
        margin: 10px 0;
        background: white;
        transition: border-color 0.2s ease;
    }
    .matchup-box:hover {
        border-color: #D4AF37;
    }
    
    /* Mobile responsiveness for brackets */
    @media (max-width: 768px) {
        .bracket-header {
            padding: 15px;
            margin: 10px 0;
        }
        .postseason-title {
            font-size: 24px;
            letter-spacing: 1px;
        }
        .season-year {
            font-size: 16px;
        }
        .round-container {
            padding: 15px;
            margin: 5px;
        }
        .team-logo-circle {
            width: 60px;
            height: 60px;
        }
        .team-name-text {
            font-size: 11px;
        }
        .team-record-text {
            font-size: 9px;
        }
        .matchup-box {
            padding: 10px;
        }
    }
    
    @media (max-width: 480px) {
        .bracket-header {
            padding: 10px;
        }
        .postseason-title {
            font-size: 20px;
        }
        .season-year {
            font-size: 14px;
        }
        .round-container {
            padding: 10px;
        }
        .team-logo-circle {
            width: 50px;
            height: 50px;
        }
        .team-name-text {
            font-size: 10px;
        }
        .team-record-text {
            font-size: 8px;
        }
    }
    
    /* Accessibility improvements */
    .team-logo-circle:focus {
        outline: 3px solid #D4AF37;
        outline-offset: 2px;
    }
    .matchup-box:focus-within {
        border-color: #041E42;
        box-shadow: 0 0 0 2px rgba(4, 30, 66, 0.2);
    }
    </style>
    """, unsafe_allow_html=True)
    
    # Header
    st.markdown(f"""
    <div class="bracket-header">
        <div class="postseason-title">POSTSEASON</div>
        <div class="season-year">{season}</div>
    </div>
    """, unsafe_allow_html=True)
    
    # Add mobile toggle for bracket display
    mobile_brackets = st.checkbox(
        "📱 Stack brackets vertically (mobile-friendly)",
        help="Stack Traditional and Reimagined brackets vertically for better mobile viewing"
    )
    
    # Display both formats
    if mobile_brackets:
        # Stack vertically for mobile
        st.markdown("## Traditional Format")
        # AL and NL for Traditional
        display_league_bracket(traditional_brackets['american_league'], "American League", "al")
        display_league_bracket(traditional_brackets['national_league'], "National League", "nl")
        
        st.markdown("---")
        
        st.markdown("## Reimagined Format")
        # AL and NL for Reimagined
        display_league_bracket(reimagined_brackets['american_league'], "American League", "al")
        display_league_bracket(reimagined_brackets['national_league'], "National League", "nl")
    else:
        # Side by side for desktop
        col1, col2 = st.columns(2)
    
        with col1:
            st.markdown("## Traditional Format")
            # AL and NL for Traditional
            display_league_bracket(traditional_brackets['american_league'], "American League", "al")
            display_league_bracket(traditional_brackets['national_league'], "National League", "nl")
        
        with col2:
            st.markdown("## Reimagined Format")
            # AL and NL for Reimagined
            display_league_bracket(reimagined_brackets['american_league'], "American League", "al")
            display_league_bracket(reimagined_brackets['national_league'], "National League", "nl")

def display_league_bracket(league_bracket, league_name, league_type):
    """Display bracket for one league using native Streamlit components with enhanced UX"""
    
    header_color = "#C41E3A" if league_type == "al" else "#1F4788"
    league_full = "American League" if league_type == "al" else "National League"
    
    # League header with container styling and accessibility
    st.markdown(f"""
    <div class="round-container"
         style="border: 3px solid #041E42; border-radius: 15px; padding: 20px; margin: 10px; background: linear-gradient(135deg, #f8f9fa 0%, #ffffff 100%);"
         role="region"
         aria-label="{league_full} playoff bracket">
        <div style="text-align: center; font-size: 18px; font-weight: bold; color: {header_color}; margin-bottom: 20px;">
            {league_name.upper()}
            <span class="sr-only">playoff bracket</span>
        </div>
    """, unsafe_allow_html=True)
    
    # Wild Card Round header
    st.markdown("""
    <div style="text-align: center; font-size: 16px; font-weight: bold; color: #041E42; margin-bottom: 20px; background: #D4AF37; padding: 8px; border-radius: 20px;">
        WILD CARD ROUND
    </div>
    """, unsafe_allow_html=True)
    
    # Wild Card matchups using native Streamlit
    for i, matchup in enumerate(league_bracket['wild_card_round']):
        st.markdown(f"""
        <div style="border: 2px solid #e9ecef; border-radius: 10px; padding: 15px; margin: 10px 0; background: white;">
            <div style="text-align: center; font-size: 12px; font-weight: bold; color: #041E42; margin-bottom: 15px;">Series {i+1}</div>
        </div>
        """, unsafe_allow_html=True)
        
        # Use native Streamlit columns for teams
        col1, col2, col3 = st.columns([2, 1, 2])
        
        with col1:
            display_team_with_logo(matchup['higher_seed'], league_type)
        
        with col2:
            st.markdown("""
            <div style="text-align: center; font-size: 16px; font-weight: bold; color: #041E42; margin-top: 30px;">
                VS
            </div>
            """, unsafe_allow_html=True)
        
        with col3:
            display_team_with_logo(matchup['lower_seed'], league_type)
    
    # Division Series header
    st.markdown("""
    <div style="text-align: center; font-size: 16px; font-weight: bold; color: #041E42; margin: 20px 0; background: #D4AF37; padding: 8px; border-radius: 20px;">
        DIVISION SERIES
    </div>
    """, unsafe_allow_html=True)
    
    # Division Series teams side by side using native Streamlit
    st.markdown("""
    <div style="border: 2px solid #e9ecef; border-radius: 10px; padding: 15px; margin: 10px 0; background: white;">
        <div style="text-align: center; font-size: 12px; font-weight: bold; color: #041E42; margin-bottom: 15px;">Division Series Seeds</div>
    </div>
    """, unsafe_allow_html=True)
    
    # Create two columns for side-by-side display
    col1, col2 = st.columns(2)
    
    for i, team in enumerate(league_bracket['byes']):
        seed_num = i + 1
        current_col = col1 if i == 0 else col2
        
        with current_col:
            st.markdown(f"""
            <div style="text-align: center; font-size: 12px; font-weight: bold; color: #041E42; margin-bottom: 10px;">#{seed_num} Seed</div>
            """, unsafe_allow_html=True)
            display_team_with_logo(team, league_type)
            # Determine which series this seed awaits
            awaits_text = "Awaits Winner of Series 2" if seed_num == 1 else "Awaits Winner of Series 1"
            st.markdown(f"""
            <div style="text-align: center; font-size: 10px; color: #D4AF37; font-weight: bold; margin-top: 8px;">
                {awaits_text}
            </div>
            """, unsafe_allow_html=True)
    
    st.markdown("</div>", unsafe_allow_html=True)

def display_team_with_logo(team, league_type):
    """Display team with logo using native Streamlit components with enhanced accessibility"""
    team_name = team['team_name']
    team_id = team['team_id']
    wins = team['wins']
    losses = team['losses']
    
    # Calculate win percentage for color coding
    total_games = wins + losses
    win_pct = wins / total_games if total_games > 0 else 0
    
    border_color = "#C41E3A" if league_type == "al" else "#1F4788"
    logo_url = f"https://www.mlbstatic.com/team-logos/{team_id}.svg"
    
    # Color code based on record
    record_color = "#28a745" if win_pct >= 0.600 else "#dc3545" if win_pct <= 0.400 else "#6c757d"
    
    # Team circle with logo and enhanced accessibility
    st.markdown(f"""
    <div style="text-align: center;" 
         role="article" 
         aria-label="Team {team_name} with record {wins} wins and {losses} losses">
        <div class="team-logo-circle {league_type}-border"
             style="width: 80px; height: 80px; border-radius: 50%; border: 4px solid {border_color}; background: white; display: flex; align-items: center; justify-content: center; margin: 10px auto; box-shadow: 0 4px 10px rgba(0,0,0,0.2);"
             tabindex="0"
             title="{team_name} logo">
            <img src="{logo_url}" 
                 alt="{team_name} team logo" 
                 style="width: 50px; height: 50px; object-fit: contain;" 
                 onerror="this.style.display='none'; this.nextElementSibling.style.display='block';">
            <span style="display: none; font-size: 24px; color: {border_color};">⚾</span>        </div>
        <div class="team-details" style="margin-top: 8px;">
            <div class="team-name-text" 
                 style="font-size: 12px; font-weight: bold; color: #041E42; margin-bottom: 3px;">
                {team_name}
            </div>
            <div class="team-record-text" 
                 style="font-size: 10px; color: {record_color}; font-weight: 600;"
                 title="Win percentage: {win_pct:.3f}">
                ({wins}-{losses})
            </div>
        </div>
    </div>
    """, unsafe_allow_html=True)