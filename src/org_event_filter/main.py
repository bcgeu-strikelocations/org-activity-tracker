from datetime import datetime, timezone, timedelta
import csv
import os
import sys
import zoneinfo
from pathlib import Path
from dotenv import load_dotenv
from github import Github
from github import Auth
import json

load_dotenv()

events_considered = [
    "CreateEvent",
    "PullRequestEvent",
    "PullRequestReviewEvent",
    "PullRequestReviewCommentEvent",
    "PushEvent",
]

# Bot/automation accounts to filter out
BOT_PATTERNS = [
    "[bot]",           # Most GitHub Apps (renovate[bot], dependabot[bot], etc.)
    "dependabot",      # Legacy dependabot
    "renovate",        # Renovate without [bot]
    "github-actions",  # GitHub Actions bot
    "copilot",         # GitHub Copilot
    "snyk-bot",        # Snyk security
    "codecov",         # Codecov bots
    "sonarcloud",      # SonarCloud
    "imgbot",          # Image optimization
    "greenkeeper",     # Greenkeeper (legacy)
    "mergify",         # Mergify bot
]

def is_bot(username):
    """Check if a username matches known bot patterns."""
    username_lower = username.lower()
    return any(pattern.lower() in username_lower for pattern in BOT_PATTERNS)



def main():

    auth = Auth.Token(os.getenv("GH_API_KEY"))
    g = Github(auth=auth)
    
    # Set up output file
    output_dir = Path(os.getenv("OUTPUT_DIR", "output"))
    output_file = output_dir / f"activity-{datetime.now(timezone.utc).strftime('%Y-%m-%d')}.csv"
    output_dir.mkdir(parents=True, exist_ok=True)
    
    # Get all bcgov public repos (lazy iteration)
    org = g.get_organization("bcgov")
    repos = org.get_repos(type='public')
    
    print(f"# Starting to track bcgov organization repositories...", file=sys.stderr)
    print(f"# Output file: {output_file}", file=sys.stderr)
    
    repo_count = 0
    event_count = 0
    
    with open(output_file, 'w', newline='') as csvfile:
        writer = csv.writer(csvfile)
        writer.writerow(['Repository', 'Event Type', 'Actor', 'Timestamp'])

        for repo_obj in repos:
            # Skip archived repos (can't have new activity)
            if repo_obj.archived:
                continue
            
            repo_count += 1
            repo = repo_obj.name
            
            if repo_count % 10 == 0:
                print(f"# Processed {repo_count} repositories, {event_count} events so far... (current: {repo})", file=sys.stderr)
            
            try:
                for event in repo_obj.get_events():
                    # Filter out bots and automation accounts
                    if is_bot(event.actor.login):
                        continue

                    # Only take in account interesting events. PR Comments
                    if event.type not in events_considered:
                        continue

                    # Only capture events from the last 7 days
                    if event.created_at < datetime.now(timezone.utc) - timedelta(days=7):
                        break

                    event_count += 1
                    # Write to CSV
                    timestamp = event.created_at.astimezone(zoneinfo.ZoneInfo('America/Vancouver'))
                    writer.writerow([event.repo.name, event.type, event.actor.login, timestamp])
            except Exception as e:
                print(f"# Warning: Error processing repo {repo}: {e}", file=sys.stderr)
    
    print(f"# Completed! Processed {repo_count} repositories, found {event_count} events", file=sys.stderr)
    print(f"# Output written to: {output_file}", file=sys.stderr)

if __name__ == "__main__":
    main()
