import argparse
from datetime import date, datetime
from dotenv import load_dotenv

from submission.scraper import scrape_activity
from submission.submit import submit_form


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
    # scrape_activity("cas-registration", date(2025, 9, 24))
    # submit_form(day="24", month="9")
    # submit_form(day="25", month="9")
    # submit_form(day="26", month="9")
    # submit_form(day="29", month="9")
    # submit_form(day="1", month="10")
    # submit_form(day="2", month="10")
    # submit_form(day="3", month="10")
    # submit_form(day="6", month="10")
    # submit_form(day="7", month="10")
    submit_form(day="8", month="10")
    submit_form(day="9", month="10")
    submit_form(day="10", month="10")
    submit_form(day="14", month="10")
    submit_form(day="15", month="10")
    submit_form(day="16", month="10")
    submit_form(day="17", month="10")
    submit_form(day="20", month="10")
    submit_form(day="21", month="10")
    submit_form(day="22", month="10")
    submit_form(day="23", month="10")
