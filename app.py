from flask import Flask, request, send_file, render_template_string, redirect, url_for, flash
from werkzeug.utils import secure_filename
import os
from crypto_utils import encrypt_file, decrypt_file

UPLOAD_FOLDER = 'uploads'
ALLOWED_EXTENSIONS = {'txt', 'pdf', 'png', 'jpg', 'jpeg', 'gif'}

app = Flask(__name__)
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
app.secret_key = 'supersecretkey'

HTML_TEMPLATE = '''
<!doctype html>
<title>Secure File Portal</title>
<h1>Upload a File</h1>
<form method=post enctype=multipart/form-data action="/upload">
  <input type=file name=file>
  <input type=submit value=Upload>
</form>

<h1>Available Files</h1>
<ul>
  {% for filename in files %}
    <li>{{ filename }} - <a href="{{ url_for('download_file', filename=filename) }}">Download</a></li>
  {% endfor %}
</ul>
'''

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

@app.route('/')
def index():
    files = os.listdir(app.config['UPLOAD_FOLDER'])
    return render_template_string(HTML_TEMPLATE, files=files)

@app.route('/upload', methods=['POST'])
def upload_file():
    if 'file' not in request.files:
        flash('No file part')
        return redirect('/')
    file = request.files['file']
    if file.filename == '':
        flash('No selected file')
        return redirect('/')
    if file and allowed_file(file.filename):
        filename = secure_filename(file.filename)
        file_data = file.read()
        encrypted_data = encrypt_file(file_data)
        with open(os.path.join(app.config['UPLOAD_FOLDER'], filename), 'wb') as f:
            f.write(encrypted_data)
        flash('File uploaded and encrypted successfully')
    else:
        flash('Invalid file type')
    return redirect('/')

@app.route('/download/<filename>')
def download_file(filename):
    filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
    if not os.path.exists(filepath):
        flash('File not found')
        return redirect('/')
    with open(filepath, 'rb') as f:
        encrypted_data = f.read()
    try:
        decrypted_data = decrypt_file(encrypted_data)
    except Exception as e:
        flash('Decryption failed')
        return redirect('/')
    temp_file = os.path.join(app.config['UPLOAD_FOLDER'], 'temp_' + filename)
    with open(temp_file, 'wb') as f:
        f.write(decrypted_data)
    return send_file(temp_file, as_attachment=True, download_name=filename)

if __name__ == '__main__':
    if not os.path.exists(UPLOAD_FOLDER):
        os.makedirs(UPLOAD_FOLDER)
    app.run(host='0.0.0.0', port=5000, debug=True)
