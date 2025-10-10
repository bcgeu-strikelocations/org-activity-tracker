from datetime import datetime, timezone, timedelta
import os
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


repos = [
    'cas-registration', # CAS OBPS
    'cas-airflow', # CAS Airflow
    'nr-site-registry', # EPD
    'nr-compliance-enforcement', # C&E  - Wolverine
    'lcfs', # Zelda
    'reserve-rec-api', # Parks - Osprey
    # 'marklise/parks-reso-admin', # Parks - Osprey - Active Fork
    'nr-forests-access-management', # FSA
    'nr-forest-client', # FSA
]



def main():

    auth = Auth.Token(os.getenv("GH_API_KEY"))
    g = Github(auth=auth)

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