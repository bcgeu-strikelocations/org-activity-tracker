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
    
    # Get all bcgov public repos
    org = g.get_organization("bcgov")
    repos = [repo.name for repo in org.get_repos(type='public')]
    
    print(f"# Tracking {len(repos)} repositories from bcgov organization", file=sys.stderr)

    for repo in repos:
        for event in g.get_organization("bcgov").get_repo(repo).get_events():
            # Weed out GH bots and copilot
            if event.actor.login.endswith("[bot]") or event.actor.login == "Copilot":
                continue

            # Only take in account interesting events. PR Comments
            if event.type not in events_considered:
                continue

            # Only capture events from the last 7 days
            if event.created_at < datetime.now(timezone.utc) - timedelta(days=7):
                break

            print(f"{event.repo.name.ljust(35)}     , {event.type.ljust(25)} , {event.actor.login.ljust(25)} , {event.created_at.astimezone(zoneinfo.ZoneInfo('America/Vancouver'))}")
        

if __name__ == "__main__":
    main()
