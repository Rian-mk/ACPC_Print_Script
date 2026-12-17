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
