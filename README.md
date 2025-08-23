# Netflix Viewing History Analyzer

This Python script analyzes Netflix viewing history CSV files and generates comprehensive visualizations and reports.

## Setup

1. Install required dependencies:
   ```bash
   pip install -r requirements.txt
   ```

2. Place your Netflix viewing history CSV files in the `input/` directory. The files should be named in the format:
   ```
   NetflixViewingHistory-<profile>-<additional-info>.csv
   ```

3. Optionally, create a `shows.yml` file in the root directory listing shows that don't follow the usual title format (fewer colons).

## Usage

Run the script:
```bash
python netflix_analyzer.py
```

## Output

The script will create a subdirectory for each profile in the `output/` directory containing:

### Data Files
- **JSON file**: Intermediate processed data with all extracted and transformed fields
- **YAML files**: `movies.yml` and `shows.yml` with alphabetical lists of all content watched
- **Markdown report**: `netflix_viewing_history.md` summarizing all generated files

### Visualizations (PNG charts)
Enhanced charts with value labels on bars and video names on line chart points:
- Top 20 shows by episodes watched (overall)
- Top shows by episodes (separate file for each quarter)  
- Show episodes by quarter
- Show episodes by month (with top shows annotated at each point)
- Movies by quarter
- Movies by month (with movie names annotated at each point)
- Top 20 dates by videos watched
- Videos by day of week (overall)
- Videos by day of week (separate file for each quarter)

## Data Transformation

The script extracts and transforms the following fields from the Netflix CSV data:

- **Profile**: Extracted from filename
- **Video Type**: Classified as 'show' or 'movie' based on title structure
- **Video Name**: Main title of the content
- **Show Season**: Season information (for shows only)
- **Show Episode**: Episode information (for shows only)
- **Date**: Converted from MM/DD/YY to YYYY-MM-DD format
- **Year/Month/Day**: Extracted date components
- **Day of Week**: Day name (Monday, Tuesday, etc.)

### Special Shows Configuration

For shows that don't follow the standard format (fewer colons in title), create a `shows.yml` file:

```yaml
- My Perfect Landing
- Odd Squad
- Power Rangers Cosmic Fury
- Sam & Cat
- Sonic Boom
- Sonic X
- The New Adventures of Lucky Luke
- Zak Storm
```

## Requirements

- Python 3.6+
- matplotlib
- pandas
- PyYAML

## File Structure

```
├── input/                          # Place Netflix CSV files here
├── output/                         # Generated reports and charts
│   ├── Profile1/
│   │   ├── *.json                 # Processed data
│   │   ├── *.png                  # Enhanced visualizations
│   │   ├── movies.yml             # Movies list
│   │   └── shows.yml              # Shows list
│   ├── Profile2/
│   │   └── ...
│   └── netflix_viewing_history.md # Comprehensive report
├── shows.yml                      # Special shows configuration (optional)
├── netflix_analyzer.py            # Main script
├── requirements.txt               # Python dependencies
└── README.md                      # This file
```

## Version 2 Enhancements

- **Special shows handling**: Reads `shows.yml` configuration for shows with non-standard formats
- **Enhanced visualizations**: Value labels on all bar charts
- **Annotated line charts**: Video names displayed at each data point
- **YAML output**: Replaced text files with structured YAML files
- **Comprehensive reporting**: Auto-generated markdown report of all outputs
