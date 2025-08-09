# MLB Playoffs Reimagined

A system that reimagines MLB playoff qualification by rewarding the strongest divisions with more wild card spots.

## Concept

**Problem:** Current wild card system gives each league 3 spots regardless of division strength. Weak divisions get the same wild card representation as strong divisions.

**Solution:** Allocate wild card spots based on division performance against non-division opponents:
- **Best division:** 2 wild card spots
- **Second best:** 1 wild card spot  
- **Weakest division:** 0 wild card spots

## Key Results (2024 Season)

### Division Strength Rankings

**American League:**
1. **AL East** (180-140, .562 vs non-division) → 2 wild card spots
2. **AL Central** (159-160, .498 vs non-division) → 1 wild card spot
3. **AL West** (140-179, .439 vs non-division) → 0 wild card spots

**National League:**
1. **NL West** (167-153, .522 vs non-division) → 2 wild card spots
2. **NL Central** (158-162, .494 vs non-division) → 1 wild card spot
3. **NL East** (155-165, .484 vs non-division) → 0 wild card spots

### Playoff Changes

**American League:**
- **Added:** Boston Red Sox (81-81) - rewards strong AL East
- **Removed:** Detroit Tigers (86-76) - penalizes weak AL West

**National League:**
- **Added:** Arizona Diamondbacks (89-73), Chicago Cubs (83-79) - rewards strong NL West/Central
- **Removed:** Atlanta Braves (89-73), New York Mets (89-73) - penalizes weak NL East

## Project Structure

### Core Files
- `streamlit_app.py` - Interactive web app with enhanced UI and bracket visualization
- `fixed_bracket.py` - Streamlit bracket display components with mobile responsiveness
- `playoff_algorithm.py` - Core algorithm for reimagined playoffs
- `mlb_data.py` - Data collection from MLB Stats API

### Configuration & Documentation  
- `requirements.txt` - Python dependencies
- `README.md` - Project documentation
- `CLAUDE.md` - Development guidelines and project context
- `swagger-docs.json` - MLB API documentation

### Testing
- `test_app.py` - Command line test script

## Usage

### Run Interactive App
```bash
pip install -r requirements.txt
streamlit run streamlit_app.py
```

**Features:**
- 📱 Mobile-responsive design with vertical bracket stacking
- 🎯 High contrast accessibility mode
- 🔄 Real-time data refresh with progress indicators
- 📊 Interactive division strength analysis
- ⚾ Team logos with fallback handling
- 💡 Expandable help sections and tooltips

### Run Test Script
```bash
python test_app.py
```

## How It Works

1. **Fetch Data:** Gets current standings from MLB Stats API
2. **Calculate Division Strength:** Analyzes each team's record vs non-division opponents
3. **Rank Divisions:** Sorts divisions by collective non-division win percentage
4. **Allocate Wild Cards:** Awards spots based on division ranking (2-1-0 system)
5. **Generate Brackets:** Creates playoff matchups with top 2 seeds getting byes

The system ensures that strong divisions like the 2024 AL East (.562 vs non-division) get proper playoff representation while weak divisions like the AL West (.439 vs non-division) don't get undeserved spots.