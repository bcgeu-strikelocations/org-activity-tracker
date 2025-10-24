import csv
from datetime import date, datetime
import json
import os
from zoneinfo import ZoneInfo
import requests

from org_event_filter.main import is_bot


def to_vancouver_time(utc_string):
    return datetime.fromisoformat(utc_string).astimezone(ZoneInfo("America/Vancouver"))


excluded_manager_logins = [
    gh_handle.strip() for gh_handle in os.getenv("EXCLUDED_MANAGERS").split(",")
]


def scrape():
    org = "bcgov"
    repo = "cas-registration"
    url = f"https://github.com/{org}/{repo}/activity"
    query = "?after="

    until_date = date(2025, 9, 24)

    initial_response = requests.get(f"{url}", headers={"Accept": "application/json"})
    initial_json = initial_response.json()

    data: list[dict] = initial_json["payload"]["activityList"]["items"]
    next_cursor = initial_json["payload"]["activityList"]["endCursor"]

    last_date = to_vancouver_time(data[-1]["pushedAt"]).date()

    while last_date > until_date:
        print(f"{url}{query}{next_cursor}")
        next_response = requests.get(
            f"{url}{query}{next_cursor}", headers={"Accept": "application/json"}
        )
        next_json = next_response.json()

        next_data = next_json["payload"]["activityList"]["items"]
        next_cursor = next_json["payload"]["activityList"]["endCursor"]

        data = [*data, *next_data]
        last_date = to_vancouver_time(next_data[-1]["pushedAt"]).date()

    save(data)


def save(data):
    repo = "cas-registration"

    # Collect data points in a dict with a date for each day
    collected_data: dict[date, list[dict]] = {}

    for data_point in data:
        vancouver_datetime = to_vancouver_time(data_point["pushedAt"])
        data_point["pushedAt"] = vancouver_datetime.isoformat()

        vancouver_date = vancouver_datetime.date()

        if not vancouver_date in collected_data:
            collected_data[vancouver_date] = []

        username = data_point["pusher"]["login"]

        if is_bot(username) or username in excluded_manager_logins:
            continue

        collected_data[vancouver_date].append(data_point)

    for date_key, events in collected_data.items():
        # Save to individual files
        file_name = f"output/{repo}-{date_key.year}-{date_key.month}-{date_key.day}"
        print(f"Processing - {file_name}")
        with (
            open(f"{file_name}.csv", "w", newline="") as csv_file,
            open(f"{file_name}.txt", "w", newline="") as raw_txt_file,
        ):
            writer = csv.writer(csv_file)
            writer.writerow(["Repository", "Event", "Actor", "Timestamp"])

            for event in events:
                writer.writerow(
                    [
                        repo,
                        event["pushType"],
                        event["pusher"]["login"],
                        event["pushedAt"],
                    ]
                )

            raw_txt_file.writelines([json.dumps(events, indent=2)])

    print("Success!")
