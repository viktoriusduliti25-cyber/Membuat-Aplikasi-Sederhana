from flask import Flask, request, redirect, session, url_for
from flask_sqlalchemy import SQLAlchemy
from datetime import date

app = Flask(__name__)
app.secret_key = 'sikost123'
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///sikost.db'
db = SQLAlchemy(app)

USER = {'username': 'admin', 'password': 'admin'}

class Kamar(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    no = db.Column(db.String(10))
    tipe = db.Column(db.String(20))
    harga = db.Column(db.Integer)

class Penyewa(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    nama = db.Column(db.String(100))
    no_hp = db.Column(db.String(20))
    kamar_id = db.Column(db.Integer)

class Pembayaran(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    penyewa_id = db.Column(db.Integer)
    bulan = db.Column(db.String(20))
    tahun = db.Column(db.Integer)
    jumlah = db.Column(db.Integer)
    status = db.Column(db.String(20), default='Belum Bayar')
    tgl_bayar = db.Column(db.String(20))

with app.app_context():
    db.create_all()

def layout(title, content):
    return f'''
    <!DOCTYPE html>
    <html>
    <head>
        <title>{title}</title>
        <link rel="stylesheet" href="{url_for('static', filename='style.css')}">
    </head>
    <body>
        <div class="container">
            {content}
        </div>
    </body>
    </html>
    '''

@app.route('/', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        if request.form['username'] == USER['username'] and request.form['password'] == USER['password']:
            session['username'] = request.form['username']
            return redirect('/dashboard')
    content = '<h1>Login SIKOST</h1><form method="POST">Username:<br><input name="username"><br>Password:<br><input name="password" type="password"><br><button>Login</button></form>'
    return layout("Login", content)

@app.route('/dashboard')
def dashboard():
    if 'username' not in session: return redirect('/')
    content = f'''
    <h1>Dashboard SIKOST</h1>
    <p>Halo, <b>{session["username"]}</b>!</p>
    <div class="menu">
        <a href="/data_kamar">Data Kamar</a>
        <a href="/data_penyewa">Data Penyewa</a>
        <a href="/pembayaran">Pembayaran</a>
        <a href="/laporan">Laporan</a>
        <a href="/logout">Logout</a>
    </div>
    '''
    return layout("Dashboard", content)

@app.route('/data_kamar', methods=['GET', 'POST'])
def data_kamar():
    if 'username' not in session: return redirect('/')
    if request.method == 'POST':
        db.session.add(Kamar(no=request.form['no_kamar'], tipe=request.form['tipe'], harga=request.form['harga']))
        db.session.commit()
        return redirect('/data_kamar')
    kamar_list = Kamar.query.all()
    tabel = ''.join([f"<tr><td>{k.no}</td><td>{k.tipe}</td><td>Rp {k.harga:,}</td><td><a class='btn-edit' href='/edit_kamar/{k.id}'>Edit</a> | <a class='btn-hapus' href='/hapus_kamar/{k.id}' onclick=\"return confirm('Yakin hapus?')\">Hapus</a></td></tr>" for k in kamar_list])
    content = f'<h1>Data Kamar</h1><form method="POST">No Kamar:<br><input name="no_kamar" required><br>Tipe:<br><input name="tipe" required><br>Harga:<br><input name="harga" type="number" required><br><button>Simpan Kamar</button></form><table><tr><th>No</th><th>Tipe</th><th>Harga</th><th>Aksi</th></tr>{tabel}</table><br><a href="/dashboard">Kembali</a>'
    return layout("Data Kamar", content)

@app.route('/edit_kamar/<int:id>', methods=['GET', 'POST'])
def edit_kamar(id):
    if 'username' not in session: return redirect('/')
    kamar = Kamar.query.get(id)
    if request.method == 'POST':
        kamar.no = request.form['no_kamar']; kamar.tipe = request.form['tipe']; kamar.harga = request.form['harga']
        db.session.commit(); return redirect('/data_kamar')
    content = f'<h1>Edit Kamar</h1><form method="POST">No Kamar:<br><input name="no_kamar" value="{kamar.no}" required><br>Tipe:<br><input name="tipe" value="{kamar.tipe}" required><br>Harga:<br><input name="harga" type="number" value="{kamar.harga}" required><br><button>Update</button></form><br><a href="/data_kamar">Batal</a>'
    return layout("Edit Kamar", content)

@app.route('/hapus_kamar/<int:id>')
def hapus_kamar(id):
    if 'username' not in session: return redirect('/')
    db.session.delete(Kamar.query.get(id)); db.session.commit(); return redirect('/data_kamar')

@app.route('/data_penyewa', methods=['GET', 'POST'])
def data_penyewa():
    if 'username' not in session: return redirect('/')
    if request.method == 'POST':
        db.session.add(Penyewa(nama=request.form['nama'], no_hp=request.form['no_hp'], kamar_id=request.form['kamar_id']))
        db.session.commit(); return redirect('/data_penyewa')
    kamar_list = Kamar.query.all(); penyewa_list = Penyewa.query.all()
    option = ''.join([f"<option value='{k.id}'>{k.no} - {k.tipe} - Rp {k.harga:,}</option>" for k in kamar_list])
    tabel = ''
    for p in penyewa_list:
        kamar = Kamar.query.get(p.kamar_id)
        tabel += f"<tr><td>{p.nama}</td><td>{p.no_hp}</td><td>{kamar.no if kamar else '-'}</td><td>{kamar.tipe if kamar else '-'}</td><td><a class='btn-edit' href='/edit_penyewa/{p.id}'>Edit</a> | <a class='btn-hapus' href='/hapus_penyewa/{p.id}' onclick=\"return confirm('Yakin hapus?')\">Hapus</a></td></tr>"
    content = f'<h1>Data Penyewa</h1><form method="POST">Nama:<br><input name="nama" required><br>No HP:<br><input name="no_hp" required><br>Pilih Kamar:<br><select name="kamar_id">{option}</select><br><button>Simpan Penyewa</button></form><h3>Daftar Penyewa</h3><table><tr><th>Nama</th><th>No HP</th><th>No Kamar</th><th>Tipe</th><th>Aksi</th></tr>{tabel}</table><br><a href="/dashboard">Kembali</a>'
    return layout("Data Penyewa", content)

@app.route('/edit_penyewa/<int:id>', methods=['GET', 'POST'])
def edit_penyewa(id):
    if 'username' not in session: return redirect('/')
    penyewa = Penyewa.query.get(id); kamar_list = Kamar.query.all()
    option = ''.join([f"<option value='{k.id}' {'selected' if k.id == penyewa.kamar_id else ''}>{k.no} - {k.tipe}</option>" for k in kamar_list])
    if request.method == 'POST':
        penyewa.nama = request.form['nama']; penyewa.no_hp = request.form['no_hp']; penyewa.kamar_id = request.form['kamar_id']
        db.session.commit(); return redirect('/data_penyewa')
    content = f'<h1>Edit Penyewa</h1><form method="POST">Nama:<br><input name="nama" value="{penyewa.nama}" required><br>No HP:<br><input name="no_hp" value="{penyewa.no_hp}" required><br>Pilih Kamar:<br><select name="kamar_id">{option}</select><br><button>Update</button></form><br><a href="/data_penyewa">Batal</a>'
    return layout("Edit Penyewa", content)

@app.route('/hapus_penyewa/<int:id>')
def hapus_penyewa(id):
    if 'username' not in session: return redirect('/')
    db.session.delete(Penyewa.query.get(id)); db.session.commit(); return redirect('/data_penyewa')

@app.route('/pembayaran', methods=['GET', 'POST'])
def pembayaran():
    if 'username' not in session: return redirect('/')
    if request.method == 'POST':
        penyewa = Penyewa.query.get(request.form['penyewa_id']); kamar = Kamar.query.get(penyewa.kamar_id)
        db.session.add(Pembayaran(penyewa_id=request.form['penyewa_id'], bulan=request.form['bulan'], tahun=request.form['tahun'], jumlah=kamar.harga))
        db.session.commit()
    penyewa_list = Penyewa.query.all(); pembayaran_list = Pembayaran.query.all()
    option = ''.join([f"<option value='{p.id}'>{p.nama} - Kamar {Kamar.query.get(p.kamar_id).no}</option>" for p in penyewa_list])
    tabel = ''
    for bayar in pembayaran_list:
        penyewa = Penyewa.query.get(bayar.penyewa_id)
        status_class = 'status-lunas' if bayar.status == 'Lunas' else 'status-belum'
        tombol = f"<a href='/bayar/{bayar.id}'>Bayar</a>" if bayar.status == 'Belum Bayar' else '-'
        tabel += f"<tr><td>{penyewa.nama}</td><td>{bayar.bulan} {bayar.tahun}</td><td>Rp {bayar.jumlah:,}</td><td class='{status_class}'>{bayar.status}</td><td>{tombol}</td></tr>"
    content = f'<h1>Data Pembayaran</h1><form method="POST">Pilih Penyewa:<br><select name="penyewa_id">{option}</select><br>Bulan:<br><select name="bulan"><option>Januari</option><option>Februari</option><option>Maret</option><option>April</option><option>Mei</option><option>Juni</option><option>Juli</option><option>Agustus</option><option>September</option><option>Oktober</option><option>November</option><option>Desember</option></select><br>Tahun:<br><input name="tahun" type="number" value="2026" required><br><button>Buat Tagihan</button></form><h3>Daftar Tagihan</h3><table><tr><th>Nama</th><th>Bulan</th><th>Jumlah</th><th>Status</th><th>Aksi</th></tr>{tabel}</table><br><a href="/dashboard">Kembali</a>'
    return layout("Pembayaran", content)

@app.route('/bayar/<int:id>')
def bayar(id):
    if 'username' not in session: return redirect('/')
    bayar = Pembayaran.query.get(id); bayar.status = 'Lunas'; bayar.tgl_bayar = str(date.today())
    db.session.commit(); return redirect('/pembayaran')

@app.route('/laporan')
def laporan():
    if 'username' not in session: return redirect('/')
    kamar_list = Kamar.query.all(); penyewa_list = Penyewa.query.all()
    kamar_terisi_id = [p.kamar_id for p in penyewa_list]
    kamar_kosong = [k for k in kamar_list if k.id not in kamar_terisi_id]
    kamar_terisi = [k for k in kamar_list if k.id in kamar_terisi_id]
    tabel_kosong = ''.join([f"<tr><td>{k.no}</td><td>{k.tipe}</td><td>Rp {k.harga:,}</td></tr>" for k in kamar_kosong])
    tabel_isi = ''.join([f"<tr><td>{k.no}</td><td>{k.tipe}</td><td>{Penyewa.query.filter_by(kamar_id=k.id).first().nama}</td></tr>" for k in kamar_terisi])
    content = f'<h1>Laporan Kamar</h1><h3>Kamar Terisi: {len(kamar_terisi)}</h3><table><tr><th>No Kamar</th><th>Tipe</th><th>Penyewa</th></tr>{tabel_isi}</table><br><h3>Kamar Kosong: {len(kamar_kosong)}</h3><table><tr><th>No Kamar</th><th>Tipe</th><th>Harga</th></tr>{tabel_kosong}</table><br><a href="/dashboard">Kembali</a>'
    return layout("Laporan", content)

@app.route('/logout')
def logout():
    session.clear(); return redirect('/')

if __name__ == '__main__':
    app.run(debug=True)