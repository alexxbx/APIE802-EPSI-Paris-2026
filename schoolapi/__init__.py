import os

from flask import Flask

from .db import close_db, init_db
from .routes import school


def create_app(testconfig=None):
    app = Flask(__name__)
    app.config['DATABASE'] = './db/schoolapi.db'

    # en test on remplace la config (ex : base de données temporaire)
    if testconfig:
        app.config.from_mapping(testconfig)

    # sqlite ne crée pas le dossier tout seul
    os.makedirs(os.path.dirname(os.path.abspath(app.config['DATABASE'])), exist_ok=True)

    app.register_blueprint(school)

    with app.app_context():
        app.teardown_appcontext(close_db)
        init_db()

    @app.get('/')
    def index():
        return {
            "resources": [
                {
                    "uri": "school",
                    "url": "/school",
                    "method": "POST"
                }
            ]
        }

    return app
