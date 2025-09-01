from flask import Flask, render_template, request, redirect, url_for, Response
import mysql.connector
import csv
from io import StringIO

app = Flask(__name__)

# Configuration de la connexion MySQL
DB_CONFIG = {
    'host': 'localhost',
    'user': 'root',
    'password': '',  # mets ton mot de passe si nécessaire
    'database': 'restaurant_analytics'
}

# Page d'accueil (menu)
@app.route('/')
def home():
    return render_template('index.html')

@app.route('/formulaire', methods=['GET', 'POST'])
def formulaire():
    message = None
    if request.method == 'POST':
        # Récupération des données du formulaire
        date_vente = request.form['date_vente']
        heure = request.form['heure']
        plat = request.form['plat']
        categorie = request.form['categorie']
        quantite = request.form['quantite']
        prix_unitaire = request.form['prix_unitaire']
        serveur = request.form['serveur']
        mode_paiement = request.form['mode_paiement']

        # ✅ Calcul automatique du total
        total = int(quantite) * float(prix_unitaire)

        # 💾 Connexion MySQL et insertion
        conn = mysql.connector.connect(**DB_CONFIG)
        cursor = conn.cursor()
        cursor.execute("""
            INSERT INTO ventes (date_vente, heure, plat, categorie, quantite, prix_unitaire, total, serveur, mode_paiement)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
        """, (date_vente, heure, plat, categorie, quantite, prix_unitaire, total, serveur, mode_paiement))
        conn.commit()
        conn.close()

        message = "✅ Vente enregistrée avec succès !"

    return render_template("formulaire.html", message=message)

# Page de connexion admin
@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        conn = mysql.connector.connect(**DB_CONFIG)
        cur = conn.cursor()
        cur.execute("SELECT * FROM admin WHERE username=%s AND password=%s", (username, password))
        admin = cur.fetchone()
        conn.close()
        if admin:
            return redirect(url_for('dashboard'))
        else:
            return render_template("login.html", error="❌ Identifiants incorrects")
    return render_template("login.html")

# Page admin : affichage de toutes les ventes
@app.route('/dashboard')
def dashboard():
    conn = mysql.connector.connect(**DB_CONFIG)
    cur = conn.cursor(dictionary=True)
    cur.execute("SELECT * FROM ventes ORDER BY date_vente DESC, heure DESC")
    ventes = cur.fetchall()
    conn.close()
    return render_template("dashboard.html", ventes=ventes)

# Export CSV des ventes
@app.route('/export_csv')
def export_csv():
    conn = mysql.connector.connect(**DB_CONFIG)
    cur = conn.cursor()
    cur.execute("SELECT * FROM ventes")
    rows = cur.fetchall()
    header = [i[0] for i in cur.description]
    conn.close()

    output = StringIO()
    writer = csv.writer(output)
    writer.writerow(header)
    writer.writerows(rows)
    output.seek(0)

    return Response(output, mimetype="text/csv", headers={"Content-Disposition": "attachment;filename=ventes_export.csv"})

@app.route('/dashboard_bi')
def dashboard_bi():
    return render_template('dashboard_bi.html')
if __name__ == '__main__':
    app.run(debug=True)

@app.route('/dashboard_bi')
def dashboard_bi():
    return render_template('dashboard_bi.html')
