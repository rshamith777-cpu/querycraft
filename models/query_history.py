from datetime import datetime
from extensions import db

class QueryHistory(db.Model):
    __tablename__ = "query_history"
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, nullable=True)
    user_email = db.Column(db.String(120), nullable=True)
    question = db.Column(db.Text, nullable=False)
    sql = db.Column(db.Text, nullable=False)
    result_preview = db.Column(db.Text, nullable=True)  # store JSON preview
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
