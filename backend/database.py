from sqlalchemy import create_engine, Column, Integer, String
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker

engine = create_engine("sqlite:///transactions.db")
Base = declarative_base()
SessionLocal = sessionmaker(bind=engine)

class Transaction(Base):
    __tablename__ = "transactions"

    id = Column(Integer, primary_key=True, index=True)
    status = Column(String)
    risk_score = Column(Integer)

Base.metadata.create_all(bind=engine)