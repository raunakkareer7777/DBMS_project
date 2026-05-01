from flask import Flask, render_template, request, jsonify
import sqlite3
import os
from datetime import datetime

app = Flask(__name__)

DB_FILE = 'waste_management.db'

def get_db():
    try:
        conn = sqlite3.connect(DB_FILE)
        conn.row_factory = sqlite3.Row
        return conn
    except Exception as e:
        return None

def db_error(msg="Database connection failed"):
    return jsonify({"error": msg}), 500

# ─── STATUS ───────────────────────────────────────────────────────────────────

@app.route('/api/status')
def status():
    conn = get_db()
    if not conn:
        return jsonify({"error": "DB offline"}), 503
    conn.close()
    return jsonify({"ok": True})

# ─── PAGES ───────────────────────────────────────────────────────────────────

@app.route('/')
def index():
    return render_template('index.html')

# ─── DASHBOARD STATS ─────────────────────────────────────────────────────────

@app.route('/api/stats')
def stats():
    conn = get_db()
    if not conn:
        return db_error()
    cur = conn.cursor()
    try:
        cur.execute("SELECT COUNT(*) AS total FROM Household")
        households = cur.fetchone()['total']
        cur.execute("SELECT COUNT(*) AS total FROM WasteCollector")
        collectors = cur.fetchone()['total']
        cur.execute("SELECT COALESCE(SUM(quantity),0) AS total FROM CollectionRecord")
        total_waste = cur.fetchone()['total']
        cur.execute("SELECT COUNT(*) AS total FROM CollectionRecord")
        records = cur.fetchone()['total']
        cur.execute("SELECT COUNT(*) AS total FROM RecyclingCenter")
        centers = cur.fetchone()['total']
        return jsonify({
            "households": households,
            "collectors": collectors,
            "total_waste": float(total_waste),
            "records": records,
            "centers": centers
        })
    except Exception as e:
        return db_error(str(e))
    finally:
        cur.close(); conn.close()

# ─── WASTE BY TYPE ────────────────────────────────────────────────────────────

@app.route('/api/waste-by-type')
def waste_by_type():
    conn = get_db()
    if not conn:
        return db_error()
    cur = conn.cursor()
    try:
        cur.execute("""
            SELECT wt.category, COALESCE(SUM(c.quantity),0) AS total_quantity
            FROM WasteType wt
            LEFT JOIN CollectionRecord c ON c.type_id = wt.type_id
            GROUP BY wt.type_id, wt.category
        """)
        return jsonify([dict(row) for row in cur.fetchall()])
    except Exception as e:
        return db_error(str(e))
    finally:
        cur.close(); conn.close()

# ─── COLLECTOR PERFORMANCE ────────────────────────────────────────────────────

@app.route('/api/collector-performance')
def collector_perf():
    conn = get_db()
    if not conn:
        return db_error()
    cur = conn.cursor()
    try:
        cur.execute("""
            SELECT wc.name, COALESCE(SUM(c.quantity),0) AS total,
                   COUNT(c.collection_id) AS trips
            FROM WasteCollector wc
            LEFT JOIN CollectionRecord c ON c.collector_id = wc.collector_id
            GROUP BY wc.collector_id, wc.name
            ORDER BY total DESC
        """)
        return jsonify([dict(row) for row in cur.fetchall()])
    except Exception as e:
        return db_error(str(e))
    finally:
        cur.close(); conn.close()

# ─── HOUSEHOLDS ───────────────────────────────────────────────────────────────

@app.route('/api/households', methods=['GET'])
def get_households():
    conn = get_db()
    if not conn:
        return db_error()
    cur = conn.cursor()
    try:
        cur.execute("SELECT * FROM Household ORDER BY household_id")
        return jsonify([dict(row) for row in cur.fetchall()])
    except Exception as e:
        return db_error(str(e))
    finally:
        cur.close(); conn.close()

@app.route('/api/households', methods=['POST'])
def add_household():
    data = request.json
    conn = get_db()
    if not conn:
        return db_error()
    cur = conn.cursor()
    try:
        cur.execute("SELECT COALESCE(MAX(household_id),0)+1 FROM Household")
        new_id = cur.fetchone()[0]
        cur.execute(
            "INSERT INTO Household VALUES (?, ?, ?)",
            (new_id, data['address'], data['zone'])
        )
        conn.commit()
        return jsonify({"success": True, "id": new_id})
    except Exception as e:
        conn.rollback()
        return db_error(str(e))
    finally:
        cur.close(); conn.close()

@app.route('/api/households/<int:hid>', methods=['DELETE'])
def delete_household(hid):
    conn = get_db()
    if not conn:
        return db_error()
    cur = conn.cursor()
    try:
        cur.execute("DELETE FROM Household WHERE household_id=?", (hid,))
        conn.commit()
        return jsonify({"success": True})
    except Exception as e:
        conn.rollback()
        return db_error(str(e))
    finally:
        cur.close(); conn.close()

# ─── COLLECTORS ───────────────────────────────────────────────────────────────

@app.route('/api/collectors', methods=['GET'])
def get_collectors():
    conn = get_db()
    if not conn:
        return db_error()
    cur = conn.cursor()
    try:
        cur.execute("SELECT * FROM WasteCollector ORDER BY collector_id")
        return jsonify([dict(row) for row in cur.fetchall()])
    except Exception as e:
        return db_error(str(e))
    finally:
        cur.close(); conn.close()

@app.route('/api/collectors', methods=['POST'])
def add_collector():
    data = request.json
    conn = get_db()
    if not conn:
        return db_error()
    cur = conn.cursor()
    try:
        cur.execute("SELECT COALESCE(MAX(collector_id),0)+1 FROM WasteCollector")
        new_id = cur.fetchone()[0]
        cur.execute(
            "INSERT INTO WasteCollector VALUES (?, ?, ?)",
            (new_id, data['name'], data['contact_no'])
        )
        conn.commit()
        return jsonify({"success": True, "id": new_id})
    except Exception as e:
        conn.rollback()
        return db_error(str(e))
    finally:
        cur.close(); conn.close()

@app.route('/api/collectors/<int:cid>', methods=['DELETE'])
def delete_collector(cid):
    conn = get_db()
    if not conn:
        return db_error()
    cur = conn.cursor()
    try:
        cur.execute("DELETE FROM WasteCollector WHERE collector_id=?", (cid,))
        conn.commit()
        return jsonify({"success": True})
    except Exception as e:
        conn.rollback()
        return db_error(str(e))
    finally:
        cur.close(); conn.close()

# ─── WASTE TYPES ──────────────────────────────────────────────────────────────

@app.route('/api/waste-types', methods=['GET'])
def get_waste_types():
    conn = get_db()
    if not conn:
        return db_error()
    cur = conn.cursor()
    try:
        cur.execute("SELECT * FROM WasteType ORDER BY type_id")
        return jsonify([dict(row) for row in cur.fetchall()])
    except Exception as e:
        return db_error(str(e))
    finally:
        cur.close(); conn.close()

@app.route('/api/waste-types', methods=['POST'])
def add_waste_type():
    data = request.json
    conn = get_db()
    if not conn:
        return db_error()
    cur = conn.cursor()
    try:
        cur.execute("SELECT COALESCE(MAX(type_id),0)+1 FROM WasteType")
        new_id = cur.fetchone()[0]
        cur.execute("INSERT INTO WasteType VALUES (?, ?)", (new_id, data['category']))
        conn.commit()
        return jsonify({"success": True, "id": new_id})
    except Exception as e:
        conn.rollback()
        return db_error(str(e))
    finally:
        cur.close(); conn.close()

@app.route('/api/waste-types/<int:wid>', methods=['DELETE'])
def delete_waste_type(wid):
    conn = get_db()
    if not conn:
        return db_error()
    cur = conn.cursor()
    try:
        cur.execute("DELETE FROM WasteType WHERE type_id=?", (wid,))
        conn.commit()
        return jsonify({"success": True})
    except Exception as e:
        conn.rollback()
        return db_error(str(e))
    finally:
        cur.close(); conn.close()

# ─── RECYCLING CENTERS ────────────────────────────────────────────────────────

@app.route('/api/recycling-centers', methods=['GET'])
def get_centers():
    conn = get_db()
    if not conn:
        return db_error()
    cur = conn.cursor()
    try:
        cur.execute("SELECT * FROM RecyclingCenter ORDER BY center_id")
        return jsonify([dict(row) for row in cur.fetchall()])
    except Exception as e:
        return db_error(str(e))
    finally:
        cur.close(); conn.close()

@app.route('/api/recycling-centers', methods=['POST'])
def add_center():
    data = request.json
    conn = get_db()
    if not conn:
        return db_error()
    cur = conn.cursor()
    try:
        cur.execute("SELECT COALESCE(MAX(center_id),0)+1 FROM RecyclingCenter")
        new_id = cur.fetchone()[0]
        cur.execute(
            "INSERT INTO RecyclingCenter VALUES (?, ?, ?)",
            (new_id, data['location'], data['capacity'])
        )
        conn.commit()
        return jsonify({"success": True, "id": new_id})
    except Exception as e:
        conn.rollback()
        return db_error(str(e))
    finally:
        cur.close(); conn.close()

@app.route('/api/recycling-centers/<int:cid>', methods=['DELETE'])
def delete_center(cid):
    conn = get_db()
    if not conn:
        return db_error()
    cur = conn.cursor()
    try:
        cur.execute("DELETE FROM RecyclingCenter WHERE center_id=?", (cid,))
        conn.commit()
        return jsonify({"success": True})
    except Exception as e:
        conn.rollback()
        return db_error(str(e))
    finally:
        cur.close(); conn.close()

# ─── COLLECTION RECORDS ───────────────────────────────────────────────────────

@app.route('/api/records', methods=['GET'])
def get_records():
    conn = get_db()
    if not conn:
        return db_error()
    cur = conn.cursor()
    try:
        cur.execute("""
            SELECT c.collection_id, h.address, wc.name AS collector,
                   wt.category, c.collection_date,
                   c.quantity, c.household_id, c.collector_id, c.type_id
            FROM CollectionRecord c
            JOIN Household h ON c.household_id = h.household_id
            JOIN WasteCollector wc ON c.collector_id = wc.collector_id
            JOIN WasteType wt ON c.type_id = wt.type_id
            ORDER BY c.collection_date DESC
        """)
        return jsonify([dict(row) for row in cur.fetchall()])
    except Exception as e:
        return db_error(str(e))
    finally:
        cur.close(); conn.close()

@app.route('/api/records', methods=['POST'])
def add_record():
    data = request.json
    if int(data.get('quantity', 0)) <= 0:
        return jsonify({"error": "Quantity must be positive"}), 400
    conn = get_db()
    if not conn:
        return db_error()
    cur = conn.cursor()
    try:
        cur.execute("SELECT COALESCE(MAX(collection_id),0)+1 FROM CollectionRecord")
        new_id = cur.fetchone()[0]
        cur.execute(
            "INSERT INTO CollectionRecord VALUES (?,?,?,?,?,?)",
            (new_id, data['household_id'], data['collector_id'],
             data['type_id'], data['collection_date'], data['quantity'])
        )
        conn.commit()
        return jsonify({"success": True, "id": new_id})
    except Exception as e:
        conn.rollback()
        return db_error(str(e))
    finally:
        cur.close(); conn.close()

@app.route('/api/records/<int:rid>', methods=['DELETE'])
def delete_record(rid):
    conn = get_db()
    if not conn:
        return db_error()
    cur = conn.cursor()
    try:
        cur.execute("DELETE FROM CollectionRecord WHERE collection_id=?", (rid,))
        conn.commit()
        return jsonify({"success": True})
    except Exception as e:
        conn.rollback()
        return db_error(str(e))
    finally:
        cur.close(); conn.close()

# ─── COLLECTION SUMMARY VIEW ──────────────────────────────────────────────────

@app.route('/api/collection-summary')
@app.route('/api/summary')
def collection_summary():
    conn = get_db()
    if not conn:
        return db_error()
    cur = conn.cursor()
    try:
        cur.execute("""
            SELECT h.household_id, h.address, h.zone,
                   COALESCE(SUM(c.quantity),0) AS total_collected
            FROM Household h
            LEFT JOIN CollectionRecord c ON h.household_id = c.household_id
            GROUP BY h.household_id, h.address, h.zone
            ORDER BY total_collected DESC
        """)
        return jsonify([dict(row) for row in cur.fetchall()])
    except Exception as e:
        return db_error(str(e))
    finally:
        cur.close(); conn.close()

# ─── ABOVE AVERAGE RECORDS (Subquery) ────────────────────────────────────────

@app.route('/api/above-average')
def above_average():
    conn = get_db()
    if not conn:
        return db_error()
    cur = conn.cursor()
    try:
        cur.execute("""
            SELECT c.collection_id, h.address, wc.name AS collector,
                   wt.category, c.quantity,
                   c.collection_date
            FROM CollectionRecord c
            JOIN Household h ON c.household_id = h.household_id
            JOIN WasteCollector wc ON c.collector_id = wc.collector_id
            JOIN WasteType wt ON c.type_id = wt.type_id
            WHERE c.quantity > (SELECT AVG(quantity) FROM CollectionRecord)
            ORDER BY c.quantity DESC
        """)
        return jsonify([dict(row) for row in cur.fetchall()])
    except Exception as e:
        return db_error(str(e))
    finally:
        cur.close(); conn.close()

# ─── DB SETUP ─────────────────────────────────────────────────────────────────

@app.route('/api/setup-db', methods=['POST'])
def setup_db():
    conn = get_db()
    if not conn:
        return db_error()
    cur = conn.cursor()
    try:
        cur.execute("""CREATE TABLE IF NOT EXISTS Household (
            household_id INT PRIMARY KEY,
            address VARCHAR(200),
            zone VARCHAR(50)
        )""")
        cur.execute("""CREATE TABLE IF NOT EXISTS WasteCollector (
            collector_id INT PRIMARY KEY,
            name VARCHAR(100),
            contact_no VARCHAR(15)
        )""")
        cur.execute("""CREATE TABLE IF NOT EXISTS WasteType (
            type_id INT PRIMARY KEY,
            category VARCHAR(50)
        )""")
        cur.execute("""CREATE TABLE IF NOT EXISTS RecyclingCenter (
            center_id INT PRIMARY KEY,
            location VARCHAR(100),
            capacity INT
        )""")
        cur.execute("""CREATE TABLE IF NOT EXISTS CollectionRecord (
            collection_id INT PRIMARY KEY,
            household_id INT,
            collector_id INT,
            type_id INT,
            collection_date DATE,
            quantity INT,
            FOREIGN KEY (household_id) REFERENCES Household(household_id),
            FOREIGN KEY (collector_id) REFERENCES WasteCollector(collector_id),
            FOREIGN KEY (type_id) REFERENCES WasteType(type_id)
        )""")
        # Seed data
        cur.execute("SELECT COUNT(*) AS c FROM Household")
        if cur.fetchone()['c'] == 0:
            cur.execute("INSERT INTO Household VALUES (1,'A-101 Green Park','North'),(2,'B-202 Lake View','South'),(3,'C-303 City Center','East')")
            cur.execute("INSERT INTO WasteCollector VALUES (1,'Ramesh','9876543210'),(2,'Suresh','9876543220')")
            cur.execute("INSERT INTO WasteType VALUES (1,'Organic'),(2,'Plastic'),(3,'Metal')")
            cur.execute("INSERT INTO RecyclingCenter VALUES (1,'Industrial Area',500),(2,'Eco Plant',300)")
            cur.execute("INSERT INTO CollectionRecord VALUES (1,1,1,1,DATE('now'),12),(2,2,2,2,DATE('now'),8),(3,3,1,3,DATE('now'),15)")
        conn.commit()
        return jsonify({"success": True, "message": "Database tables created and seeded."})
    except Exception as e:
        conn.rollback()
        return db_error(str(e))
    finally:
        cur.close(); conn.close()

if __name__ == '__main__':
    app.run(debug=True, port=5000)
