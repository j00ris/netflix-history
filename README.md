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

## Usage

Run the script:
```bash
python netflix_analyzer.py
```

## Output

The script will create a subdirectory for each profile in the `output/` directory containing:

### Data Files
- **JSON file**: Intermediate processed data with all extracted and transformed fields
- **Alphabetical lists**: Text files listing all movies and shows watched

### Visualizations (PNG charts)
- Top 20 shows by episodes watched (overall)
- Top shows by episodes (separate file for each quarter)
- Show episodes by quarter
- Show episodes by month
- Movies by quarter
- Movies by month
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

## Requirements

- Python 3.6+
- matplotlib
- pandas

## File Structure

```
├── input/                          # Place Netflix CSV files here
├── output/                         # Generated reports and charts
│   ├── Profile1/
│   │   ├── *.json                 # Processed data
│   │   ├── *.png                  # Visualizations
│   │   └── *_alphabetical.txt     # Lists of content
│   └── Profile2/
│       └── ...
├── netflix_analyzer.py            # Main script
├── requirements.txt               # Python dependencies
└── README.md                      # This file
```
