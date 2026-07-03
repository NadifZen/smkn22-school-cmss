from flask import Flask, render_template, request, redirect, session
from flask_sqlalchemy import SQLAlchemy
from werkzeug.utils import secure_filename
import os
from flask import request, redirect

app = Flask(__name__)

# =====================
# KONFIGURASI
# =====================

app.secret_key = "admin123"

UPLOAD_FOLDER = "static/uploads"

app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER

app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///sekolah.db"
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

os.makedirs(UPLOAD_FOLDER, exist_ok=True)

db = SQLAlchemy(app)

# =====================
# DATABASE
# =====================

class PPDB(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    nama = db.Column(db.String(100))
    nisn = db.Column(db.String(50))
    asal_sekolah = db.Column(db.String(100))
    jurusan = db.Column(db.String(100))
    alamat = db.Column(db.Text)
    whatsapp = db.Column(db.String(20))


class Berita(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    judul = db.Column(db.String(200))
    isi = db.Column(db.Text)


class Galeri(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    judul = db.Column(db.String(100))
    gambar = db.Column(db.String(100))

class Eskul(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    nama = db.Column(db.String(100))
    pembina = db.Column(db.String(100))
    deskripsi = db.Column(db.Text)
    gambar = db.Column(db.String(200))


# =====================
# ROUTES
# =====================

@app.route("/")
def home():
    berita = Berita.query.all()
    return render_template("index.html", berita=berita)


@app.route("/berita")
def berita():
    data = Berita.query.all()
    return render_template("berita.html", data=data)

@app.route("/edit_berita/<int:id>", methods=["GET", "POST"])
def edit_berita(id):

    berita = Berita.query.get_or_404(id)

    if request.method == "POST":

        berita.judul = request.form["judul"]
        berita.isi = request.form["isi"]

        db.session.commit()

        return redirect("/berita")

    return render_template(
        "edit_berita.html",
        berita=berita
    )

@app.route("/hapus_berita/<int:id>")
def hapus_berita(id):

    berita = Berita.query.get_or_404(id)

    db.session.delete(berita)
    db.session.commit()

    return redirect("/berita")

@app.route("/tambah-berita", methods=["GET", "POST"])
def tambah_berita():

    if request.method == "POST":

        berita = Berita(
            judul=request.form["judul"],
            isi=request.form["isi"]
        )

        db.session.add(berita)
        db.session.commit()

        return redirect("/dashboard")

    return render_template("tambah_berita.html")


@app.route("/profil")
def profil():
    return render_template("profil.html")


@app.route("/galeri")
def galeri():
    data = Galeri.query.all()
    return render_template("galeri.html", data=data)

@app.route('/hapus_galeri/<int:id>')
def hapus_galeri(id):
    foto = Galeri.query.get_or_404(id)

    db.session.delete(foto)
    db.session.commit()

    return redirect('/galeri')

@app.route('/edit_galeri/<int:id>', methods=['GET', 'POST'])
def edit_galeri(id):
    foto = Galeri.query.get_or_404(id)

    if request.method == 'POST':

        foto.judul = request.form['judul']

        file = request.files.get('gambar')

        if file and file.filename:
            filename = secure_filename(file.filename)

            file.save(
                os.path.join(
                    app.config['UPLOAD_FOLDER'],
                    filename
                )
            )

            foto.gambar = filename

        db.session.commit()

        return redirect('/galeri')

    return render_template(
        'edit_galeri.html',
        foto=foto
    )

@app.route("/ppdb", methods=["GET", "POST"])
def ppdb():

    if request.method == "POST":

        data = PPDB(
            nama=request.form["nama"],
            nisn=request.form["nisn"],
            asal_sekolah=request.form["asal_sekolah"],
            jurusan=request.form["jurusan"],
            alamat=request.form["alamat"],
            whatsapp=request.form["whatsapp"]
        )

        db.session.add(data)
        db.session.commit()

        return redirect("/")

    return render_template("ppdb.html")


@app.route("/login", methods=["GET", "POST"])
def login():

    if request.method == "POST":

        username = request.form["username"]
        password = request.form["password"]

        if username == "admin" and password == "admin123":

            session["login"] = True

            return redirect("/dashboard")

    return render_template("login.html")


@app.route("/dashboard")
def dashboard():

    if not session.get("login"):
        return redirect("/login")

    jumlah_ppdb = PPDB.query.count()
    jumlah_berita = Berita.query.count()

    return render_template(
        "dashboard.html",
        jumlah_ppdb=jumlah_ppdb,
        jumlah_berita=jumlah_berita
    )


# =====================
# TAMBAH GALERI
# =====================

@app.route("/tambah_galeri", methods=["POST"])
def tambah_galeri():

    judul = request.form["judul"]
    file = request.files["gambar"]

    nama_file = ""

    if file and file.filename:
        nama_file = secure_filename(file.filename)
        file.save(
            os.path.join(
                app.config["UPLOAD_FOLDER"],
                nama_file
            )
        )

    galeri = Galeri(
        judul=judul,
        gambar=nama_file
    )

    db.session.add(galeri)
    db.session.commit()

    return redirect("/galeri")

@app.route("/data-pendaftar")
def data_pendaftar():

    data = PPDB.query.all()

    return render_template(
        "data_pendaftar.html",
        data=data
    )

@app.route("/eskul")
def eskul():
    data = Eskul.query.all()
    return render_template("eskul.html", data=data)

@app.route("/tambah_eskul", methods=["POST"])
def tambah_eskul():

    nama = request.form["nama"]
    pembina = request.form["pembina"]
    deskripsi = request.form["deskripsi"]

    file = request.files["gambar"]

    nama_file = ""

    if file and file.filename:
        nama_file = secure_filename(file.filename)

        file.save(
            os.path.join(
                app.config["UPLOAD_FOLDER"],
                nama_file
            )
        )

    data = Eskul(
        nama=nama,
        pembina=pembina,
        deskripsi=deskripsi,
        gambar=nama_file
    )

    db.session.add(data)
    db.session.commit()

    return redirect("/eskul")

@app.route('/edit_eskul/<int:id>', methods=['GET', 'POST'])
def edit_eskul(id):
    data = Eskul.query.get_or_404(id)

    if request.method == 'POST':
        data.nama = request.form['nama']
        data.pembina = request.form['pembina']
        data.deskripsi = request.form['deskripsi']

        file = request.files['gambar']

        if file and file.filename != "":
            filename = secure_filename(file.filename)
            file.save(os.path.join(app.config['UPLOAD_FOLDER'], filename))
            data.gambar = filename

        db.session.commit()

        return redirect('/eskul')

    return render_template('edit_eskul.html', data=data)

@app.route('/hapus_eskul/<int:id>')
def hapus_eskul(id):
    data = Eskul.query.get_or_404(id)

    db.session.delete(data)
    db.session.commit()

    return redirect('/eskul')

@app.route("/logout")
def logout():
    session.clear()
    return redirect("/")


# =====================
# MAIN
# =====================

if __name__ == "__main__":

    with app.app_context():
        db.create_all()

    app.run(debug=True)