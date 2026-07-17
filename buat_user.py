from pathlib import Path
import sys

project_root = Path(__file__).resolve().parent
sys.path.insert(0, str(project_root))

from werkzeug.security import generate_password_hash
from app import app, db, User

with app.app_context():
    if User.query.filter_by(username='admin').first():
        print("User admin sudah ada. Tidak membuat user baru.")
    else:
        u = User(username='admin', password=generate_password_hash('admin123'))
        db.session.add(u)
        db.session.commit()
        print("User admin berhasil dibuat!")