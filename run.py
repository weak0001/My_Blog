import os
from factory import create_app

app = create_app(os.environ.get('FLASK_CONFIG') or 'default')

if __name__ == '__main__':
    app.run(debug=False, host='0.0.0.0', port=8000)
