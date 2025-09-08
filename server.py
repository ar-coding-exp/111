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

#Validation
    existing_user = session.query(User).filter_by(username=username).first()

    if existing_user is not None:
        return "Username already taken"

    new_user = User(username=username, password=password)
    session.add(new_user)
    session.commit()
    #session.refresh(new_user)
    return"register OK", 200

#Login
@app.post("/api/login")
def login():
    data = request.get_json()
    username = data.get("username")
    password = data.get("password")

    if not username or not password:
        return jsonify({"message": "Username and password required"}), 400

    user = session.query(User).filter_by(username=username).first()

    if user and user.password == password:
        return jsonify({"message": "Login succcessfully"}), 200
        return "testing"

    return jsonify({"message": "Invalid credentials"}), 400
     
    print(data)
    print(username)
    print(password)

    new_user = User(username=username, password=password)
    session.add(new_user)
    session.commit()
    #session.refresh(new_user)
    return"register OK", 20
#Get user by id
@app.get("/api/users/<user_id>")
def get_user():
    user = session.query(User).filter_by(id=user_id).first()

    if not user:
        return jsonify({"error":"User not found"}), 404

    user_data = {"id": user.id, "username": user.username} #Expected expression

#Update a user
@app.put("/api/users/<user_id>")
def update_user(user_id):
    data = request.get_json()
    new_username = data.get("username")
    new_password = data.get("password")

    user = session.query(User).filter_by(id=user_id).first()

    if not user: 
        return jsonify({"error": "User not found"}), 404
    if new_username:
        user.username = new_username  
    if new_password:
        user.password = new_password

    session.commit()
    return jsonify({"message": "User updated successfully"}), 200


# Delete user
@app.delete("/api/users/<user_id>")
def delete_user(user_id):
    user = session.query(User).filter_by(id=user_id).first()

    if not user:
        return jsonify({"message": "User not found"}), 404

    session.delete(user)
    session.commit()
    return jsonify({"message": "User deleted successfully"}), 200

#Expense routes
@app.get("/api/expenses")
def add_expense():
    data = request.get_json()
    title = data.get("title")
    description = data.get("description")
    amount = data.get("amount")
    category = data.get("category")
    user_id = data.get("user_id")

    # Validate category
    allowed_categories = {"Food", "Education", "Entertainment"}

    if category not in allowed_categories:
        return jsonify({"error": f"Invalid category {category}"}), 400

    new_expense = Expense(title=title, description=description, amount=amount, category=category, user_id=user_id)
    session.add(new_expense)
    session.commit()

    return jsonify({"message": "Expense added successfully"}), 201


#Create tables 
Base.metadata.create_all(engine)
#Ensues the server runs only when this script is executed directly
if __name__ == "__main__":
    app.run(debug=True)