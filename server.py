from flask import Flask,  jsonify, request 
from sqlalchemy import (
    create_engine,
    Column,
    Integer,
    String,
    Float,
    Date,
    ForeignKey,
    Enum,
)
from sqlalchemy.orm import declarative_base, sessionmaker, relationship
from datetime import date

#create app instance 
app = Flask(__name__)

# Database setup
engine = create_engine("sqlite:///budget_manager.db")
Base = declarative_base() #base to define models; all models inherit from this
Session = sessionmaker(bind=engine) #Session factory , prepares sessions 
session = Session() 

#Define models
class User(Base):
    __tablename__ = "users"
    id = Column(Integer, primary_key=True)
    username = Column(String(100), unique=True, nullable=False)
    password = Column(String(30), nullable=False)
    expenses = relationship("Expense", back_populates="user")

class Expense(Base):
    __tablename__ = "expenses"
    id = Column(Integer, primary_key=True)
    title = Column(String(100), unique=True, nullable=False)
    description = Column(String(200))
    amount = Column(Float, nullable=False)
    date = Column(Date, nullable=False, default=date.today)
    category = Column(Enum("Food", "Education", "Entertainment"), nullable=False)
    user_id = Column(Integer, ForeignKey("users.id"))
    user = relationship("User", back_populates="expenses")


#Health check route
@app.get("/api/health")
def health_check():
    return jsonify({"status": "OK"}), 200

    #user routes 
@app.post("/api/register")
def register():
    data = request.get_json()
    username = data.get("username")
    password = data.get("password")
    print(data)
    print(username)
    print(password)

    new_user = User(username=username, password=password)
    session.add(new_user)
    session.commit()
    session.refresh(new_user)
    return"register OK", 201
#Create tables 
Base.metadata.create_all(engine)
#Ensues the server runs only when this script is executed directly
if __name__ == "__main__":
    app.run(debug=True)