from fastapi import FastAPI
from pydantic import BaseModel
from utils import hybrid_predict
from database import SessionLocal, Transaction

app = FastAPI()

class TransactionInput(BaseModel):
    features: list

@app.post("/predict")
def predict(transaction: TransactionInput):

    status, risk_score = hybrid_predict(transaction.features)

    db = SessionLocal()
    new_record = Transaction(status=status, risk_score=risk_score)
    db.add(new_record)
    db.commit()
    db.close()

    return {
        "Fraud Status": status,
        "Risk Score": risk_score
    }