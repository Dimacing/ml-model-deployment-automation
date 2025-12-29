from pydantic import BaseModel, ConfigDict


class CreditRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    LIMIT_BAL: float
    SEX: float
    EDUCATION: float
    MARRIAGE: float
    AGE: float
    PAY_0: float
    PAY_2: float
    PAY_3: float
    PAY_4: float
    PAY_5: float
    PAY_6: float
    BILL_AMT1: float
    BILL_AMT2: float
    BILL_AMT3: float
    BILL_AMT4: float
    BILL_AMT5: float
    BILL_AMT6: float
    PAY_AMT1: float
    PAY_AMT2: float
    PAY_AMT3: float
    PAY_AMT4: float
    PAY_AMT5: float
    PAY_AMT6: float


class PredictionResponse(BaseModel):
    probability: float
    label: int
