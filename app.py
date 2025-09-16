from flask import Flask, render_template, request, redirect, url_for, jsonify, send_file
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime
import pandas as pd
from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas
import io

from flask import session
app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///asistencia.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.secret_key = 'asistencia_secret_key_2025'
db = SQLAlchemy(app)

# Modelos
class Empleado(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    nombre = db.Column(db.String(50), nullable=False)
    apellido = db.Column(db.String(50), nullable=False)
    cargo = db.Column(db.String(100), nullable=False)
    registros = db.relationship('Registro', backref='empleado', lazy=True)

class Registro(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    empleado_id = db.Column(db.Integer, db.ForeignKey('empleado.id'), nullable=False)
    fecha = db.Column(db.Date, nullable=False)
    hora_entrada = db.Column(db.Time)
    hora_salida = db.Column(db.Time)

# Precarga de empleados
@app.before_request
def precargar_empleados():
    if Empleado.query.count() == 0:
        empleados = [
            Empleado(nombre='Maria', apellido='Mendoza', cargo='Modista'),
            Empleado(nombre='Heida', apellido='Ramos', cargo='Gerente'),
            Empleado(nombre='Leandro', apellido='Ramos', cargo='Gerente Administrativo Contable'),
            Empleado(nombre='Eliezer', apellido='Zambrano', cargo='Ingeniero en Sistemas'),
        ]
        db.session.bulk_save_objects(empleados)
        db.session.commit()


# Login
@app.route('/login', methods=['GET', 'POST'])
def login():
    error = None
    if request.method == 'POST':
        usuario = request.form.get('usuario')
        clave = request.form.get('clave')
        if usuario == 'admin' and clave == '010901':
            session['usuario'] = usuario
            return redirect(url_for('index'))
        else:
            error = 'Usuario o clave incorrectos.'
            return render_template('login.html', error=error)
    # Si ya está logueado, ir al panel principal
    if session.get('usuario'):
        return redirect(url_for('index'))
    return render_template('login.html', error=error)

@app.route('/')
def index():
    if not session.get('usuario'):
        return redirect(url_for('login'))
    empleados = Empleado.query.all()
    return render_template('index.html', empleados=empleados)

@app.route('/marcar', methods=['POST'])
def marcar():
    empleado_id = request.form['empleado_id']
    tipo = request.form['tipo']
    ahora = datetime.now()
    fecha = ahora.date()
    hora = ahora.time().replace(microsecond=0)
    registro = Registro.query.filter_by(empleado_id=empleado_id, fecha=fecha).first()
    if not registro:
        registro = Registro(empleado_id=empleado_id, fecha=fecha)
        db.session.add(registro)
    if tipo == 'entrada':
        registro.hora_entrada = hora
    elif tipo == 'salida':
        registro.hora_salida = hora
    db.session.commit()
    return jsonify({'success': True, 'hora': hora.strftime('%H:%M:%S')})

@app.route('/historial')
def historial():
    if not session.get('usuario'):
        return redirect(url_for('login'))
    registros = Registro.query.join(Empleado).order_by(Registro.fecha.desc(), Registro.hora_entrada.desc()).all()
    return render_template('historial.html', registros=registros)

@app.route('/exportar/excel')
def exportar_excel():
    if not session.get('usuario'):
        return redirect(url_for('login'))
    registros = Registro.query.join(Empleado).order_by(Registro.fecha.desc(), Registro.hora_entrada.desc()).all()
    data = []
    for r in registros:
        data.append({
            'Nombre': r.empleado.nombre,
            'Apellido': r.empleado.apellido,
            'Cargo': r.empleado.cargo,
            'Fecha': r.fecha.strftime('%d/%m/%Y'),
            'Hora de Entrada': r.hora_entrada.strftime('%H:%M:%S') if r.hora_entrada else '',
            'Hora de Salida': r.hora_salida.strftime('%H:%M:%S') if r.hora_salida else '',
        })
    df = pd.DataFrame(data)
    output = io.BytesIO()
    with pd.ExcelWriter(output, engine='xlsxwriter') as writer:
        df.to_excel(writer, index=False, sheet_name='Asistencia')
    output.seek(0)
    return send_file(output, download_name='historial_asistencia.xlsx', as_attachment=True)

@app.route('/exportar/pdf')
def exportar_pdf():
    if not session.get('usuario'):
        return redirect(url_for('login'))
    registros = Registro.query.join(Empleado).order_by(Registro.fecha.desc(), Registro.hora_entrada.desc()).all()
    buffer = io.BytesIO()
    c = canvas.Canvas(buffer, pagesize=letter)
    c.setFont('Helvetica-Bold', 16)
    c.drawString(50, 750, 'Informe de Asistencia de Empleados')
    c.setFont('Helvetica', 10)
    y = 720
    c.drawString(50, y, 'Nombre')
    c.drawString(120, y, 'Apellido')
    c.drawString(200, y, 'Cargo')
    c.drawString(350, y, 'Fecha')
    c.drawString(420, y, 'Entrada')
    c.drawString(490, y, 'Salida')
    y -= 20
    for r in registros:
        c.drawString(50, y, r.empleado.nombre)
        c.drawString(120, y, r.empleado.apellido)
        c.drawString(200, y, r.empleado.cargo)
        c.drawString(350, y, r.fecha.strftime('%d/%m/%Y'))
        c.drawString(420, y, r.hora_entrada.strftime('%H:%M:%S') if r.hora_entrada else '')
        c.drawString(490, y, r.hora_salida.strftime('%H:%M:%S') if r.hora_salida else '')
        y -= 18
        if y < 50:
            c.showPage()
            y = 750
    c.save()
    buffer.seek(0)
    return send_file(buffer, download_name='historial_asistencia.pdf', as_attachment=True)

@app.route('/logout')
def logout():
    session.pop('usuario', None)
    return redirect(url_for('login'))

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
    app.run(debug=True)
