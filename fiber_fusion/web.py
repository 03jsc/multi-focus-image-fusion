"""Local read-only result viewer; processing happens before serving."""
import json
from pathlib import Path
from flask import Flask, render_template, send_from_directory


def create_app(output):
    output = Path(output).resolve()
    report = json.loads((output / "report.json").read_text(encoding="utf8"))
    app = Flask(__name__)

    @app.get("/")
    def index():
        return render_template("index.html", report=report)

    @app.get("/results/<path:filename>")
    def result_file(filename):
        return send_from_directory(output, filename)

    return app
