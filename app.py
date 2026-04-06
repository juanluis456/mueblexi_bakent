from flask import Flask, request, jsonify
from flask_cors import CORS
from werkzeug.security import generate_password_hash, check_password_hash
from pymongo import MongoClient
import os

app = Flask(__name__)
CORS(app) # Importante para que Ionic se conecte sin bloqueos

# 1. CONEXIÓN A MONGO (Mueblexi DB)
client = MongoClient('mongodb+srv://admin_mueblexi:16JUAN18RAUL@cluster0.lqodd.mongodb.net/?appName=Cluster0')
db = client['mueblexi_db']
usuarios = db['usuarios']
productos = db['productos'] # Nueva colección para tu catálogo

# --- RUTA DE LOGIN (Actualizada para tu Home) ---
@app.route('/api/login', methods=['POST'])
def login():
    try:
        datos = request.get_json(force=True)
        # Cambiamos 'correo' por 'username' para que coincida con tu Home.page.ts
        usuario_recibido = datos.get('username') 
        password_recibida = datos.get('password')

        # Buscamos por nombre de usuario o correo
        usuario_encontrado = usuarios.find_one({"username": usuario_recibido})
        
        if not usuario_encontrado:
            return jsonify({"error": "Usuario no encontrado"}), 404
        
        if check_password_hash(usuario_encontrado['password'], password_recibida):
            return jsonify({
                "status": "ok", 
                "mensaje": "Bienvenido a Mueblexi",
                "rol": usuario_encontrado.get('rol', 'cliente')
            }), 200
        else:
            return jsonify({"error": "Contraseña incorrecta"}), 401
    except Exception as e:
        return jsonify({"error": str(e)}), 500

# --- RUTA DE REGISTRO ---
@app.route('/api/register', methods=['POST'])
def register():
    try:
        datos = request.get_json(force=True)
        username = datos.get('username')
        password = datos.get('password')
        rol = datos.get('rol', 'cliente') 
        
        if usuarios.find_one({"username": username}):
            return jsonify({"error": "El nombre de usuario ya existe"}), 400

        password_encriptada = generate_password_hash(password)
        usuarios.insert_one({
            "username": username,
            "password": password_encriptada,
            "rol": rol
        })
        
        return jsonify({"mensaje": "Cuenta de Mueblexi creada"}), 201
    except Exception as e:
        return jsonify({"error": str(e)}), 500

# --- RUTA PARA EL CATÁLOGO DE MUEBLES ---
# RUTA PARA OBTENER TODOS LOS PRODUCTOS
@app.route('/api/productos', methods=['GET'])
def obtener_productos():
    try:
        # Buscamos todos los productos en la base de datos
        productos_db = list(db.productos.find())
        
        # Formateamos los datos para que Ionic los entienda bien
        productos_limpios = []
        for p in productos_db:
            productos_limpios.append({
                "id": str(p['_id']), # Convertimos el ID raro de Mongo a texto
                "nombre": p.get('nombre'),
                "descripcion": p.get('descripcion'),
                "precio": p.get('precio'),
                "imagen": p.get('imagen'),
                "categoria": p.get('categoria')
            })
            
        return jsonify(productos_limpios), 200
    except Exception as e:
        return jsonify({"error": str(e)}), 500
if __name__ == '__main__':
    # Le decimos: "Usa el puerto que te dé internet, o si estoy en mi compu, usa el 5001"
    puerto = int(os.environ.get("PORT", 5001))
    app.run(host='0.0.0.0', port=puerto, debug=True)