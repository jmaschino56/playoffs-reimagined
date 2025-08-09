# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

This is an MLB playoff system analyzer that reimagines playoff qualification by rewarding stronger divisions with more wild card spots. The system allocates wild cards based on division performance against non-division opponents rather than giving each league a fixed 3 spots.

**Core Algorithm:** Best division gets 2 wild card spots, second-best gets 1, weakest gets 0.

## Standard Workflow

1. First think through the problem, read the codebase for relevant files, and write a plan using TodoWrite tool
2. The plan should have a list of todo items that you can check off as you complete them
3. Before you begin working, check in with me and I will verify the plan
4. Then, begin working on the todo items, marking them as complete as you go
5. Please every step of the way just give me a high level explanation of what changes you made
6. Make every task and code change you do as simple as possible. We want to avoid making any massive or complex changes. Every change should impact as little code as possible. Everything is about simplicity
7. Finally, add a review section to the TodoWrite with a summary of the changes you made and any other relevant information

## Development Commands

### Run the Interactive Web App
```bash
pip install -r requirements.txt
streamlit run streamlit_app.py
```

### Run Command Line Test
```bash
python test_app.py
```

### Check Data Loading
```bash
python -c "from mlb_data import MLBDataCollector; collector = MLBDataCollector(); print('Data loaded successfully')"
```

## Architecture Overview

### Core Components

**Data Layer (`mlb_data.py`):**
- `MLBDataCollector` class handles all MLB Stats API interactions
- Fetches standings data from `https://statsapi.mlb.com/api/v1/standings`
- Calculates division strength based on non-division win percentage
- Returns structured team records with playoff-relevant metadata

**Algorithm Layer (`playoff_algorithm.py`):**
- `PlayoffAlgorithm` orchestrates the reimagined playoff generation
- Compares traditional vs reimagined playoff formats
- Generates bracket matchups with bye system (top 2 seeds)
- Creates comprehensive comparison data

**Presentation Layer (`streamlit_app.py`):**
- Interactive web interface with season selector (2025, 2024, 2023, 2022)
- Side-by-side bracket display (Traditional vs Reimagined)
- Division strength analysis tables without bar charts
- Complete standings showing all 30 teams organized by division
- Cache management with "Refresh Data" button

### Data Flow Architecture

1. **API Data Ingestion**: MLB Stats API → `MLBDataCollector.get_standings()`
2. **Division Analysis**: Raw standings → `calculate_division_strength()` → division rankings
3. **Wild Card Allocation**: Division rankings → `allocate_wildcard_spots()` → 2-1-0 distribution
4. **Playoff Generation**: Team records + allocations → traditional/reimagined playoff teams
5. **Bracket Creation**: Playoff teams → `create_bracket_matchups()` → visual brackets
6. **UI Rendering**: All data → Streamlit components → interactive web app

### Key Data Structures

**Team Record Format:**
```python
{
    'team_id': int,
    'team_name': str, 
    'league': 'american_league'|'national_league',
    'division_id': int,  # 200-205 for AL/NL East/Central/West
    'wins': int,
    'losses': int,
    'win_pct': str,  # API returns string, convert to float for calculations
    'is_division_leader': bool
}
```

**Division Strength Format:**
```python
{
    division_id: {
        'name': str,
        'league': str, 
        'non_division_wins': int,
        'non_division_losses': int,
        'win_percentage': float
    }
}
```

### Critical Implementation Details

**League Filtering**: Teams have `league` as 'american_league'/'national_league' (underscores), filter with exact match: `t['league'].lower() == league.lower()`

**Win Percentage Handling**: API returns string values, always convert with `float(team['win_pct'])` and handle conversion errors gracefully

**Division ID Mapping**: 
- AL: 200 (West), 201 (East), 202 (Central)  
- NL: 203 (West), 204 (East), 205 (Central)

**Caching Strategy**: `@st.cache_data` on data loading functions, "Refresh Data" button clears cache for updated standings

## Architecture decisions (consider implications)

### Use Git Tools:
- Before modifying files (understand history)
- When tests fail (check recent changes)
- Finding related code (git grep)
- Understanding features (follow evolution)
- Checking workflows (CI/CD issues)

## The Ten Universal Commandments

1. Thou shalt ALWAYS use MCP tools before coding
    - Refer to claude_md_mcp_config.md for MCP tools
2. Thou shalt NEVER assume; always question
3. Thou shalt write code that's clear and obvious
4. Thou shalt be BRUTALLY HONEST in assessments
5. Thou shalt PRESERVE CONTEXT, not delete it
6. Thou shalt make atomic, descriptive commits
7. Thou shalt document the WHY, not just the WHAT
8. Thou shalt test before declaring done
9. Thou shalt handle errors explicitly
10. Thou shalt treat user data as sacred

## Final Reminders

- Codebase > Documentation > Training data (in order of truth)
- Research current docs, don't trust outdated knowledge
- Ask questions early and often
- Use slash commands for consistent workflows
- Derive documentation on-demand
- Extended thinking for complex problems
- Visual inputs for UI/UX debugging
- Test locally before pushing
- Think simple: clear, obvious, no bullshit

---

**Remember: Write code as if the person maintaining it is a junior developer. Make it that clear.**