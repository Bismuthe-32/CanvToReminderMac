'''Fetch and display Canvas assignment details in a readable format.'''

import os
from datetime import datetime
import requests
from bs4 import BeautifulSoup
import pytz
import dotenv

dotenv.load_dotenv()

ACCESS_TOKEN = os.getenv("ACCESS_TOKEN")
CANVAS_DOMAIN = os.getenv("CANVAS_DOMAIN")

def fetchAssignments(accessToken: str, canvas_domain: str, tz: str)-> dict:
    '''
    Fetch assignments from Canvas and return a dictionary with assignment details.
    Args:
    - accessToken (str): Canvas API access token.
    - canvas_domain (str): Domain of the Canvas instance.
    Returns:
    - dict: A dictionary with assignment titles as keys and details as values.
    Raises:
    - requests.HTTPError: If the API request fails.
    '''
    URL = f"https://{canvas_domain}/api/v1/users/self/todo?include[]=all_dates"
    headers = {"Authorization": f"Bearer {accessToken}"}

    response = requests.get(URL, headers=headers, timeout=10)
    response.raise_for_status()
    todos = response.json()

    assignments = {}

    for todo in todos:
        # Example assignment data
        assignment = todo['assignment']
        title = assignment['name']
        description_html = assignment['description']
        due_date_iso = assignment['due_at']  # ISO 8601 string from Canvas
        html_url = assignment['html_url']
        points = assignment['points_possible']

        # Convert HTML description to readable text
        
        try:
            soup = BeautifulSoup(description_html, "html.parser")
            description_text = soup.get_text().strip()  # preserve structure
        except TypeError:
            description_text = "No description"
        # Convert due_date to CST
        if due_date_iso:
            utc_dt = datetime.fromisoformat(due_date_iso.replace("Z", "+00:00"))  # parse UTC
            cst_tz = pytz.timezone(tz)
            due_date_cst = utc_dt.astimezone(cst_tz)
            due_date_str = due_date_cst.strftime("%Y-%m-%d %H:%M")
        else:
            due_date_str = "No due date"
        
        assignments[title] = {
            "due_date": due_date_str,
            "points": points,
            "url": html_url,
            "description": description_text
        }
        
    return assignments