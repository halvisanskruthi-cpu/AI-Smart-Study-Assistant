import os
# Fix OpenSSL legacy provider loading errors on Windows installations
os.environ['CRYPTOGRAPHY_OPENSSL_NO_LEGACY'] = '1'

from app import create_app

env = os.environ.get('FLASK_ENV', 'development')
app = create_app(env)

if __name__ == '__main__':
    # Starts server on localhost, port 5000
    app.run(host='127.0.0.1', port=5000, debug=True)
