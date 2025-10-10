from datetime import datetime, timezone, timedelta
import os
import sys
import zoneinfo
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



def main():

    auth = Auth.Token(os.getenv("GH_API_KEY"))
    g = Github(auth=auth)
    
    # Get all bcgov public repos (lazy iteration)
    org = g.get_organization("bcgov")
    repos = org.get_repos(type='public')
    
    print(f"# Starting to track bcgov organization repositories...", file=sys.stderr)
    
    repo_count = 0
    event_count = 0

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
                # Weed out GH bots and copilot
                if event.actor.login.endswith("[bot]") or event.actor.login == "Copilot":
                    continue

                # Only take in account interesting events. PR Comments
                if event.type not in events_considered:
                    continue

                # Only capture events from the last 7 days
                if event.created_at < datetime.now(timezone.utc) - timedelta(days=7):
                    break

                event_count += 1
                print(f"{event.repo.name.ljust(35)}     , {event.type.ljust(25)} , {event.actor.login.ljust(25)} , {event.created_at.astimezone(zoneinfo.ZoneInfo('America/Vancouver'))}")
        except Exception as e:
            print(f"# Warning: Error processing repo {repo}: {e}", file=sys.stderr)
    
    print(f"# Completed! Processed {repo_count} repositories, found {event_count} events", file=sys.stderr)

if __name__ == "__main__":
    main()
