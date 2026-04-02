import os
import tempfile
import logging
from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS
from analyzer import analyser_fichier_eml

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = Flask(__name__, static_folder="static", static_url_path='/static')
app.config['MAX_CONTENT_LENGTH'] = 10 * 1024 * 1024  # Limite de taille des fichiers à 10 Mo
CORS(app)

@app.errorhandler(413) # Gestion d’erreur pour les fichiers trop volumineux
def request_entity_too_large(error):
    return jsonify({"result": "File is too large. Maximum allowed size is 10 MB."}), 413

@app.route('/') # Route pour la page d’accueil (index.html)
def index():
    return send_from_directory('', 'index.html')

@app.route('/templates/<path:filename>') # Route pour servir les templates HTML
def serve_templates(filename):
    return send_from_directory('templates', filename)

@app.route('/analyze', methods=['POST']) 
def analyze_email():
    temp_path = None # Initialisation du chemin vers le fichier temporaire
    try:
        if 'emlFile' not in request.files:
            return jsonify({"result": "No file uploaded."}), 400

        file = request.files['emlFile']

        # Création d’un fichier temporaire pour stocker l’email
        with tempfile.NamedTemporaryFile(delete=False, suffix=".eml") as temp_file:
            file.save(temp_file)
            temp_path = temp_file.name
            logger.info(f"Temporary file created: {temp_path}")

        result_text, logs = analyser_fichier_eml(temp_path)
        logger.info("Analysis completed.")

        # Renvoi du résultat et des logs sous forme JSON
        return jsonify({"result": str(result_text), "logs": logs})

    except Exception as e:
        logger.exception("Error during analysis:")
        return jsonify({"result": f"Server error: {e}"}), 500
    
    finally:
        # Nettoyage du fichier temporaire après l’analyse
        if temp_path and os.path.exists(temp_path):
            try:
                os.remove(temp_path)
                logger.info(f"Temporary file deleted: {temp_path}")
            except Exception as e:
                logger.warning(f"Could not delete temporary file: {e}")

if __name__ == '__main__':
    app.run(debug=False) # Lancement du serveur Flask en mode non-débogage