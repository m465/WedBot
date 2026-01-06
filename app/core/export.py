import io
import pandas as pd
from reportlab.lib import colors
from reportlab.lib.pagesizes import letter
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet
from .db import supabase, get_user_profile

def fetch_data(user_id: str, table_name: str):
    """Helper to fetch all rows for a user from a specific table."""
    response = supabase.table(table_name).select("*").eq("user_id", user_id).execute()
    return response.data

def generate_csv(user_id: str, report_type: str):
    """
    Generates a CSV string using Pandas.
    report_type: 'budget', 'tasks', or 'timeline'
    """
    table_map = {
        "budget": "budget_categories",
        "tasks": "tasks",
        "timeline": "timelines"
    }
    
    if report_type not in table_map:
        return None

    data = fetch_data(user_id, table_map[report_type])
    
    if not data:
        return ""

    # Convert to DataFrame and drop technical columns
    df = pd.DataFrame(data)
    cols_to_drop = ['id', 'user_id', 'created_at']
    df = df.drop(columns=[c for c in cols_to_drop if c in df.columns], errors='ignore')
    
    # Return CSV as string
    return df.to_csv(index=False)

def generate_pdf(user_id: str):
    """
    Generates a comprehensive PDF Wedding Plan (Budget + Tasks + Timeline).
    """
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=letter)
    elements = []
    styles = getSampleStyleSheet()

    # 1. Title
    profile = get_user_profile(user_id)
    date = profile.get('wedding_date', 'Date TBD')
    elements.append(Paragraph(f"Wedding Plan for {date}", styles['Title']))
    elements.append(Spacer(1, 12))

    # --- SECTION: BUDGET ---
    elements.append(Paragraph("Budget Breakdown", styles['Heading2']))
    budget_data = fetch_data(user_id, "budget_categories")
    
    if budget_data:
        # Prepare Table Data: Headers + Rows
        data = [['Category', 'Estimated Cost']]
        total = 0
        for item in budget_data:
            data.append([item['category'], f"${item['estimated_cost']}"])
            total += item['estimated_cost']
        
        data.append(['TOTAL', f"${total}"])

        # Table Styling
        t = Table(data)
        t.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
            ('GRID', (0, 0), (-1, -1), 1, colors.black)
        ]))
        elements.append(t)
    else:
        elements.append(Paragraph("No budget data found.", styles['Normal']))

    elements.append(Spacer(1, 24))

    # --- SECTION: CHECKLIST ---
    elements.append(Paragraph("To-Do List", styles['Heading2']))
    tasks_data = fetch_data(user_id, "tasks")
    
    if tasks_data:
        data = [['Task', 'Status']]
        for item in tasks_data:
            status_icon = "DONE" if item['status'] == 'completed' else "TODO"
            data.append([item['title'], status_icon])
        
        t = Table(data)
        t.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('GRID', (0, 0), (-1, -1), 1, colors.black)
        ]))
        elements.append(t)
    else:
        elements.append(Paragraph("No tasks found.", styles['Normal']))

    # Build PDF
    doc.build(elements)
    buffer.seek(0)
    return buffer