import os
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo
from jinja2 import Environment, FileSystemLoader, select_autoescape
from .ledger import ledger, employer, verify
from .integrations import sarvam

TEMPLATES = {
 'en-IN': 'Hello {employer}. {worker}According to my records for {dates}, INR {amount} remains unpaid. Please check the records and arrange payment. Thank you.',
 'hi-IN': 'नमस्ते {employer}। {worker}{dates} के मेरे काम के रिकॉर्ड के अनुसार INR {amount} का भुगतान बाकी है। कृपया रिकॉर्ड जाँचकर भुगतान करें। धन्यवाद।',
 'bn-IN': 'নমস্কার {employer}। {worker}{dates} সময়ের আমার কাজের হিসাব অনুযায়ী INR {amount} বকেয়া আছে। অনুগ্রহ করে হিসাব দেখে টাকা পরিশোধ করুন। ধন্যবাদ।',
 'ml-IN': 'നമസ്കാരം {employer}. {worker}{dates} കാലയളവിലെ എന്റെ ജോലി രേഖകൾ പ്രകാരം INR {amount} കൂലി ബാക്കിയുണ്ട്. ദയവായി കണക്കുകൾ പരിശോധിച്ച് തുക നൽകുക. നന്ദി.',
 'ta-IN': 'வணக்கம் {employer}. {worker}{dates} காலத்திற்கான என் வேலைப் பதிவுகளின்படி INR {amount} நிலுவையில் உள்ளது. தயவுசெய்து கணக்கைச் சரிபார்த்து பணம் வழங்கவும். நன்றி.'
}
NAME_PREFIX = {'en-IN':'My name is {name}. ', 'hi-IN':'मेरा नाम {name} है। ', 'bn-IN':'আমার নাম {name}। ', 'ml-IN':'എന്റെ പേര് {name}. ', 'ta-IN':'என் பெயர் {name}. '}

def report_data(db, eid):
    employer(db, eid)
    data = ledger(db)
    e = next(e for e in data['employers'] if e['id'] == eid)
    works = sorted([w for w in data['work_entries'] if w['employer_id'] == eid], key=lambda w: (w['work_date'], w['id']))
    payments = sorted([p for p in data['payments'] if p['employer_id'] == eid], key=lambda p: (p['payment_date'], p['id']))
    dates = f"{works[0]['work_date']} – {works[-1]['work_date']}" if works else 'No recorded work dates'
    return {'worker': data['worker'], 'employer': e, 'works': works, 'payments': payments, 'dates': dates, 'amount': f"{e['outstanding_paise']/100:,.2f}", 'audit': verify(db), 'generated_at': datetime.now(ZoneInfo('Asia/Kolkata')).isoformat(timespec='seconds')}

async def payment_request(db, request):
    data = report_data(db, request.employer_id)
    args = {'employer': data['employer']['name'], 'dates': data['dates'], 'amount': data['amount'], 'worker': NAME_PREFIX[request.language].format(name=data['worker']['name']) if request.include_worker_name else ''}
    text = TEMPLATES[request.language].format(**args)
    source, warning = 'Predefined multilingual template', None
    if os.getenv('SARVAM_API_KEY') and request.language != 'en-IN':
        # Protect monetary facts and proper names from translation with strict placeholders.
        original = TEMPLATES['en-IN'].format(employer='EMPLOYER_TOKEN', dates='DATES_TOKEN', amount='AMOUNT_TOKEN', worker='My name is WORKER_TOKEN. ' if request.include_worker_name else '')
        try:
            result = await sarvam('/translate', payload={'input': original, 'source_language_code': 'en-IN', 'target_language_code': request.language, 'model': os.getenv('SARVAM_TRANSLATE_MODEL', 'mayura:v1'), 'mode': 'formal', 'numerals_format': 'international'})
            translated = result['translated_text']
            tokens = {'EMPLOYER_TOKEN':args['employer'], 'DATES_TOKEN':args['dates'], 'AMOUNT_TOKEN':args['amount']}
            if request.include_worker_name: tokens['WORKER_TOKEN'] = data['worker']['name']
            if any(translated.count(token) != 1 for token in tokens): raise ValueError('Protected facts changed')
            for token, value in tokens.items(): translated = translated.replace(token, value)
            text, source = translated, 'Sarvam translation with protected facts'
        except Exception:
            warning = 'Translation unavailable or protected facts changed. Predefined template used.'
    return {'text': text, 'language': request.language, 'source': source, 'warning': warning, 'outstanding_paise': data['employer']['outstanding_paise'], 'dates': data['dates']}

def grievance(db, request):
    if os.getenv('PDF_RENDERER') == 'fpdf':
        from .serverless_pdf import render_grievance
        return render_grievance(report_data(db, request.employer_id), request.witness)
    from weasyprint import HTML
    data = report_data(db, request.employer_id)
    data['witness'] = request.witness
    env = Environment(loader=FileSystemLoader(Path(__file__).parent.parent / 'templates'), autoescape=select_autoescape(['html']))
    env.filters['money'] = lambda p: f'INR {p/100:,.2f}'
    html = env.get_template('grievance.html').render(**data)
    # No remote resources: report fields are escaped, and URL fetches are disabled.
    def no_fetch(url, **kwargs):
        raise ValueError('External resources are disabled')
    return HTML(string=html, url_fetcher=no_fetch).write_pdf()
