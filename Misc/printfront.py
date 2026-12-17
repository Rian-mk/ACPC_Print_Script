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
