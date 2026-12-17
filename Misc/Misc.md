

# Printing the passwords
* front
```python
import csv
import json
from fpdf import FPDF

# --- Configuration ---
# CHANGE THIS to your input file. It can be .tsv or .json
input_filename = 'accounts.tsv'
output_filename = 'tickets.pdf'

# --- Page and Ticket Layout Configuration ---
PAGE_WIDTH = 210  # A4 width in mm
TICKET_WIDTH = 90
TICKET_HEIGHT = 40
Y_MARGIN = 15
X_SPACING = 10  # Horizontal spacing between tickets
Y_SPACING = 10  # Vertical spacing between tickets
TICKETS_PER_ROW = 2
TICKETS_PER_COLUMN = 5
TICKETS_PER_PAGE = TICKETS_PER_ROW * TICKETS_PER_COLUMN

# --- Calculated Horizontal Margin for Centering ---
total_tickets_width = (TICKET_WIDTH * TICKETS_PER_ROW) + (X_SPACING * (TICKETS_PER_ROW - 1))
X_MARGIN = (PAGE_WIDTH - total_tickets_width) / 2

# --- Read Data ---
teams_data = []
try:
    if input_filename.lower().endswith('.tsv'):
        with open(input_filename, 'r', encoding='utf-8') as file:
            reader = csv.reader(file, delimiter='\t')
            # Skip the first header line
            next(reader, None)
            for row in reader:
                if row and len(row) >= 4:  # Ensure row has enough columns
                    # Assumes TSV format: [some_id, team_name, username, password]
                    teams_data.append({
                        "name": row[1],
                        "username": row[2],
                        "password": row[3]
                    })
    elif input_filename.lower().endswith('.json'):
        with open(input_filename, 'r', encoding='utf-8') as file:
            # The JSON file is expected to be a list of dictionaries
            teams_data = json.load(file)

except FileNotFoundError:
    print(f"Error: The file '{input_filename}' was not found.")
    exit()

# --- PDF Generation ---
if not teams_data:
    print("No team data found in the file. PDF will not be generated.")
    exit()

pdf = FPDF(orientation='P', unit='mm', format='A4')
# IMPORTANT: Turn off auto page break to prevent accidental extra pages
pdf.set_auto_page_break(auto=False, margin=0)

# The set_font call is important as it initializes internal properties
# that are expected by the .cell() method in modern versions.
pdf.set_font("Arial", size=12)

# Initialize variables for the loop
current_ticket_on_page = 0

for i, team in enumerate(teams_data):
    # If it's the first ticket on a page (new page needed)
    if current_ticket_on_page == 0:
        pdf.add_page()
        x = X_MARGIN
        y = Y_MARGIN

    # Extract team information from the dictionary
    team_name = team.get("name", "N/A")
    username = team.get("username", "N/A")
    password = team.get("password", "N/A")

    # Set the position for the current ticket
    pdf.set_xy(x, y)

    # Create a cell for the ticket with a border
    pdf.cell(TICKET_WIDTH, TICKET_HEIGHT, "", border=1)

    # Move inside the cell to write the ticket details
    pdf.set_font("Arial", 'B', 14)
    pdf.set_xy(x + 5, y + 5)
    pdf.cell(0, 10, f"{team_name}")

    pdf.set_font("Arial", '', 12)
    pdf.set_xy(x + 5, y + 15)
    pdf.cell(0, 10, f"Username: {username}")

    # Use a monospaced font for the password
    pdf.set_font("Courier", '', 12)
    pdf.set_xy(x + 5, y + 25)
    pdf.cell(0, 10, f"Password: {password}")

    # Increment tracking variables
    current_ticket_on_page += 1

    # Calculate position for the next ticket
    if current_ticket_on_page % TICKETS_PER_ROW == 0:
        # Move to the next row, resetting x to the left margin
        x = X_MARGIN
        y += TICKET_HEIGHT + Y_SPACING
    else:
        # Move to the next column
        x += TICKET_WIDTH + X_SPACING

    # Reset for the next page if this page is full
    if current_ticket_on_page >= TICKETS_PER_PAGE:
        current_ticket_on_page = 0

# Save the PDF
pdf.output(output_filename)
print(f"PDF file '{output_filename}' created successfully with {len(teams_data)} tickets.")
```
* back
```python
import csv
import json
from fpdf import FPDF

# --- Configuration ---
input_filename = 'accounts.tsv'
output_filename = 'details_back_fixed.pdf'

# --- DEFINE YOUR FIXED TEXT HERE ---
FIXED_BACK_TEXT = """Website: http://daavar.ce.aut.ac.ir/

Network Repo Login(in terminal): acpclogin

Print documents!(in terminal): acpcprint /path/to/file

May the code be with you!"""


# --- Page and Ticket Layout Configuration (MUST MATCH THE TICKET SCRIPT) ---
PAGE_WIDTH = 210
TICKET_WIDTH = 90
TICKET_HEIGHT = 40
Y_MARGIN = 15
X_SPACING = 10
Y_SPACING = 10
TICKETS_PER_ROW = 2
TICKETS_PER_COLUMN = 5
TICKETS_PER_PAGE = TICKETS_PER_ROW * TICKETS_PER_COLUMN

# --- Calculated Horizontal Margin for Centering ---
total_tickets_width = (TICKET_WIDTH * TICKETS_PER_ROW) + (X_SPACING * (TICKETS_PER_ROW - 1))
X_MARGIN = (PAGE_WIDTH - total_tickets_width) / 2

# --- Read Data (to get the total number of tickets) ---
teams_data = []
try:
    if input_filename.lower().endswith('.tsv'):
        with open(input_filename, 'r', encoding='utf-8') as file:
            reader = csv.reader(file, delimiter='\t')
            next(reader, None)
            teams_data = list(reader)
    elif input_filename.lower().endswith('.json'):
        with open(input_filename, 'r', encoding='utf-8') as file:
            teams_data = json.load(file)
except FileNotFoundError:
    print(f"Error: The file '{input_filename}' was not found.")
    exit()

# --- PDF Generation ---
if not teams_data:
    print("No team data found in the file. PDF will not be generated.")
    exit()

pdf = FPDF(orientation='P', unit='mm', format='A4')
pdf.set_auto_page_break(auto=False, margin=0)

# --- FIX: Set a default font right after creating the PDF object ---
# This ensures a font is always set before any drawing operation.
pdf.set_font("Arial", '', 9)

current_ticket_on_page = 0

for i in range(len(teams_data)):
    if current_ticket_on_page == 0:
        pdf.add_page()
        y = Y_MARGIN

    # --- MIRRORING LOGIC ---
    original_col_index = current_ticket_on_page % TICKETS_PER_ROW
    mirrored_col_index = (TICKETS_PER_ROW - 1) - original_col_index
    mirrored_x = X_MARGIN + (mirrored_col_index * (TICKET_WIDTH + X_SPACING))
    row_index = current_ticket_on_page // TICKETS_PER_ROW
    current_y = Y_MARGIN + (row_index * (TICKET_HEIGHT + Y_SPACING))

    pdf.set_xy(mirrored_x, current_y)
    # This line will now work because a font has been set for the page
    pdf.cell(TICKET_WIDTH, TICKET_HEIGHT, "", border=1)

    # --- Print the Fixed Multi-line Text ---
    pdf.set_xy(mirrored_x + 5, current_y + 5)
    pdf.multi_cell(
        w=TICKET_WIDTH - 10,
        h=5,
        txt=FIXED_BACK_TEXT,
        align='L'
    )

    current_ticket_on_page += 1

    if current_ticket_on_page >= TICKETS_PER_PAGE:
        current_ticket_on_page = 0

pdf.output(output_filename)
print(f"PDF file '{output_filename}' created successfully with fixed text on {len(teams_data)} ticket backs.")
```
# SFTP user creation
tsv to usernames.txt and passwords.txt
```python
#!/usr/bin/env python3
import csv, sys

if len(sys.argv) < 2:
    sys.exit("Usage: python split_accounts.py <input.tsv> [usernames.txt] [passwords.txt]")

in_path = sys.argv[1]
user_out = sys.argv[2] if len(sys.argv) > 2 else "usernames.txt"
pass_out = sys.argv[3] if len(sys.argv) > 3 else "passwords.txt"

with open(in_path, "r", encoding="utf-8") as f, \
     open(user_out, "w", encoding="utf-8", newline="\n") as fu, \
     open(pass_out, "w", encoding="utf-8", newline="\n") as fp:
    reader = csv.reader(f, delimiter="\t")
    for row in reader:
        if not row or row[0].startswith("#"):
            continue
        # skip possible non-data headers if present
        if row[0] in ("accounts", "File_Version"):
            continue
        if len(row) < 4:
            raise SystemExit(f"Row too short (need 4+ columns): {row}")
        fu.write(row[2].strip() + "\n")  # username (3rd column)
        fp.write(row[3].strip() + "\n")  # password (4th column)
```


**We Couldn't Locate The Actual SFTP Folder Creation Thingie, But It Did The Following :**
1. make one file filled with zeroes from /dev/zero. 500MB or similar(so we limit how much they can actually write to the server)
2. format the file using mkfs.ext4(though i recommend using a fat32 filesystem to avoid confusing people with the lost+found folder)
3. mount it in ```
   ```bash
	$SFTP_SERVE_FOLDER/$USER_$PASSWORD
   ```


# ??
i dont really know what this is. i think it generates passwords for domjudge?????(idk)
```python
import csv
import json
import random
import string

def generate_password(length=16):
    """Generate a random password."""
    charset = string.ascii_letters + string.digits
    return ''.join(random.choice(charset) for _ in range(length))

def read_teams_from_csv(filename):
    """Read teams from the given CSV file."""
    teams = []
    with open(filename, 'r') as csvfile:
        reader = csv.reader(csvfile)
        for row in reader:
            teams.append(row)
    return teams

def write_to_domjudge_files(teams):
    """Generate and write to DomJudge import files."""
    unique_affiliations = list(set([(univ, shortname) for univ, shortname, _ in teams]))
    
    # 1. Write affiliations.json
    affiliations = [{"id": f"A{idx+1}", "name": univ, "shortname": shortname, "country": "IRN"} for idx, (univ, shortname) in enumerate(unique_affiliations)]
    with open('affiliations.json', 'w') as affil_file:
        json.dump(affiliations, affil_file, indent=4)

    # Create a lookup for affiliations to get their ID based on shortname
    affiliation_lookup = {shortname: f"A{idx+1}" for idx, (_, shortname) in enumerate(unique_affiliations)}

    # 2. Write teams.json
    team_data = [{
        "id": str(idx),
        "name": teamname,
        "icpc_id": str(idx),
        "affiliation_id": affiliation_lookup[shortname],
        "user_id": f'team{idx:02}'
    } for idx, (_, shortname, teamname) in enumerate(teams, 1)]
    
    with open('teams.json', 'w') as team_file:
        json.dump(team_data, team_file, indent=4)

    # 3. Write users.json and team_credentials.csv
    user_data = []
    csv_data = []

    for idx, (_, _, teamname) in enumerate(teams, 1):
        username = f'team{idx:02}'
        password = generate_password()
        user_data.append({
            "id": username,
            "username": username,
            "name": teamname,
            "password": password,
            "team_id": str(idx),
            "type": "team"
        })
        csv_data.append([teamname, username, password])

    with open('users.json', 'w') as user_file:
        json.dump(user_data, user_file, indent=4)

    with open('team_credentials.csv', 'w', newline='') as csv_file:
        writer = csv.writer(csv_file)
        writer.writerow(["Team Name", "Username", "Password"])
        writer.writerows(csv_data)

def main():
    teams = read_teams_from_csv('teams.csv')
    write_to_domjudge_files(teams)

if __name__ == "__main__":
    main()
```