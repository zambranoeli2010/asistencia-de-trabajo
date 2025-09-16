import threading
import webview
import app

def run_flask():
    app.app.run(debug=False, port=5000)

if __name__ == '__main__':
    flask_thread = threading.Thread(target=run_flask)
    flask_thread.daemon = True
    flask_thread.start()
    # Espera a que Flask inicie
    webview.create_window('Control de Asistencia', 'http://127.0.0.1:5000/login', width=900, height=700)
    webview.start()
