from pathlib import Path

import fitz


OUTPUT_DIR = Path("data/policies")
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

POLICIES = {
    "01_leave_policy.pdf": (
        "LEAVE POLICY",
        [
            ("PURPOSE", "This policy establishes the leave benefits available to eligible employees of the organization."),
            ("ANNUAL LEAVE", "Eligible employees receive 20 paid annual leave days per completed leave year. Leave requests should be submitted at least 14 days before the planned absence. Managers may approve, modify, or decline requests based on operational requirements."),
            ("SICK LEAVE", "Employees may take up to 12 paid sick leave days in a year. For absences longer than two consecutive working days, a medical certificate may be required."),
            ("CASUAL LEAVE", "Eligible employees receive 7 paid casual leave days per year. Casual leave is intended for short, unplanned absences and should not be used to extend weekends or public holidays."),
            ("MATERNITY AND PATERNITY LEAVE", "Eligible employees are entitled to statutory maternity or paternity benefits in accordance with applicable law and company procedure."),
            ("APPLICATION PROCESS", "Employees must submit leave requests through the designated HR system. Emergency leave should be reported to the manager and HR as soon as reasonably possible."),
        ],
        [
            ("Leave Type", "Annual Entitlement", "Notice Period", "Approval Required"),
            ("Annual Leave", "20 days", "14 days", "Yes"),
            ("Sick Leave", "12 days", "As soon as possible", "Medical certificate after 2 days"),
            ("Casual Leave", "7 days", "As soon as possible", "Yes"),
        ],
    ),
    "02_remote_work_policy.pdf": (
        "REMOTE WORK POLICY",
        [
            ("PURPOSE", "This policy defines eligibility and expectations for employees working remotely."),
            ("ELIGIBILITY", "Remote work may be approved for roles where duties can be performed away from the office. Final eligibility is decided by the employee's manager and HR."),
            ("WORKING HOURS", "Remote employees must remain available during agreed core working hours and attend scheduled meetings. Flexible schedules require prior manager approval."),
            ("WORKPLACE AND SECURITY", "Employees must maintain a safe workspace and protect company information. Confidential documents must not be left where unauthorized persons may access them."),
            ("REMOTE WORK EQUIPMENT", "The organization may provide required devices and software. Employees must use approved security controls and report loss or suspected compromise immediately."),
            ("PERFORMANCE AND REVIEW", "Remote work arrangements are reviewed periodically. Failure to meet performance, availability, or security requirements may result in suspension or withdrawal of the arrangement."),
        ],
        [
            ("Work Mode", "Minimum Office Days", "Manager Approval", "Typical Role"),
            ("Hybrid", "2 days per week", "Required", "Office-capable role"),
            ("Fully Remote", "As agreed", "Required", "Approved remote role"),
            ("Temporary Remote", "No fixed minimum", "Required", "Emergency or recovery needs"),
        ],
    ),
    "03_code_of_conduct.pdf": (
        "CODE OF CONDUCT",
        [
            ("PURPOSE", "This code establishes standards of behavior for all employees, contractors, and managers."),
            ("PROFESSIONAL CONDUCT", "Employees must act honestly, respectfully, and professionally. Harassment, threats, discrimination, retaliation, and abusive behavior are prohibited."),
            ("CONFLICTS OF INTEREST", "Employees must disclose actual or potential conflicts of interest to HR. Personal interests must not improperly influence decisions made on behalf of the organization."),
            ("CONFIDENTIALITY", "Confidential business, employee, customer, and financial information must only be used for authorized purposes and shared only with authorized recipients."),
            ("GIFTS AND HOSPITALITY", "Gifts or hospitality that could influence business decisions must be disclosed and may require approval. Cash gifts are prohibited."),
            ("REPORTING CONCERNS", "Concerns may be reported to a manager, HR, or the designated ethics channel. Good-faith reports will be handled confidentially and protected from retaliation."),
        ],
        [],
    ),
    "04_performance_management_policy.pdf": (
        "PERFORMANCE MANAGEMENT POLICY",
        [
            ("PURPOSE", "This policy establishes a fair process for setting goals, reviewing performance, recognizing achievement, and addressing improvement needs."),
            ("GOAL SETTING", "Employees and managers should set clear objectives at the beginning of the performance period. Goals should be measurable, relevant, and reviewed during the year."),
            ("PERFORMANCE REVIEWS", "Formal reviews are conducted annually and may include interim check-ins. Employees have an opportunity to provide self-assessment and supporting context."),
            ("PERFORMANCE IMPROVEMENT", "When performance is below required standards, the manager may create a documented improvement plan with clear expectations, support, review dates, and consequences."),
            ("RECOGNITION", "Strong performance may be recognized through compensation, promotion, awards, mentoring opportunities, or other approved recognition."),
        ],
        [
            ("Review Stage", "Frequency", "Participants", "Main Output"),
            ("Goal Setting", "At the start", "Employee and manager", "Approved objectives"),
            ("Mid-year Check-in", "Every 6 months", "Employee and manager", "Progress review"),
            ("Annual Review", "Once per year", "Employee, manager, HR", "Final rating and actions"),
        ],
    ),
    "05_employee_benefits_policy.pdf": (
        "EMPLOYEE BENEFITS POLICY",
        [
            ("PURPOSE", "This policy summarizes standard organization-funded employee benefits for eligible employees."),
            ("MEDICAL INSURANCE", "Eligible employees may participate in the organization medical insurance plan. Coverage, dependents, exclusions, and premium contributions are described in plan documents."),
            ("ACCIDENT INSURANCE", "Eligible employees are covered by the organization accident insurance program subject to policy terms and exclusions."),
            ("EMPLOYEE ASSISTANCE", "Confidential counseling and support resources are available through the approved employee assistance program."),
            ("RETIREMENT BENEFITS", "Employees may participate in applicable statutory retirement programs and organization contribution plans according to eligibility rules."),
            ("ENROLLMENT", "Benefits enrollment is available during initial eligibility, approved life events, and the annual enrollment period. Late enrollment may require evidence of eligibility."),
        ],
        [
            ("Benefit", "Eligibility", "Employer Contribution", "Enrollment Window"),
            ("Medical Insurance", "Regular employees", "As published annually", "Joining and annual period"),
            ("Accident Insurance", "Regular employees", "Full premium", "Automatic enrollment"),
            ("Employee Assistance", "All employees", "Full program cost", "Always available"),
        ],
    ),
    "06_separation_and_resignation_policy.pdf": (
        "SEPARATION AND RESIGNATION POLICY",
        [
            ("PURPOSE", "This policy defines notice requirements and the exit process for employees leaving the organization."),
            ("RESIGNATION NOTICE", "Employees generally must submit at least 30 days written notice. The notice period may be revised in writing if operational requirements or the employment contract require a different period."),
            ("NOTICE PERIOD", "An employee is expected to work through the agreed notice period unless released earlier by the organization. Manager and HR approval is required for notice-period changes."),
            ("HANDOVER", "Employees must complete all assigned handovers, return company property, and transfer required documentation before the last working day."),
            ("FINAL PAY", "Final salary and benefits adjustments are processed after separation. Deductions may apply only as permitted by law or approved policy."),
            ("ACCESS REVOCATION", "Company system, building, email, and data access will be removed at separation. Continued access after separation is not permitted."),
        ],
        [
            ("Separation Type", "Minimum Notice", "Handover Required", "Final Settlement"),
            ("Employee Resignation", "30 days", "Yes", "After last working day"),
            ("Mutual Separation", "As agreed", "Yes", "As stated in agreement"),
            ("End of Contract", "Per contract", "Yes", "After last working day"),
        ],
    ),
}


def add_wrapped_text(page, text, x, y, width, font_size=10, line_height=14):
    rect = fitz.Rect(x, y, x + width, y + line_height * 8)
    result = page.insert_textbox(rect, text, fontsize=font_size, fontname="helv", lineheight=1.25)
    if result < 0:
        raise RuntimeError("Text did not fit on page")
    return y + line_height * (len(text) // 110 + 3)


def draw_table(page, rows, x, y, width, row_height=28):
    if not rows:
        return y
    column_count = len(rows[0])
    column_width = width / column_count

    for row_index, row in enumerate(rows):
        top = y + row_index * row_height
        for column_index, value in enumerate(row):
            left = x + column_index * column_width
            rect = fitz.Rect(left, top, left + column_width, top + row_height)
            page.draw_rect(rect, color=(0.55, 0.55, 0.55), width=0.6)
            page.insert_textbox(
                rect,
                str(value),
                fontsize=8,
                fontname="helv",
                align=fitz.TEXT_ALIGN_CENTER,
                color=(0.1, 0.1, 0.1),
            )
    return y + (len(rows) + 1) * row_height


def create_pdf(filename, title, sections, table_rows):
    pdf = fitz.open()
    page = pdf.new_page(width=595, height=842)

    page.insert_text((50, 55), title, fontsize=20, fontname="hebo", color=(0.05, 0.25, 0.45))
    page.insert_text((50, 76), "DUMMY HR POLICY DOCUMENT", fontsize=9, fontname="helv", color=(0.45, 0.45, 0.45))

    y = 105
    for heading, body in sections:
        if y > 720:
            page = pdf.new_page(width=595, height=842)
            y = 55
        page.insert_text((50, y), heading, fontsize=12, fontname="hebo", color=(0.05, 0.25, 0.45))
        y += 18
        rect = fitz.Rect(50, y, 545, y + 74)
        page.insert_textbox(rect, body, fontsize=10, fontname="helv", lineheight=1.25)
        y += 92

    if table_rows:
        if y > 650:
            page = pdf.new_page(width=595, height=842)
            y = 55
        page.insert_text((50, y), "POLICY SUMMARY TABLE", fontsize=12, fontname="hebo", color=(0.05, 0.25, 0.45))
        y += 24
        draw_table(page, table_rows, 50, y, 495)

    pdf.save(OUTPUT_DIR / filename)
    pdf.close()


for pdf_name, (title, sections, table_rows) in POLICIES.items():
    create_pdf(pdf_name, title, sections, table_rows)

print(f"Created {len(POLICIES)} dummy HR policy PDFs in {OUTPUT_DIR}")
