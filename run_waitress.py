from waitress import serve
from ethio_telecom.wsgi import application  # replace with your project name

if __name__ == "__main__":
    serve(application, host="127.0.0.1", port=8000)
