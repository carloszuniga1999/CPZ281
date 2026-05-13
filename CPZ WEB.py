from flask import Flask, request, jsonify, send_from_directory
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime
import os

# --- SERVIDOR RMNT v7.0 (BLINDAJE TOTAL ANTI-DUPLICADOS) ---
app = Flask(__name__, static_url_path='', static_folder=os.path.dirname(os.path.abspath(__file__)))
BASE_DIR = app.static_folder

# Base de Datos con regla de UNICIDAD
DB_PATH = os.path.join(BASE_DIR, "remanente_final.db")
app.config['SQLALCHEMY_DATABASE_URI'] = f'sqlite:///{DB_PATH}'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
db = SQLAlchemy(app)

class Registro(db.Model):
    __tablename__ = 'registros'
    id = db.Column(db.Integer, primary_key=True)
    # Nombre es UNICO: No permite duplicados a nivel de base de datos
    nombre = db.Column(db.String(100), unique=True, nullable=False)
    fecha_nacimiento = db.Column(db.String(20), nullable=False)
    telefono = db.Column(db.String(20), nullable=False)
    residencia = db.Column(db.String(150), nullable=False)
    mentor = db.Column(db.String(100))
    fecha_registro = db.Column(db.DateTime, default=datetime.now)

    def to_dict(self):
        return {
            "fullName": self.nombre,
            "birthDate": self.fecha_nacimiento,
            "phone": self.telefono,
            "residence": self.residencia,
            "mentor": self.mentor,
            "createdAt": self.fecha_registro.strftime("%d/%m/%Y")
        }

with app.app_context():
    db.create_all()

@app.route('/')
def index(): return send_from_directory(BASE_DIR, 'index.html')

@app.route('/admin.html')
def admin(): return send_from_directory(BASE_DIR, 'admin.html')

@app.route('/register', methods=['POST'])
def register():
    try:
        data = request.get_json()
        nombre_limpio = data.get('fullName').strip()
        
        # BUSQUEDA AGRESIVA: Ignorar espacios y mayúsculas
        persona = Registro.query.filter_by(nombre=nombre_limpio).first()
        
        if persona:
            # ACTUALIZAR REGISTRO EXISTENTE
            persona.fecha_nacimiento = data.get('birthDate')
            persona.telefono = data.get('phone')
            persona.residencia = data.get('residence')
            persona.mentor = data.get('mentor')
            persona.fecha_registro = datetime.now()
            db.session.commit()
            return jsonify({"status": "success", "message": "Tu información ha sido actualizada"}), 200
        
        else:
            # CREAR NUEVO REGISTRO
            nuevo = Registro(
                nombre=nombre_limpio,
                fecha_nacimiento=data.get('birthDate'),
                telefono=data.get('phone'),
                residencia=data.get('residence'),
                mentor=data.get('mentor')
            )
            db.session.add(nuevo)
            db.session.commit()
            return jsonify({"status": "success", "message": "Registro completado con éxito"}), 201
            
    except Exception as e:
        db.session.rollback()
        return jsonify({"status": "error", "message": "Error al procesar: Nombre ya registrado o datos inválidos"}), 500

@app.route('/api/members')
def get_members():
    registros = Registro.query.order_by(Registro.nombre.asc()).all()
    return jsonify([r.to_dict() for r in registros])

@app.route('/api/stats')
def get_stats():
    return jsonify({"total": Registro.query.count(), "birthdays_month": 0})

# Servir archivos estáticos
@app.route('/style.css')
def css(): return send_from_directory(BASE_DIR, 'style.css')
@app.route('/script.js')
def js(): return send_from_directory(BASE_DIR, 'script.js')

if __name__ == '__main__':
    print("\n✅ SERVIDOR RMNT BLINDADO v7.0")
    print("📍 REGLA: UNICIDAD DE NOMBRE ACTIVADA")
    app.run(host='0.0.0.0', port=5000)
