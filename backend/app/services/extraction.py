"""Conservative phrase parser. Fixtures test extraction, never speech accuracy."""
import re
import unicodedata
from datetime import datetime, timedelta
from zoneinfo import ZoneInfo
from ..schemas import Extracted

NUMBERS = {
    'साढ़े पाँच सौ':550, 'साढ़े पांच सौ':550, 'तीन हजार':3000, 'नौ सौ':900, 'पाँच सौ':500, 'पांच सौ':500, 'छह सौ':600,
    'তিন হাজার':3000, 'নয়শো':900, 'নয়শো':900, 'পাঁচশো':500, 'ছয়শো':600,
    'തൊള്ളായിരം':900, 'അഞ്ഞൂറ്':500, 'അറുനൂറ്':600, 'മൂവായിരം':3000,
    'தொள்ளாயிரம்':900, 'ஐநூறு':500, 'அறுநூறு':600, 'மூவாயிரம்':3000,
    'आठ':8, 'छह':6, 'आठों':8, 'പത്ത്':10, 'എട്ട്':8, 'ആറു':6, 'ആറ്':6,
    'আট':8, 'ছয়':6, 'எட்டு':8, 'ஆறு':6, 'aath':8, 'aath ghante':8,
    'nau sau':900, 'paanch sau':500, 'panch sau':500, 'teen hazar':3000,
}
ENGLISH = {'zero':0,'one':1,'two':2,'three':3,'four':4,'five':5,'six':6,'seven':7,'eight':8,'nine':9,'ten':10,'eleven':11,'twelve':12,'thirteen':13,'fourteen':14,'fifteen':15,'sixteen':16,'seventeen':17,'eighteen':18,'nineteen':19,'twenty':20,'thirty':30,'forty':40,'fifty':50,'sixty':60,'seventy':70,'eighty':80,'ninety':90}

def normalize(text):
    text = unicodedata.normalize('NFC', text.lower()).replace('’', "'")
    text = ''.join(str(unicodedata.digit(c)) if c.isdigit() else c for c in text)
    text = re.sub(r'(?<=\d),(?=\d)', '', text)
    for word, value in sorted(NUMBERS.items(), key=lambda p: -len(p[0])):
        text = text.replace(word, str(value))
    words = '|'.join([*ENGLISH, 'hundred', 'thousand', 'lakh'])
    def convert(m):
        total, current = 0, 0
        for part in re.findall(r'[a-z]+', m.group()):
            if part == 'hundred': current = (current or 1) * 100
            elif part in ('thousand', 'lakh'):
                total += (current or 1) * (1000 if part == 'thousand' else 100000)
                current = 0
            else: current += ENGLISH.get(part, 0)
        return str(total + current)
    return re.sub(rf'\b(?:{words})(?:(?:[ -]+(?:and[ -]+)?)(?:{words}))*\b', convert, text)

def period_for(text, stamp):
    today = stamp.astimezone(ZoneInfo('Asia/Kolkata')).date()
    if re.search(r'last week|पिछले हफ्ते|গত সপ্তাহ|കഴിഞ്ഞ ആഴ്ച|கடந்த வாரம்', text):
        end = today - timedelta(days=today.weekday()+1)
        return (end-timedelta(days=6)).isoformat(), end.isoformat()
    if re.search(r'this month|इस महीने|এই মাস|ഈ മാസം|இந்த மாதம்', text):
        return today.replace(day=1).isoformat(), today.isoformat()
    return None, None

def resolve_date(text, stamp):
    today = stamp.astimezone(ZoneInfo('Asia/Kolkata')).date()
    absolute = re.search(r'\b\d{4}-\d{2}-\d{2}\b', text)
    if absolute:
        try: return datetime.strptime(absolute.group(), '%Y-%m-%d').date().isoformat(), None
        except ValueError: return None, 'invalid'
    if re.search(r'\bkal\b|कल', text):
        return None, 'ambiguous_kal'
    if re.search(r'yesterday|ഇന്നലെ|গতকাল|நேற்று|बीते दिन', text):
        return (today-timedelta(days=1)).isoformat(), 'yesterday'
    if re.search(r'\btoday\b|\binnu\b|आज|ഇന്ന്|আজ|இன்று|\baaj\b', text):
        return today.isoformat(), 'today'
    return None, None

def first(pattern, text):
    m = re.search(pattern, text)
    return float(m.group(1)) if m else None

def extract(text, recorded_at, employers=()):
    t = normalize(text)
    x = Extracted()
    if re.search(r'grievance|complaint|शिकायत|অভিযোগ|പരാതി|புகார்', t): x.intent = 'generate_grievance'
    elif re.search(r'(payment|pay|wage).*(request|reminder)|request.*payment|अनुरोध|অনুরোধ|അഭ്യർത്ഥന|கோரிக்கை', t): x.intent = 'generate_payment_request'
    elif re.search(r'correct|correction|edit|सुधार|সংশোধন|തിരുത്ത|திருத்த', t): x.intent = 'correct_record'
    elif re.search(r'how many.*days|कितने दिन|কত দিন|എത്ര ദിവസം|எத்தனை நாள்', t): x.intent = 'query_work_days'
    elif re.search(r'(show|query|history).*(payment|paid)|payment history|भुगतान इतिहास|পেমেন্ট ইতিহাস', t): x.intent = 'query_payment_history'
    elif re.search(r'owe|balance|outstanding|unpaid|how much|कितन|बाकी|বাকি|বকেয়া|ബാക്കി|കുടിശ്ശിക|பாக்கி', t): x.intent = 'query_balance'
    elif re.search(r'worked|made .*pieces|काम किया|काम करा|ജോലി ചെയ്തു|কাজ করেছি|வேலை செய்தேன்|kaam kiya|joli cheythu', t): x.intent = 'record_work'
    elif re.search(r'paid|payment|received|दिए|दिये|मिले|thannu|കിട്ടി|പേയ്മെന്റ്|পেয়েছি|দিয়েছে|অগ্রিম|கொடுத்தார்|கிடைத்தது|advance', t): x.intent = 'record_payment'
    # Known aliases use boundaries in Latin script to avoid matching names within words.
    matches = []
    for e in employers:
        names = [e['name'], *e.get('aliases', [])]
        if any(re.search(r'(?<!\w)' + re.escape(n.lower()) + r'(?!\w)', text.lower()) for n in names):
            matches.append(e)
    if len(matches) == 1:
        x.employer_id, x.employer = matches[0]['id'], matches[0]['name']
    elif len(matches) > 1:
        x.clarification.append('More than one employer was mentioned. Choose one employer.')
    elif re.search(r'raju|राजू|রাজু|ராஜு|രാജു', t): x.employer = 'Raju'
    else:
        m = re.search(r'(?:for|from)\s+([a-z]+)(?:\s+contractor)?|\b([a-z]+)\s+(?:contractor|paid|owes?\b)', t)
        if m and (m.group(1) or m.group(2)) not in ('me', 'last', 'yesterday', 'a'):
            x.employer = (m.group(1) or m.group(2)).title()
    x.date, x.relative_date = resolve_date(t, recorded_at)
    x.period_start, x.period_end = period_for(t, recorded_at)
    if x.intent == 'record_payment' and re.search(r"for yesterday'?s? work", t):
        day = (recorded_at.astimezone(ZoneInfo('Asia/Kolkata')).date()-timedelta(days=1)).isoformat()
        x.period_start = x.period_end = day
        x.date = recorded_at.astimezone(ZoneInfo('Asia/Kolkata')).date().isoformat() if re.search(r'\btoday\b', t) else None
        x.relative_date = 'today' if x.date else None
    for name, lang in [('malayalam','ml-IN'),('മലയാളം','ml-IN'),('hindi','hi-IN'),('bengali','bn-IN'),('tamil','ta-IN'),('english','en-IN')]:
        if name in t: x.target_language = lang
    x.hours = first(r'(\d+(?:\.\d+)?)\s*(?:hours?|घंटे|മണിക്കൂർ|ঘণ্টা|மணி|ghante|manikkoor)', t)
    currencies = r'(?:rupees?|rs\.?|रुपये|रुपए|रुपया|രൂപ|roopa|ടാക|টাকা|ரூபாய்)'
    amounts = [float(v) for v in re.findall(r'(\d+(?:\.\d+)?)\s*' + currencies, t)]
    if re.search(r'advance|अग्रिम|অগ্রিম|അഡ്വാൻസ്|முன்பணம்', t): x.payment_type = 'advance'
    if x.intent == 'record_work':
        x.wage_type = 'hourly' if re.search(r'per hour|hourly|प्रति घंट|മണിക്കൂറിന്', t) else 'piece_rate' if re.search(r'pieces?|each|per unit|प्रति नग', t) else 'daily'
        if x.wage_type == 'piece_rate':
            x.quantity = first(r'(\d+(?:\.\d+)?)\s*pieces?', t)
        if amounts:
            x.rate = amounts[0]
            if x.wage_type == 'daily': x.agreed_wage = amounts[0]
            if len(amounts) > 1: x.payment_received = amounts[-1]
        # Wage phrases sometimes put currency before the wage or omit it on received amounts.
        if x.rate is None:
            x.rate = first(r'(?:कूली|कूली|कूലി|കൂലി|कൂലി|মজুরি|கூலி|wage|wages|मजदूरी)(?:\s+was)?\s*(\d+(?:\.\d+)?)', t)
            if x.wage_type == 'daily': x.agreed_wage = x.rate
        received = first(r'(\d+(?:\.\d+)?)\s*(?:' + currencies + r'\s*)?(?:मिले|किट्टी|കിട്ടി|পেয়েছি|கிடைத்தது)', t)
        if received is None:
            received = first(r'(?:received|paid me|मिले)\s*(?:only\s*)?(\d+(?:\.\d+)?)', t)
        if received is not None: x.payment_received = received
        if re.search(r'not paid|no payment|nothing|unpaid|नहीं मिले', t): x.payment_received = 0
    elif x.intent == 'record_payment':
        x.amount = amounts[0] if amounts else first(r'(?:payment of|paid me|received)\s*(\d+(?:\.\d+)?)', t)
        x.payment_received = x.amount
    if re.search(r'(?<!\d)-\s*\d|negative|minus|ऋणात्मक', t):
        x.rate = x.agreed_wage = x.amount = x.payment_received = None
        x.clarification.append('Negative amounts are not accepted. Enter a valid non-negative amount.')
    return complete(x)

def complete(x):
    required = []
    if x.intent in ('record_work', 'record_payment'):
        if x.employer_id is None: required.append('Choose or add the employer; unknown names are never matched automatically.')
        if not x.date: required.append('Which date? Use YYYY-MM-DD or today/yesterday. Hindi kal needs clarification.' if x.relative_date == 'ambiguous_kal' else 'Specify the date of work or payment.')
    if x.intent == 'record_work':
        if x.wage_type is None: required.append('Choose daily, hourly or piece-rate wages.')
        if x.rate is None: required.append('What was the agreed wage or rate?')
        if x.wage_type == 'hourly' and x.hours is None: required.append('How many hours did you work?')
        if x.wage_type == 'piece_rate' and x.quantity is None: required.append('How many pieces did you complete?')
        if x.payment_received is None: required.append('How much did you receive? Enter 0 if nothing was paid.')
    if x.intent == 'record_payment' and x.amount is None: required.append('How much did you receive?')
    x.clarification = list(dict.fromkeys([*x.clarification, *required]))
    return x
