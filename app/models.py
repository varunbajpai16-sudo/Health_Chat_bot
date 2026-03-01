from datetime import datetime
from . import DB


class User(DB.Model):
    id = DB.Column(DB.Integer, primary_key=True)
    username = DB.Column(DB.String(80), unique=True, nullable=False)
    password = DB.Column(DB.String(200), nullable=False)  # store hashed password in production
    created_at = DB.Column(DB.DateTime, default=datetime.utcnow)

    def __repr__(self):
        return f"<User {self.username}>"

class Disease(DB.Model):
    id = DB.Column(DB.Integer, primary_key=True)
    name = DB.Column(DB.String(120), unique=True, nullable=False)
    common_name = DB.Column(DB.String(120), nullable=True)
    search_keywords = DB.Column(DB.Text, nullable=True)  # New field for better search
    symptoms = DB.Column(DB.Text, nullable=True)
    prevention = DB.Column(DB.Text, nullable=True)
    treatment = DB.Column(DB.Text, nullable=True)
    created_at = DB.Column(DB.DateTime, default=datetime.utcnow)
    updated_at = DB.Column(DB.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    def __repr__(self):
        return f"<Disease {self.name}>"

    def to_dict(self):
        return {
            'id': self.id,
            'name': self.name,
            'common_name': self.common_name,
            'symptoms': self.symptoms,
            'prevention': self.prevention,
            'treatment': self.treatment,
            'search_keywords': self.search_keywords
        }
    
    @classmethod
    def search(cls, query):
        """Enhanced search method"""
        query = query.lower().strip()
        return cls.query.filter(
            (cls.name.ilike(f"%{query}%")) |
            (cls.common_name.ilike(f"%{query}%")) |
            (cls.search_keywords.ilike(f"%{query}%")) |
            (cls.symptoms.ilike(f"%{query}%"))
        ).all()