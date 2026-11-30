"""Native-library-free PDF adapter for Vercel; Docker uses WeasyPrint.

All content is drawn directly from the same validated ledger report data.
Bundled Noto fonts and HarfBuzz shape Indic names, notes and witness text.
"""
from pathlib import Path
from fpdf import FPDF

FONTS = Path(__file__).resolve().parents[1] / 'fonts'

class Report(FPDF):
    def footer(self):
        self.set_y(-14)
        self.set_font('Noto', size=8)
        self.set_text_color(83, 102, 93)
        self.cell(0, 5, f'ShramSaathi AI · Self-reported information · Page {self.page_no()}', align='C')

def render_grievance(data, witness):
    pdf = Report()
    pdf.set_margins(18, 18, 18)
    pdf.set_auto_page_break(True, 20)
    for family, filename in [('Noto','NotoSans-Regular.ttf'), ('Hindi','NotoSansDevanagari-Regular.ttf'), ('Bengali','NotoSansBengali-Regular.ttf'), ('Malayalam','NotoSansMalayalam-Regular.ttf'), ('Tamil','NotoSansTamil-Regular.ttf')]:
        pdf.add_font(family, fname=str(FONTS / filename))
    pdf.set_fallback_fonts(['Hindi','Bengali','Malayalam','Tamil'])
    pdf.set_text_shaping(True)
    pdf.set_title('ShramSaathi AI — Employment and unpaid wage statement')
    pdf.set_author('ShramSaathi AI')
    pdf.add_page()

    def paragraph(value, size=10, fill=False):
        pdf.set_font('Noto', size=size)
        pdf.set_text_color(23, 61, 56)
        pdf.set_fill_color(239, 245, 239)
        pdf.multi_cell(0, 6 if size < 15 else 10, str(value), new_x='LMARGIN', new_y='NEXT', fill=fill)
        pdf.ln(2)

    def heading(value):
        pdf.ln(3)
        paragraph(value, 14)

    money = lambda paise: f'INR {paise / 100:,.2f}'
    e, w = data['employer'], data['worker']
    paragraph('SHRAMSAATHI AI', 12)
    paragraph('Employment & unpaid wage statement', 24)
    paragraph('Your Voice. Your Work. Your Rights.')
    paragraph(f"Generated {data['generated_at']} (Asia/Kolkata)", 9)
    paragraph('Single-user fictional demonstration. This document contains self-reported employment information. It is not independently verified legal evidence, legal advice or a finding of liability. No complaint has been submitted. Wage recovery and legal outcomes are not guaranteed.', 9)
    heading('Worker and employer')
    paragraph(f"Worker: {w['name']} · {w['location']}\nPreferred language: {w['preferred_language']}\nEmployer: {e['name']}\nLocation: {e['location']}\nContact: {e['optional_contact'] or 'Not supplied'}\nEmployment period: {data['dates']}")
    paragraph('\n'.join(f'{label}: {money(e[key])}' for label, key in [('Agreed earnings','earned_paise'),('Payments received','received_paise'),('Outstanding wages','outstanding_paise'),('Unapplied credit','credit_paise')]), 12, True)
    heading('Chronological employment records')
    for work in data['works']:
        paragraph(f"{work['work_date']} · Record #{work['id']} v{work['version']}\nHours: {work['hours'] or 'Not stated'} · Type: {work['wage_type']}\nRate: {money(work['rate_paise'])} · Units: {work['quantity']}\nEarned: {money(work['agreed_wage_paise'])} · Allocated: {money(work['allocated_paise'])} · Pending: {money(work['outstanding_paise'])}\nLocation: {work['location'] or 'Not stated'}\nNotes: {work['notes'] or 'None'}", 9)
    if not data['works']: paragraph('No work recorded.')
    heading('Chronological payment history')
    for pay in data['payments']:
        paragraph(f"{pay['payment_date']} · Payment #{pay['id']} · {pay['payment_type']}\nAmount: {money(pay['amount_paise'])} · Credit: {money(pay['credit_paise'])}\nWork reference: {pay['optional_work_entry_id'] or 'Oldest eligible wages first'}", 9)
    if not data['payments']: paragraph('No payments recorded.')
    heading('Witness information')
    paragraph(witness or 'No witness information supplied.')
    heading('Audit integrity')
    audit = data['audit']
    paragraph(f"{'PASS' if audit['valid'] else 'FAIL — investigate before relying on this statement'} · {audit['events']} events checked. SHA-256 chain and current financial snapshots checked at generation.")
    paragraph(f"Chain head: {audit['head'] or 'Unavailable'}", 8)
    paragraph('A privileged attacker able to rewrite the entire database may recompute the chain. This is tamper-evident, not tamper-proof. External anchoring is a future enhancement.', 9)
    heading('Labour assistance in Kerala')
    paragraph('Kerala Labour Commissionerate lists Labour Call Center 1800 42555 214 and office telephone 0471 278 3900. Check the official site for current availability and appropriate next steps.')
    paragraph('Source: https://lc.kerala.gov.in/en · verified 30 November 2026. This application does not provide legal conclusions or automatically send this document.', 9)
    return bytes(pdf.output())
