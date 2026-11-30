from datetime import date, datetime
from decimal import Decimal
from typing import Literal
from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator

Language = Literal['en-IN', 'hi-IN', 'ml-IN', 'bn-IN', 'ta-IN']
Intent = Literal['record_work', 'record_payment', 'query_balance', 'query_work_days', 'query_payment_history', 'generate_payment_request', 'generate_grievance', 'correct_record', 'help']

class Strict(BaseModel):
    model_config = ConfigDict(extra='forbid', str_strip_whitespace=True)

class Confirmed(Strict):
    confirmed: Literal[True]

class EmployerIn(Strict):
    name: str = Field(min_length=1, max_length=100)
    aliases: list[str] = Field(default_factory=list, max_length=20)
    location: str = Field(default='', max_length=200)
    optional_contact: str = Field(default='', max_length=100)

class WorkIn(Confirmed):
    client_generated_id: str = Field(min_length=8, max_length=100)
    employer_id: int = Field(gt=0)
    work_date: date
    location: str = Field(default='', max_length=200)
    hours: Decimal | None = Field(default=None, gt=0, le=24, decimal_places=2)
    wage_type: Literal['daily', 'hourly', 'piece_rate']
    rate_paise: int = Field(ge=0, le=100000000, strict=True)
    quantity: Decimal = Field(default=Decimal('1'), gt=0, le=100000, decimal_places=2)
    payment_received_paise: int = Field(default=0, ge=0, le=100000000, strict=True)
    notes: str = Field(default='', max_length=2000)
    device_recorded_at: datetime

    @field_validator('device_recorded_at')
    @classmethod
    def timezone_required(cls, value):
        if value.tzinfo is None:
            raise ValueError('Recording timestamp must include a timezone')
        return value

    @model_validator(mode='after')
    def check_wage(self):
        if self.wage_type == 'hourly' and self.hours is None:
            raise ValueError('Hours are required for hourly work')
        if self.wage_type != 'piece_rate' and self.quantity != 1:
            raise ValueError('Quantity applies only to piece-rate work')
        return self

class PaymentIn(Confirmed):
    client_generated_id: str = Field(min_length=8, max_length=100)
    employer_id: int = Field(gt=0)
    amount_paise: int = Field(gt=0, le=100000000, strict=True)
    payment_date: date
    payment_type: Literal['partial', 'advance', 'lump_sum'] = 'partial'
    optional_work_entry_id: int | None = Field(default=None, gt=0)
    period_start: date | None = None
    period_end: date | None = None

    @model_validator(mode='after')
    def period(self):
        if bool(self.period_start) != bool(self.period_end):
            raise ValueError('Both period dates are required')
        if self.period_start and self.period_start > self.period_end:
            raise ValueError('Period start must precede end')
        return self

class Correction(Confirmed):
    expected_version: int = Field(gt=0)
    reason: str = Field(min_length=5, max_length=500)
    rate_paise: int | None = Field(default=None, ge=0, le=100000000, strict=True)
    hours: Decimal | None = Field(default=None, gt=0, le=24, decimal_places=2)
    quantity: Decimal | None = Field(default=None, gt=0, le=100000, decimal_places=2)
    amount_paise: int | None = Field(default=None, ge=0, le=100000000, strict=True)

class Transcript(Strict):
    text: str = Field(min_length=1, max_length=4000)
    language: Language = 'en-IN'
    recorded_at: datetime

    _tz = field_validator('recorded_at')(WorkIn.timezone_required.__func__)

class Extracted(Strict):
    intent: Intent = 'help'
    employer: str | None = Field(default=None, max_length=100)
    employer_id: int | None = None
    date: str | None = None
    relative_date: str | None = None
    hours: float | None = Field(default=None, gt=0, le=24)
    wage_type: Literal['daily', 'hourly', 'piece_rate'] | None = None
    rate: float | None = Field(default=None, ge=0, le=1000000)
    quantity: float | None = Field(default=None, gt=0, le=100000)
    agreed_wage: float | None = Field(default=None, ge=0, le=1000000)
    payment_received: float | None = Field(default=None, ge=0, le=1000000)
    amount: float | None = Field(default=None, ge=0, le=1000000)
    payment_type: Literal['partial', 'advance', 'lump_sum'] = 'partial'
    allocation: str = 'oldest_first'
    period_start: str | None = None
    period_end: str | None = None
    target_language: Language | None = None
    clarification: list[str] = Field(default_factory=list)
    source: str = 'deterministic rules'
    warning: str | None = None

class RequestIn(Strict):
    employer_id: int = Field(gt=0)
    language: Language = 'ml-IN'
    include_worker_name: bool = False

class GrievanceIn(Strict):
    employer_id: int = Field(gt=0)
    witness: str = Field(default='', max_length=1000)

class SpeechIn(Strict):
    text: str = Field(min_length=1, max_length=2500)
    language: Language = 'en-IN'
