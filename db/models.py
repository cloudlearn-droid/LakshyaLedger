from sqlalchemy import Column, Integer, String, Float, Date, ForeignKey
from sqlalchemy.orm import relationship
from db import Base


class Category(Base):
    __tablename__ = "categories"

    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String(100), nullable=False)
    type = Column(String(20), nullable=True)  # expense / income

    # A category can have many subcategories
    subcategories = relationship("SubCategory", back_populates="category")


class SubCategory(Base):
    __tablename__ = "subcategories"

    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String, nullable=False)
    category_id = Column(Integer, ForeignKey("categories.id"), nullable=False)

    # Back-reference to parent category
    category = relationship("Category", back_populates="subcategories")


class Transaction(Base):
    __tablename__ = "transactions"

    id = Column(Integer, primary_key=True, autoincrement=True)
    date = Column(Date, nullable=False)
    amount = Column(Float, nullable=False)
    type = Column(String(10), nullable=False)

    # Optional category + subcategory
    category_id = Column(Integer, ForeignKey("categories.id"), nullable=True)
    subcategory_id = Column(Integer, ForeignKey(
        "subcategories.id"), nullable=True)

    payment_method = Column(String(100), nullable=True)
    tags = Column(String(250), nullable=True)
    note = Column(String, nullable=True)

    category = relationship("Category")
    subcategory = relationship("SubCategory")


class Setting(Base):
    __tablename__ = "settings"

    id = Column(Integer, primary_key=True, autoincrement=True)
    key = Column(String(200), nullable=False)
    value = Column(String(500), nullable=True)
