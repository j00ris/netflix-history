#!/usr/bin/env python3
"""
Netflix Viewing History Analyzer

This script processes Netflix viewing history CSV files from the input directory,
extracts viewing data, transforms it, and generates various visualizations.
"""

import os
import csv
import json
import re
from datetime import datetime
from collections import defaultdict, Counter
import matplotlib.pyplot as plt
import yaml
import calendar


def load_special_shows():
    """Load the list of shows that don't follow the usual format."""
    special_shows = []
    if os.path.exists('shows.yml'):
        with open('shows.yml', 'r', encoding='utf-8') as f:
            data = yaml.safe_load(f)
            if isinstance(data, list):
                special_shows = data
    return special_shows


def extract_profile_from_filename(filename):
    """Extract profile name from Netflix CSV filename."""
    # Pattern: NetflixViewingHistory-<profile>-<...>.csv
    parts = filename.split('-')
    if len(parts) >= 2 and parts[0] == 'NetflixViewingHistory':
        return parts[1]
    return None


def parse_title(title, special_shows=None):
    """Parse title into video_type, video_name, show_season, show_episode."""
    if special_shows is None:
        special_shows = []
    
    # Check if this title starts with any of the special shows
    for special_show in special_shows:
        if title.startswith(special_show):
            # For special shows, use show name as season name as well
            episode_part = title[len(special_show):].strip()
            if episode_part.startswith(':'):
                episode_part = episode_part[1:].strip()
            
            return {
                'video_type': 'show',
                'video_name': special_show,
                'show_season': special_show,
                'show_episode': episode_part if episode_part else None
            }
    
    # Split on first ':' and last ':' to identify show vs movie
    colons = [i for i, char in enumerate(title) if char == ':']
    
    if len(colons) < 2:
        # This is likely a movie (no season/episode info)
        return {
            'video_type': 'movie',
            'video_name': title.strip(),
            'show_season': None,
            'show_episode': None
        }
    
    # This is likely a show with season and episode info
    first_colon = colons[0]
    last_colon = colons[-1]
    
    video_name = title[:first_colon].strip()
    season_part = title[first_colon + 1:last_colon].strip()
    episode_part = title[last_colon + 1:].strip()
    
    # Extract season information
    season_match = re.search(r'Season (\d+)', season_part, re.IGNORECASE)
    show_season = season_match.group(1) if season_match else season_part
    
    return {
        'video_type': 'show',
        'video_name': video_name,
        'show_season': show_season,
        'show_episode': episode_part
    }


def parse_date(date_str):
    """Parse date from MM/DD/YY format to YYYY-MM-DD and extract components."""
    try:
        # Handle MM/DD/YY format
        dt = datetime.strptime(date_str, '%m/%d/%y')
        
        # Convert 2-digit year to 4-digit year (assuming 20xx for years 00-99)
        if dt.year < 2000:
            dt = dt.replace(year=dt.year + 2000)
        
        return {
            'start_date': dt.strftime('%Y-%m-%d'),
            'year': dt.year,
            'month': dt.month,
            'day': dt.day,
            'day_of_week': dt.strftime('%A')
        }
    except ValueError:
        print(f"Warning: Could not parse date '{date_str}'")
        return {
            'start_date': date_str,
            'year': None,
            'month': None,
            'day': None,
            'day_of_week': None
        }


def get_quarter(month):
    """Get quarter from month number."""
    if month in [1, 2, 3]:
        return 'Q1'
    elif month in [4, 5, 6]:
        return 'Q2'
    elif month in [7, 8, 9]:
        return 'Q3'
    elif month in [10, 11, 12]:
        return 'Q4'
    return None


def generate_html_report(profile, profile_dir):
    """Generate an HTML report for a specific profile."""
    report_path = os.path.join(profile_dir, f'{profile}_netflix_viewing_history.htm')
    
    # List all PNG files for this profile
    png_files = []
    yml_files = []
    
    for filename in os.listdir(profile_dir):
        if filename.endswith('.png'):
            png_files.append(filename)
        elif filename.endswith('.yml') and filename != f'{profile}_netflix_viewing_history.htm':
            yml_files.append(filename)
    
    png_files.sort()
    yml_files.sort()
    
    with open(report_path, 'w', encoding='utf-8') as f:
        f.write(f"""<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{profile} - Netflix Viewing History</title>
    <style>
        body {{
            font-family: Arial, sans-serif;
            max-width: 1200px;
            margin: 0 auto;
            padding: 20px;
            background-color: #f5f5f5;
        }}
        .container {{
            background-color: white;
            padding: 30px;
            border-radius: 8px;
            box-shadow: 0 2px 10px rgba(0,0,0,0.1);
        }}
        h1 {{
            color: #e50914;
            border-bottom: 3px solid #e50914;
            padding-bottom: 10px;
        }}
        h2 {{
            color: #333;
            margin-top: 40px;
            margin-bottom: 20px;
        }}
        .charts-grid {{
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(400px, 1fr));
            gap: 20px;
            margin-bottom: 40px;
        }}
        .chart-item {{
            border: 1px solid #ddd;
            border-radius: 8px;
            overflow: hidden;
            background: white;
        }}
        .chart-item img {{
            width: 100%;
            height: auto;
            display: block;
        }}
        .chart-title {{
            padding: 10px;
            background-color: #f8f9fa;
            font-weight: bold;
            font-size: 14px;
        }}
        .video-lists {{
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(300px, 1fr));
            gap: 20px;
        }}
        .list-item {{
            border: 1px solid #ddd;
            border-radius: 8px;
            padding: 15px;
            background: white;
        }}
        .list-title {{
            font-weight: bold;
            margin-bottom: 10px;
            color: #e50914;
        }}
        .file-link {{
            color: #0066cc;
            text-decoration: none;
            font-family: monospace;
            font-size: 12px;
        }}
        .file-link:hover {{
            text-decoration: underline;
        }}
    </style>
</head>
<body>
    <div class="container">
        <h1>{profile} - Netflix Viewing History Report</h1>
""")
        
        # Charts section
        if png_files:
            f.write("        <h2>Charts</h2>\n")
            f.write("        <div class=\"charts-grid\">\n")
            for png_file in png_files:
                # Extract description from filename
                description = png_file.replace(f'{profile}_', '').replace('.png', '').replace('_', ' ').title()
                f.write(f"""            <div class="chart-item">
                <div class="chart-title">{description}</div>
                <img src="{png_file}" alt="{description}">
            </div>
""")
            f.write("        </div>\n")
        
        # Video Lists section
        if yml_files:
            f.write("        <h2>Video Lists</h2>\n")
            f.write("        <div class=\"video-lists\">\n")
            for yml_file in yml_files:
                description = yml_file.replace(f'{profile}_', '').replace('.yml', '').title()
                f.write(f"""            <div class="list-item">
                <div class="list-title">{description}</div>
                <a href="{yml_file}" class="file-link">{yml_file}</a>
            </div>
""")
            f.write("        </div>\n")
        
        f.write("""    </div>
</body>
</html>""")
    
    print(f"Generated HTML report: {report_path}")


def process_csv_file(csv_path, output_dir, special_shows):
    """Process a single CSV file and generate all outputs."""
    filename = os.path.basename(csv_path)
    profile = extract_profile_from_filename(filename)
    
    if not profile:
        print(f"Warning: Could not extract profile from filename '{filename}'")
        return
    
    # Create profile subdirectory
    profile_dir = os.path.join(output_dir, profile)
    if os.path.exists(profile_dir):
        print(f"Error: Directory '{profile_dir}' already exists. Exiting.")
        exit(1)
    
    os.makedirs(profile_dir, exist_ok=True)
    print(f"Processing profile: {profile}")
    
    # Read and process CSV data
    processed_data = []
    with open(csv_path, 'r', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        for row in reader:
            title_info = parse_title(row['Title'], special_shows)
            date_info = parse_date(row['Date'])
            
            processed_row = {
                'title': row['Title'],
                **title_info,
                **date_info
            }
            processed_data.append(processed_row)
    
    # Write intermediate JSON
    json_filename = filename.replace('.csv', '.json')
    json_path = os.path.join(profile_dir, json_filename)
    with open(json_path, 'w', encoding='utf-8') as f:
        json.dump(processed_data, f, indent=2, ensure_ascii=False)
    
    print(f"Written intermediate JSON: {json_path}")
    
    # Generate visualizations
    generate_visualizations(processed_data, profile, profile_dir)
    
    # Generate HTML report for this profile
    generate_html_report(profile, profile_dir)


def generate_visualizations(data, profile, output_dir):
    """Generate all required visualizations."""
    print(f"Generating visualizations for {profile}...")
    
    # Filter data by type
    shows = [item for item in data if item['video_type'] == 'show']
    movies = [item for item in data if item['video_type'] == 'movie']
    
    # 1. Number of show episodes started by show, overall top 20
    show_counts = Counter([item['video_name'] for item in shows])
    top_20_shows = show_counts.most_common(20)
    
    plt.figure(figsize=(12, 8))
    shows_names = [name for name, count in top_20_shows]
    shows_counts = [count for name, count in top_20_shows]
    bars = plt.barh(range(len(shows_names)), shows_counts)
    plt.yticks(range(len(shows_names)), shows_names)
    plt.xlabel('Number of Episodes')
    plt.title(f'{profile} - Top 20 Shows by Episodes Watched')
    
    # Add value labels on bars
    for i, (bar, count) in enumerate(zip(bars, shows_counts)):
        plt.text(bar.get_width() + 0.3, bar.get_y() + bar.get_height()/2, 
                str(count), ha='left', va='center')
    
    plt.tight_layout()
    plt.gca().invert_yaxis()
    plt.savefig(os.path.join(output_dir, f'{profile}_top_20_shows_overall.png'), dpi=300, bbox_inches='tight')
    plt.close()
    
    # 2. Number of show episodes by show, separate file for each quarter
    quarters = defaultdict(lambda: defaultdict(int))
    for item in shows:
        if item['month']:
            quarter = get_quarter(item['month'])
            year = item['year']
            quarter_key = f"{year}-{quarter}"
            quarters[quarter_key][item['video_name']] += 1
    
    for quarter_key, quarter_shows in quarters.items():
        top_shows_quarter = sorted(quarter_shows.items(), key=lambda x: x[1], reverse=True)[:20]
        
        if top_shows_quarter:
            plt.figure(figsize=(12, 8))
            quarter_names = [name for name, count in top_shows_quarter]
            quarter_counts = [count for name, count in top_shows_quarter]
            bars = plt.barh(range(len(quarter_names)), quarter_counts)
            plt.yticks(range(len(quarter_names)), quarter_names)
            plt.xlabel('Number of Episodes')
            plt.title(f'{profile} - Top Shows by Episodes ({quarter_key})')
            
            # Add value labels on bars
            for i, (bar, count) in enumerate(zip(bars, quarter_counts)):
                plt.text(bar.get_width() + 0.3, bar.get_y() + bar.get_height()/2, 
                        str(count), ha='left', va='center')
            
            plt.tight_layout()
            plt.gca().invert_yaxis()
            plt.savefig(os.path.join(output_dir, f'{profile}_shows_by_quarter_{quarter_key}.png'), dpi=300, bbox_inches='tight')
            plt.close()
    
    # 3. Number of show episodes (any show) started by quarter
    quarterly_episodes = defaultdict(int)
    for item in shows:
        if item['month'] and item['year']:
            quarter = get_quarter(item['month'])
            quarter_key = f"{item['year']}-{quarter}"
            quarterly_episodes[quarter_key] += 1
    
    sorted_quarters = sorted(quarterly_episodes.items())
    plt.figure(figsize=(12, 6))
    quarters_list = [q for q, count in sorted_quarters]
    episodes_list = [count for q, count in sorted_quarters]
    bars = plt.bar(quarters_list, episodes_list)
    plt.xlabel('Quarter')
    plt.ylabel('Number of Episodes')
    plt.title(f'{profile} - Show Episodes by Quarter')
    
    # Add value labels on bars
    for bar, count in zip(bars, episodes_list):
        plt.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 0.5, 
                str(count), ha='center', va='bottom')
    
    plt.xticks(rotation=45)
    plt.tight_layout()
    plt.savefig(os.path.join(output_dir, f'{profile}_episodes_by_quarter.png'), dpi=300, bbox_inches='tight')
    plt.close()
    
    # 4. Number of show episodes (any show) started by month (split by year)
    monthly_episodes = defaultdict(int)
    monthly_shows = defaultdict(lambda: defaultdict(int))
    yearly_episodes = defaultdict(lambda: defaultdict(int))
    yearly_shows = defaultdict(lambda: defaultdict(lambda: defaultdict(int)))
    
    for item in shows:
        if item['month'] and item['year']:
            month_key = f"{item['year']}-{item['month']:02d}"
            monthly_episodes[month_key] += 1
            monthly_shows[month_key][item['video_name']] += 1
            
            # Group by year for separate charts
            year = item['year']
            month_num = item['month']
            yearly_episodes[year][month_num] += 1
            yearly_shows[year][month_num][item['video_name']] += 1
    
    # Create separate charts for each year
    for year in sorted(yearly_episodes.keys()):
        year_data = yearly_episodes[year]
        if not year_data:
            continue
            
        sorted_months = sorted(year_data.items())
        plt.figure(figsize=(12, 6))
        months_list = [calendar.month_name[month] for month, count in sorted_months]
        episodes_month_list = [count for month, count in sorted_months]
        plt.plot(months_list, episodes_month_list, marker='o')
        plt.xlabel('Month')
        plt.ylabel('Number of Episodes')
        plt.title(f'{profile} - Show Episodes by Month ({year})')
        
        # Add video names annotations at each point (top shows for that month)
        for i, (month, count) in enumerate(sorted_months):
            if count > 0:
                month_shows = yearly_shows[year][month]
                top_shows_month = sorted(month_shows.items(), key=lambda x: x[1], reverse=True)[:3]
                show_names = [f"{name} ({cnt})" for name, cnt in top_shows_month]
                annotation_text = "\n".join(show_names)
                plt.annotate(annotation_text, (i, count), 
                            xytext=(10, 20), textcoords='offset points',
                            fontsize=8, ha='left',
                            bbox={'boxstyle': 'round,pad=0.3', 'facecolor': 'yellow', 'alpha': 0.7})
        
        plt.xticks(rotation=45)
        plt.tight_layout()
        plt.savefig(os.path.join(output_dir, f'{profile}_episodes_by_month_{year}.png'), dpi=300, bbox_inches='tight')
        plt.close()
    
    # 5. Number of movies started by quarter
    quarterly_movies = defaultdict(int)
    for item in movies:
        if item['month'] and item['year']:
            quarter = get_quarter(item['month'])
            quarter_key = f"{item['year']}-{quarter}"
            quarterly_movies[quarter_key] += 1
    
    if quarterly_movies:
        sorted_movie_quarters = sorted(quarterly_movies.items())
        plt.figure(figsize=(12, 6))
        movie_quarters_list = [q for q, count in sorted_movie_quarters]
        movie_counts_list = [count for q, count in sorted_movie_quarters]
        bars = plt.bar(movie_quarters_list, movie_counts_list)
        plt.xlabel('Quarter')
        plt.ylabel('Number of Movies')
        plt.title(f'{profile} - Movies by Quarter')
        
        # Add value labels on bars
        for bar, count in zip(bars, movie_counts_list):
            plt.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 0.1, 
                    str(count), ha='center', va='bottom')
        
        plt.xticks(rotation=45)
        plt.tight_layout()
        plt.savefig(os.path.join(output_dir, f'{profile}_movies_by_quarter.png'), dpi=300, bbox_inches='tight')
        plt.close()
    
    # 6. Number of movies started by month (split by year)
    monthly_movies = defaultdict(int)
    monthly_movie_names = defaultdict(list)
    yearly_movies = defaultdict(lambda: defaultdict(int))
    yearly_movie_names = defaultdict(lambda: defaultdict(list))
    
    for item in movies:
        if item['month'] and item['year']:
            month_key = f"{item['year']}-{item['month']:02d}"
            monthly_movies[month_key] += 1
            monthly_movie_names[month_key].append(item['video_name'])
            
            # Group by year for separate charts
            year = item['year']
            month_num = item['month']
            yearly_movies[year][month_num] += 1
            yearly_movie_names[year][month_num].append(item['video_name'])
    
    # Create separate charts for each year
    for year in sorted(yearly_movies.keys()):
        year_data = yearly_movies[year]
        if not year_data:
            continue
            
        sorted_movie_months = sorted(year_data.items())
        plt.figure(figsize=(12, 6))
        movie_months_list = [calendar.month_name[month] for month, count in sorted_movie_months]
        movie_month_counts = [count for month, count in sorted_movie_months]
        plt.plot(movie_months_list, movie_month_counts, marker='o', color='red')
        plt.xlabel('Month')
        plt.ylabel('Number of Movies')
        plt.title(f'{profile} - Movies by Month ({year})')
        
        # Add movie names annotations at each point
        for i, (month, count) in enumerate(sorted_movie_months):
            if count > 0:
                movie_list = yearly_movie_names[year][month][:3]  # Show top 3 movies
                annotation_text = "\n".join(movie_list)
                plt.annotate(annotation_text, (i, count), 
                            xytext=(10, 20), textcoords='offset points',
                            fontsize=8, ha='left',
                            bbox={'boxstyle': 'round,pad=0.3', 'facecolor': 'lightcoral', 'alpha': 0.7})
        
        plt.xticks(rotation=45)
        plt.tight_layout()
        plt.savefig(os.path.join(output_dir, f'{profile}_movies_by_month_{year}.png'), dpi=300, bbox_inches='tight')
        plt.close()
    
    # 7. Number of videos started by date, overall top 20
    date_counts = Counter([item['start_date'] for item in data if item['start_date']])
    top_20_dates = date_counts.most_common(20)
    
    plt.figure(figsize=(12, 8))
    dates_list = [date for date, count in top_20_dates]
    date_counts_list = [count for date, count in top_20_dates]
    bars = plt.barh(range(len(dates_list)), date_counts_list)
    plt.yticks(range(len(dates_list)), dates_list)
    plt.xlabel('Number of Videos')
    plt.title(f'{profile} - Top 20 Dates by Videos Watched')
    
    # Add value labels on bars
    for i, (bar, count) in enumerate(zip(bars, date_counts_list)):
        plt.text(bar.get_width() + 0.3, bar.get_y() + bar.get_height()/2, 
                str(count), ha='left', va='center')
    
    plt.tight_layout()
    plt.gca().invert_yaxis()
    plt.savefig(os.path.join(output_dir, f'{profile}_top_20_dates.png'), dpi=300, bbox_inches='tight')
    plt.close()
    
    # 8. Number of videos started by day of week, overall
    dow_counts = Counter([item['day_of_week'] for item in data if item['day_of_week']])
    days_order = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday']
    dow_ordered = [(day, dow_counts.get(day, 0)) for day in days_order]
    
    plt.figure(figsize=(10, 6))
    days_list = [day for day, count in dow_ordered]
    dow_counts_list = [count for day, count in dow_ordered]
    bars = plt.bar(days_list, dow_counts_list)
    plt.xlabel('Day of Week')
    plt.ylabel('Number of Videos')
    plt.title(f'{profile} - Videos by Day of Week (Overall)')
    
    # Add value labels on bars
    for bar, count in zip(bars, dow_counts_list):
        plt.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 0.5, 
                str(count), ha='center', va='bottom')
    
    plt.xticks(rotation=45)
    plt.tight_layout()
    plt.savefig(os.path.join(output_dir, f'{profile}_videos_by_day_overall.png'), dpi=300, bbox_inches='tight')
    plt.close()
    
    # 9. Number of videos started by day of week, separate file for each quarter
    quarterly_dow = defaultdict(lambda: defaultdict(int))
    for item in data:
        if item['month'] and item['year'] and item['day_of_week']:
            quarter = get_quarter(item['month'])
            quarter_key = f"{item['year']}-{quarter}"
            quarterly_dow[quarter_key][item['day_of_week']] += 1
    
    for quarter_key, quarter_dow_data in quarterly_dow.items():
        dow_quarter_ordered = [(day, quarter_dow_data.get(day, 0)) for day in days_order]
        
        plt.figure(figsize=(10, 6))
        quarter_days = [day for day, count in dow_quarter_ordered]
        quarter_dow_counts = [count for day, count in dow_quarter_ordered]
        bars = plt.bar(quarter_days, quarter_dow_counts)
        plt.xlabel('Day of Week')
        plt.ylabel('Number of Videos')
        plt.title(f'{profile} - Videos by Day of Week ({quarter_key})')
        
        # Add value labels on bars
        for bar, count in zip(bars, quarter_dow_counts):
            if count > 0:
                plt.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 0.5, 
                        str(count), ha='center', va='bottom')
        
        plt.xticks(rotation=45)
        plt.tight_layout()
        plt.savefig(os.path.join(output_dir, f'{profile}_videos_by_day_{quarter_key}.png'), dpi=300, bbox_inches='tight')
        plt.close()
    
    # 10. Alphabetical lists of all videos watched
    unique_movies = sorted({item['video_name'] for item in movies})
    unique_shows = sorted({item['video_name'] for item in shows})
    
    # Create YAML files for the lists
    with open(os.path.join(output_dir, f'{profile}_movies.yml'), 'w', encoding='utf-8') as f:
        yaml.dump(unique_movies, f, default_flow_style=False, allow_unicode=True)
    
    with open(os.path.join(output_dir, f'{profile}_shows.yml'), 'w', encoding='utf-8') as f:
        yaml.dump(unique_shows, f, default_flow_style=False, allow_unicode=True)
    
    print(f"Generated all visualizations for {profile}")


def main():
    """Main function to process all CSV files in the input directory."""
    input_dir = 'input'
    output_dir = 'output'
    
    if not os.path.exists(input_dir):
        print(f"Error: Input directory '{input_dir}' does not exist.")
        exit(1)
    
    # Load special shows configuration
    special_shows = load_special_shows()
    if special_shows:
        print(f"Loaded {len(special_shows)} special shows from shows.yml")
    
    # Create output directory if it doesn't exist
    os.makedirs(output_dir, exist_ok=True)
    
    # Find all CSV files in input directory
    csv_files = [f for f in os.listdir(input_dir) if f.endswith('.csv')]
    
    if not csv_files:
        print(f"No CSV files found in '{input_dir}' directory.")
        exit(1)
    
    print(f"Found {len(csv_files)} CSV file(s) to process")
    
    # Process each CSV file
    for csv_file in csv_files:
        csv_path = os.path.join(input_dir, csv_file)
        profile = extract_profile_from_filename(csv_file)
        if profile:
            process_csv_file(csv_path, output_dir, special_shows)
    
    print("All files processed successfully!")


if __name__ == "__main__":
    main()
