# Netflix Viewing History Analyzer

This Python script parses Netflix viewing history CSV files and generates visualizations and reports.

## Usage

Run the script:

```bash
python netflix_analyzer.py
```

## Output

The script will create a subdirectory for each profile in the `output/` directory containing:

### Visualizations (PNG charts)

Enhanced charts with value labels on bars and video names on line chart points:

- Show episodes by month (with shows annotated at each point), split by year
- Movies by month (with movies annotated at each point), split by year
- Top 20 shows by episodes watched
- Top 20 dates by videos watched
- Average videos per week (quarterly)
- Videos by day of week (quarterly)
- ...

For example:

![Top 20 Dates by Videos Watched](example_top_20_dates.png)

![Videos by Day of Week (Quarterly 2024)](example_videos_by_day_quarterly_2024.png)

### Data files

- **HTML report**: `<profile>_netflix_viewing_history.htm` with embedded charts
- **JSON file**: Intermediate processed data with all extracted and transformed fields
- **YAML files**: `<profile>_movies.yml` and `<profile>_shows.yml` with alphabetical lists of all content watched

## Setup

1. Install required dependencies:

   ```bash
   pip install -r requirements.txt
   ```

2. Place your Netflix viewing history CSV files in the `input/` directory. The files should be named in the format:

   ```bash
   NetflixViewingHistory-<profile>-<additional info>.csv
   ```

   On Windows, they can be found in the **Netflix app > Manage Profiles > (Select profile) > Viewing activity > Download all**

3. Optionally, place ICS calendar files in the `input/` directory to automatically detect vacation periods.

4. Optionally, update the `shows.yml` file in the root directory listing shows that don't follow the usual title format, and cannot be automatically recognized as shows.

### Shows configuration

For shows that don't follow the standard format (fewer colons in title), update the `shows.yml` file. For example:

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

### File structure

```bash
├── input/                         # Place files here
|   ├── *.csv                      # Downloaded CSVs with Netflix viewing activity
|   ├── *.ics                      # Calendar files for vacation periods (optional)
├── output/                        # Generated reports and charts
│   ├── profile1/
│   │   ├── *.json                 # Processed data
│   │   ├── *.png                  # Enhanced visualizations (including yearly monthly charts)
│   │   ├── profile1_movies.yml    # Movies list
│   │   ├── profile1_shows.yml     # Shows list
│   │   └── profile1_netflix_viewing_history.htm  # Rich HTML report
│   ├── profile2/
│   │   └── ...
├── shows.yml                      # Special shows configuration (optional)
├── netflix_analyzer.py            # Main script
├── requirements.txt               # Python dependencies
├── specs.txt                      # Instructions for AI coding agents
├── chat.log                       # Requests to apply instructions
└── README.md                      # This file
```
