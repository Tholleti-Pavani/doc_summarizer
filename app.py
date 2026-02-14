from flask import Flask, render_template, request
from summarizer import extract_text, summarize_text

app = Flask(__name__)

@app.route("/", methods=["GET", "POST"])
def index():
    summary = None

    if request.method == "POST":
        file = request.files["file"]
        text = extract_text(file)
        summary = summarize_text(text)

    return render_template("index.html", summary=summary)

if __name__ == "__main__":
    app.run()
# from flask import Flask, render_template, request
# import os
# from summarizer import extract_text, summarize_text
# from dotenv import load_dotenv

# load_dotenv()

# app = Flask(__name__)

# UPLOAD_FOLDER = "uploads"
# os.makedirs(UPLOAD_FOLDER, exist_ok=True)

# @app.route("/", methods=["GET", "POST"])
# def home():
#     summary = ""

#     if request.method == "POST":
#         file = request.files["document"]

#         if file:
#             filepath = os.path.join(UPLOAD_FOLDER, file.filename)
#             file.save(filepath)

#             file_type = file.filename.split(".")[-1].lower()
#             text = extract_text(filepath, file_type)
#             summary = summarize_text(text)

#     return render_template("index.html", summary=summary)

# if __name__ == "__main__":
#     app.run(debug=True)