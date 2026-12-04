from datetime import date
from typing import Literal
from pydantic import BaseModel, Field, ConfigDict, field_validator, model_validator
from .policy import MESSAGE, confidential_mark

Role = Literal['editor','reviewer','leader','clerk']
Kind = Literal['decision','notice','proposal','plan']

class Draft(BaseModel):
    model_config = ConfigDict(extra='forbid', str_strip_whitespace=True)
    kind: Kind = 'notice'
    title: str = Field(min_length=1,max_length=250)
    agency: str = Field(min_length=1,max_length=180)
    location: str = Field(default='Hà Nội',min_length=1,max_length=100)
    date: date
    recipient: str = Field(min_length=1,max_length=300)
    body: str = Field(min_length=1,max_length=16000)
    signer: str = Field(default='HIỆU TRƯỞNG',min_length=1,max_length=100)
    @field_validator('title','agency','location','recipient','signer')
    @classmethod
    def single_line(cls,value):
        if '\n' in value or '\r' in value:
            raise ValueError('Trường này phải nằm trên một dòng')
        return value
    @model_validator(mode='after')
    def not_classified(self):
        if confidential_mark([self.title,*self.body.splitlines()]): raise ValueError(MESSAGE)
        return self

class Login(BaseModel):
    role: Role
    password: str = ''

class Transition(BaseModel):
    action: Literal['submit','review','approve','return']
    note: str = Field(default='',max_length=1000)

class Registration(BaseModel):
    document_id: int = Field(gt=0)
    direction: Literal['incoming','outgoing']

class Incoming(BaseModel):
    """Văn bản đến từ cơ quan khác, theo các cột chính của sổ đăng ký văn bản đến."""
    model_config = ConfigDict(extra='forbid', str_strip_whitespace=True)
    sender: str = Field(min_length=1,max_length=180)
    original_number: str = Field(min_length=1,max_length=60)
    issued_on: date
    received_on: date
    subject: str = Field(min_length=1,max_length=500)
    @field_validator('sender','original_number','subject')
    @classmethod
    def single_line(cls,value):
        if '\n' in value or '\r' in value: raise ValueError('Trường này phải nằm trên một dòng')
        return value
    @model_validator(mode='after')
    def consistent(self):
        if self.received_on<self.issued_on: raise ValueError('Ngày đến không thể trước ngày văn bản')
        if confidential_mark([self.subject]): raise ValueError(MESSAGE)
        return self

class Question(BaseModel):
    question: str = Field(min_length=3,max_length=1500)

class Proposal(BaseModel):
    request: str = Field(min_length=3,max_length=1500)
    draft: Draft

class Confirmation(BaseModel):
    token: str = Field(min_length=20,max_length=200)
    confirmed: bool
