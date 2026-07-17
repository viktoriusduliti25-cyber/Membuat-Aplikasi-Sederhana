import webbrowser
from threading import Timer
from app import app

def buka_browser():
    webbrowser.open("http://127.0.0.1:5000")

if __name__ == '__main__':
    Timer(1, buka_browser).start()
    app.run(debug=False)