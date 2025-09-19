#!/usr/bin/python3
from convert_to_reminder.convert_to_reminder import create_mac_reminder
from fetch_assignments.fetch_assignments import fetchAssignments
import dotenv
import os

dotenv.load_dotenv()

ACCESS_TOKEN = os.getenv("ACCESS_TOKEN")
CANVAS_DOMAIN = os.getenv("CANVAS_DOMAIN")
TZ = os.getenv("TZ")

assignments = fetchAssignments(accessToken=ACCESS_TOKEN, canvas_domain=CANVAS_DOMAIN,tz=TZ)

for title, details in assignments.items():
    create_mac_reminder(
        title=title,
        description=f"{details['description']}\n\nPoints: {details['points']}\nURL: {details['url']}",
        due_date=details['due_date']  # CST
    )
    