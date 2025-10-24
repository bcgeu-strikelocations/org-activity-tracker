import argparse
import csv
from datetime import date, datetime, tzinfo
from mmap import PAGESIZE
import os
from zoneinfo import ZoneInfo
from dotenv import load_dotenv
from github import Github, Auth

load_dotenv()

parser = argparse.ArgumentParser(
    prog="ScabReport", description="Automatic submission of scabbing reports"
)
parser.add_argument(
    "-r",
    "--repo",
    required=True,
    help="The name of the repository to prepare a report for",
)
parser.add_argument(
    "-d",
    "--date",
    required=True,
    type=lambda d: datetime.strptime(d, "%Y-%m-%d").date(),
    help="The date (YYYY-MM-DD) for which the scabbing report is prepared.",
)
parser.add_argument(
    "-o", "--org", default="bcgov", help="The github organization. Defaults to 'bcgov'"
)


def main():
    args = parser.parse_args()

    auth = Auth.Token(os.getenv("GH_API_KEY"))
    g = Github(auth=auth)

    org = g.get_organization(args.org)
    repo = org.get_repo(args.repo)
    events = repo.get_events()

    output_file = (
        f"output/{args.repo}-{args.date.year}-{args.date.month}-{args.date.day}.csv"
    )

    excluded_manager_logins = [
        gh_handle.strip() for gh_handle in os.getenv("EXCLUDED_MANAGERS").split(",")
    ]

    with open(output_file, "w", newline="") as csv_file:
        writer = csv.writer(csv_file)
        writer.writerow(["Repository", "Event", "Actor", "Timestamp"])

        for event in events:
            event_datetime_with_tz = event.created_at.astimezone(
                ZoneInfo("America/Vancouver")
            )
            event_date = event_datetime_with_tz.date()

            # if event_date > args.date or event.actor.login in excluded_manager_logins:
            #     continue
            # if event_date < args.date:
            #    break

            writer.writerow(
                [args.repo, event.type, event.actor.login, event_datetime_with_tz]
            )
