import subprocess
from datetime import datetime
import pytz

def clear_completed_reminders(list_name="Shi"):
    """
    Delete all completed reminders from the given list.
    """
    list_esc = list_name.replace('"', '\\"')
    applescript = f'''
    tell application "Reminders"
        if exists list "{list_esc}" then
            delete (every reminder of list "{list_esc}" whose completed is true)
            return "CLEARED"
        else
            return "NO_LIST"
        end if
    end tell
    '''

    result = subprocess.run(
        ["osascript", "-e", applescript],
        capture_output=True,
        text=True
    )

    if result.returncode == 0:
        outcome = result.stdout.strip()
        if outcome == "CLEARED":
            print(f'✅ Cleared all completed reminders from "{list_name}".')
        elif outcome == "NO_LIST":
            print(f'❌ List "{list_name}" does not exist.')
    else:
        print(f'❌ AppleScript error: {result.stderr.strip()}')


def create_mac_reminder(title: str, description: str, due_date: str, list_name: str = "Shi"):
    """
    Create a macOS reminder in the specified list if it does not already exist.

    :param title: Reminder title
    :param description: Reminder notes
    :param due_date: datetime string in format "YYYY-MM-DD HH:MM" CST
    :param list_name: Name of the Reminders list (default: "Reminders")
    """
    # Parse CST datetime
    cst_tz = pytz.timezone("US/Central")
    dt = datetime.strptime(due_date, "%Y-%m-%d %H:%M")
    dt_cst = cst_tz.localize(dt)

    # Format date for AppleScript (12-hour with AM/PM)
    as_date_str = dt_cst.strftime("%m/%d/%Y %I:%M:%S %p")

    # Escape quotes
    title_esc = title.replace('"', '\\"')
    desc_esc = description.replace('"', '\\"')
    list_esc = list_name.replace('"', '\\"')

    # AppleScript logic: check first, then create if missing
    applescript = f'''
    set dueDateVar to date "{as_date_str}"
    tell application "Reminders"
        if not (exists list "{list_esc}") then
            return "NO_LIST"
        end if
        set existingReminders to reminders of list "{list_esc}" whose name is "{title_esc}"
        if (count of existingReminders) is 0 then
            make new reminder at end of list "{list_esc}" with properties {{name:"{title_esc}", body:"{desc_esc}", due date:dueDateVar}}
            return "CREATED"
        else
            return "EXISTS"
        end if
    end tell
    '''

    result = subprocess.run(
        ["osascript", "-e", applescript],
        capture_output=True,
        text=True
    )

    if result.returncode == 0:
        outcome = result.stdout.strip()
        if outcome == "CREATED":
            print(f'✅ Created reminder "{title}" in list "{list_name}" for {dt_cst.strftime("%Y-%m-%d %I:%M %p %Z")}.')
        elif outcome == "EXISTS":
            print(f'ℹ️ Reminder "{title}" already exists in list "{list_name}".')
        elif outcome == "NO_LIST":
            print(f'❌ List "{list_name}" does not exist in Reminders.')
        else:
            print(f'⚠️ Unexpected AppleScript output: {outcome}')
    else:
        print(f'❌ AppleScript error: {result.stderr.strip()}')
