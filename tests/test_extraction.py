from datetime import datetime
import pytest
from backend.app.services.extraction import extract

STAMP=datetime.fromisoformat('2026-11-30T10:00:00+05:30')
CASES=[
 ('आज मैंने आठ घंटे काम किया, नौ सौ रुपये मजदूरी थी, पाँच सौ मिले।',{'hours':8,'agreed_wage':900,'payment_received':500}),
 ('राजू contractor ने साढ़े पाँच सौ रुपये दिए।',{'employer':'Raju','amount':550}),
 ('मुझे तीन हजार रुपये advance मिले।',{'payment_type':'advance','amount':3000}),
 ('ഇന്ന് എട്ട് മണിക്കൂർ ജോലി ചെയ്തു, കൂലി തൊള്ളായിരം രൂപ, അഞ്ഞൂറ് കിട്ടി.',{'hours':8,'agreed_wage':900,'payment_received':500}),
 ('Innu Raju contractor 600 roopa thannu.',{'employer':'Raju','amount':600}),
 ('ഇന്നലെ ആറു മണിക്കൂർ ജോലി ചെയ്തു.',{'relative_date':'yesterday','hours':6}),
 ('আজ আট ঘণ্টা কাজ করেছি, মজুরি নয়শো টাকা, পাঁচশো পেয়েছি।',{'hours':8,'agreed_wage':900,'payment_received':500}),
 ('রাজু আজ ছয়শো টাকা দিয়েছে।',{'employer':'Raju','amount':600}),
 ('তিন হাজার টাকা অগ্রিম পেয়েছি।',{'payment_type':'advance','amount':3000}),
 ('இன்று எட்டு மணி நேரம் வேலை செய்தேன், கூலி தொள்ளாயிரம் ரூபாய், ஐநூறு கிடைத்தது.',{'hours':8,'agreed_wage':900,'payment_received':500}),
 ('ராஜு இன்று அறுநூறு ரூபாய் கொடுத்தார்.',{'employer':'Raju','amount':600}),
 ('I worked eight hours today at 100 rupees per hour.',{'hours':8,'wage_type':'hourly','rate':100}),
 ('I made twenty pieces at fifty rupees each.',{'wage_type':'piece_rate','quantity':20,'rate':50}),
 ("Raju paid me three thousand rupees for last week's work.",{'employer':'Raju','amount':3000,'allocation':'oldest_first','period_start':'2026-11-23','period_end':'2026-11-29'}),
]
@pytest.mark.parametrize('text,expected',CASES)
def test_language_fixtures(text,expected):
    result=extract(text,STAMP).model_dump()
    for key,value in expected.items(): assert result[key]==value

def test_missing_and_ambiguous():
    x=extract('I worked today',STAMP)
    assert x.rate is None and x.payment_received is None and x.clarification
    x=extract('kal Raju paid 500 rupees',STAMP)
    assert x.date is None and x.relative_date=='ambiguous_kal'

def test_timezone_original_recording():
    assert extract('I worked today',datetime.fromisoformat('2026-11-29T23:45:00+00:00')).date=='2026-11-30'

def test_unknown_alias_and_boundaries():
    employers=[{'id':1,'name':'Raju Contractor','aliases':['Raju']}]
    assert extract('Raju owes me money',STAMP,employers).employer_id==1
    assert extract('Rajubhai paid 500 rupees',STAMP,employers).employer_id is None
    assert extract('Mohan paid me 200 rupees today',STAMP,employers).employer=='Mohan'

def test_negative_and_english_number_composition():
    assert extract('Raju paid minus 500 rupees today',STAMP).amount is None
    assert extract('Raju paid three thousand five hundred rupees today',STAMP).amount==3500

def test_payment_work_date_not_payment_date():
    x=extract("Record a payment of 500 rupees for yesterday's work.",STAMP)
    assert x.date is None and x.period_start=='2026-11-29'
    x=extract('How much money does Mohan owe me?',STAMP)
    assert x.employer=='Mohan' and x.employer_id is None
