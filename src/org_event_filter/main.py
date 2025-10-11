"""
GitHub Organization Activity Tracker

Tracks developer activity across all active bcgov GitHub repositories.
Generates CSV reports of commits, pull requests, reviews, and other development
activities while filtering out bot/automation accounts.

Output: CSV file with Repository, Event Type, Actor, and Timestamp columns
Statistics: Summary of events by type, top contributors, and most active repos
"""

from datetime import datetime, timezone, timedelta
from collections import Counter
import csv
import os
import sys
import zoneinfo
from pathlib import Path
from dotenv import load_dotenv
from github import Github
from github import Auth

load_dotenv()

events_considered = [
    "PushEvent",                     # Direct code contributions
    "PullRequestEvent",              # PR creation/closure
    "PullRequestReviewEvent",        # Code reviews (approve/reject)
    "PullRequestReviewCommentEvent", # Review comments (if commenting, should be working)
]

# Bot/automation accounts to filter out (pre-compiled lowercase for performance)
BOT_PATTERNS_LOWER = [
    "[bot]",           # Most GitHub Apps (renovate[bot], dependabot[bot], etc.)
    "dependabot",      # Legacy dependabot
    "renovate",        # Renovate without [bot]
    "github-actions",  # GitHub Actions bot
    "copilot",         # GitHub Copilot
    "snyk-bot",        # Snyk security
    "codecov",         # Codecov bots
    "sonarcloud",      # SonarCloud
]

def is_bot(username):
    """Check if a username matches known bot patterns."""
    username_lower = username.lower()
    return any(pattern in username_lower for pattern in BOT_PATTERNS_LOWER)

def main():
    """
    Main function to track bcgov organization activity.
    
    Processes all active (non-archived) repositories in the bcgov organization,
    filters events within the specified lookback window, excludes bot/automation
    accounts, and generates a CSV report with summary statistics.
    
    Environment Variables:
        GH_API_KEY: GitHub Personal Access Token (required)
        OUTPUT_DIR: Output directory for CSV files (default: 'output')
        LOOKBACK_HOURS: Number of hours to look back for events (default: 168)
                       Examples: 1 (1 hour), 24 (1 day), 168 (7 days)
    
    Output:
        - CSV file: output/activity-YYYY-MM-DD.csv
        - Summary statistics printed to stderr
    """
    auth = Auth.Token(os.getenv("GH_API_KEY"))
    g = Github(auth=auth)
    
    # Set up output file
    output_dir = Path(os.getenv("OUTPUT_DIR", "output"))
    # Use Pacific timezone for filename to match CSV timestamps
    pacific_tz = zoneinfo.ZoneInfo('America/Vancouver')
    pacific_date = datetime.now(pacific_tz).strftime('%Y-%m-%d')
    output_file = output_dir / f"activity-{pacific_date}.csv"
    output_dir.mkdir(parents=True, exist_ok=True)
    
    # Get lookback window from environment (default 168 hours = 7 days)
    lookback_hours = float(os.getenv("LOOKBACK_HOURS", "168"))
    cutoff_date = datetime.now(timezone.utc) - timedelta(hours=lookback_hours)
    
    # Get all bcgov public repos sorted by most recent activity
    org = g.get_organization("bcgov")
    repos = org.get_repos(type='public', sort='pushed', direction='desc')
    
    print(f"# Starting to track bcgov organization repositories...", file=sys.stderr)
    print(f"# Lookback window: {lookback_hours} hours ({lookback_hours / 24:.1f} days)", file=sys.stderr)
    print(f"# Sorting by most recent activity (pushed_at)", file=sys.stderr)
    print(f"# Output file: {output_file}", file=sys.stderr)
    
    repo_count = 0
    event_count = 0
    
    # Track statistics
    event_types = Counter()
    contributors = Counter()
    repo_activity = Counter()
    
    with open(output_file, 'w', newline='') as csvfile:
        writer = csv.writer(csvfile)
        writer.writerow(['Repository', 'Event', 'Actor', 'Timestamp'])

        for repo_obj in repos:
            # Skip archived repos (can't have new activity)
            if repo_obj.archived:
                continue
            
            # Check if repo has activity in our time window
            if repo_obj.pushed_at and repo_obj.pushed_at < cutoff_date:
                # Repos are sorted by pushed_at, so we can stop here
                print(f"# Reached repos with no activity in lookback window (last checked: {repo_obj.name})", file=sys.stderr)
                break
            
            repo_count += 1
            repo = repo_obj.name
            
            if repo_count % 10 == 0:
                print(f"# Processed {repo_count} repositories, {event_count} events so far... (current: {repo})", file=sys.stderr)
            
            try:
                for event in repo_obj.get_events():
                    # Filter out bots first (most common filter)
                    if is_bot(event.actor.login):
                        continue

                    # Only capture events within our lookback window
                    if event.created_at < cutoff_date:
                        break

                    # Only take in account interesting events
                    if event.type not in events_considered:
                        continue

                    event_count += 1
                    
                    # Collect statistics
                    event_types[event.type] += 1
                    actor = event.actor.login if event.actor and event.actor.login else 'unknown'
                    contributors[actor] += 1
                    # Remove redundant "bcgov/" prefix since this is a single-org report
                    repo_name = event.repo.name.replace('bcgov/', '')
                    repo_activity[repo_name] += 1
                    
                    # Write to CSV
                    timestamp = event.created_at.astimezone(zoneinfo.ZoneInfo('America/Vancouver'))
                    writer.writerow([repo_name, event.type, actor, timestamp])
            except Exception as e:
                print(f"# Warning: Error processing repo {repo}: {e}", file=sys.stderr)
    
    print(f"# Completed! Processed {repo_count} repositories, found {event_count} events", file=sys.stderr)
    print(f"# Output written to: {output_file}", file=sys.stderr)
    
    # Print summary statistics
    if event_count > 0:
        print(f"\n# === Summary Statistics ===", file=sys.stderr)
        
        print(f"#\n# Events by Type:", file=sys.stderr)
        for event_type, count in event_types.most_common():
            percentage = (count / event_count) * 100
            print(f"#   {event_type:<30} {count:>5} ({percentage:>5.1f}%)", file=sys.stderr)
        
        print(f"#\n# Top 10 Contributors:", file=sys.stderr)
        for i, (contributor, count) in enumerate(contributors.most_common(10), 1):
            print(f"#   {i:>2}. {contributor:<30} {count:>5} events", file=sys.stderr)
        
        print(f"#\n# Top 10 Most Active Repos:", file=sys.stderr)
        for i, (repo, count) in enumerate(repo_activity.most_common(10), 1):
            print(f"#   {i:>2}. {repo:<40} {count:>5} events", file=sys.stderr)
        
        print(f"#\n# === End Summary ===\n", file=sys.stderr)

if __name__ == "__main__":
    main()
