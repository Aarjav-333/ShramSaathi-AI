"""Synthetic provider responses: validates failure isolation, never live AI quality."""
import asyncio
import json
from datetime import datetime
import httpx
import pytest
from backend.app.schemas import Transcript
from backend.app.services.extraction import extract
from backend.app.services.integrations import enhanced_extract

@pytest.mark.parametrize('body,status',[(None,200),({},200),({'candidates':[]},200),({'error':'unavailable'},503),({'candidates':[{'content':{'parts':[{'text':'not JSON'}]}}]},200)])
def test_malformed_provider_response_falls_back(monkeypatch,body,status):
    original=httpx.AsyncClient
    transport=httpx.MockTransport(lambda request:httpx.Response(status,json=body))
    monkeypatch.setattr(httpx,'AsyncClient',lambda **kwargs:original(transport=transport,**kwargs))
    monkeypatch.setenv('GEMINI_API_KEY','unit-test-not-real')
    transcript=Transcript(text='I worked eight hours today at 100 rupees per hour.',recorded_at=datetime.fromisoformat('2026-11-30T10:00:00+05:30'))
    fallback=extract(transcript.text,transcript.recorded_at)
    result=asyncio.run(enhanced_extract(transcript,fallback,[]))
    assert result is fallback and result.hours==8 and result.rate==100
    assert 'unavailable or invalid output' in result.warning

def test_unknown_generated_employer_requires_confirmation(monkeypatch):
    original=httpx.AsyncClient
    body={'candidates':[{'content':{'parts':[{'text':json.dumps({'intent':'record_work','employer_id':987,'date':'2020-01-01','rate':900})}]}}]}
    monkeypatch.setattr(httpx,'AsyncClient',lambda **kwargs:original(transport=httpx.MockTransport(lambda request:httpx.Response(200,json=body)),**kwargs))
    monkeypatch.setenv('GEMINI_API_KEY','unit-test-not-real')
    transcript=Transcript(text='I worked today.',recorded_at=datetime.fromisoformat('2026-11-30T10:00:00+05:30'))
    result=asyncio.run(enhanced_extract(transcript,extract(transcript.text,transcript.recorded_at),[]))
    assert result.employer_id is None and result.date=='2026-11-30'
    assert any('employer' in question for question in result.clarification)
