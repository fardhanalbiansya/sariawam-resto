"""Restaurant operations shared by the website and cashier commands."""
import sqlite3

from .db import connection


class BusinessError(ValueError):
    pass


def menu_filter(category="", query="", include_archived=False):
    clauses, values = [], []
    if not include_archived:
        clauses.append("active = 1")
    if category:
        clauses.append("category = ?")
        values.append(category)
    if query:
        clauses.append("instr(lower(name), lower(?)) > 0")
        values.append(query)
    where = " WHERE " + " AND ".join(clauses) if clauses else ""
    return where, values


def list_menu(path, category="", query="", sort="default", include_archived=False, limit=None, offset=0):
    where, values = menu_filter(category, query, include_archived)
    order = {"price_asc": "price ASC, id", "price_desc": "price DESC, id",
             "name": "name ASC", "variety": "ROW_NUMBER() OVER (PARTITION BY category ORDER BY id), id"}.get(sort, "id")
    suffix = ""
    if limit is not None:
        suffix = " LIMIT ? OFFSET ?"
        values.extend((limit, offset))
    with connection(path) as db:
        return db.execute(f"SELECT * FROM menu{where} ORDER BY {order}{suffix}", values).fetchall()


def count_menu(path, category="", query=""):
    where, values = menu_filter(category, query)
    with connection(path) as db:
        return db.execute(f"SELECT COUNT(*) FROM menu{where}", values).fetchone()[0]


def categories(path):
    with connection(path) as db:
        return [r[0] for r in db.execute(
            "SELECT category FROM menu WHERE active = 1 GROUP BY category ORDER BY MIN(id)")]


def queue_status(path):
    with connection(path) as db:
        row = db.execute("SELECT MIN(id) AS first, COUNT(*) AS count FROM tickets WHERE status = 'waiting'").fetchone()
        return dict(row)


def take_ticket(path, customer, service_type):
    customer = customer.strip()
    if not customer or len(customer) > 80:
        raise BusinessError("Nama harus berisi 1–80 karakter.")
    if service_type not in ("Dine-in", "Takeaway"):
        raise BusinessError("Pilih jenis layanan yang tersedia.")
    with connection(path) as db:
        return db.execute("INSERT INTO tickets(customer, service_type) VALUES (?, ?)",
                          (customer, service_type)).lastrowid


def first_ticket(path):
    with connection(path) as db:
        return db.execute("SELECT * FROM tickets WHERE status = 'waiting' ORDER BY id LIMIT 1").fetchone()


def save_menu(path, category, name, price, stock, menu_id=None):
    category, name = category.strip(), name.strip()
    if not category or not name or len(category) > 80 or len(name) > 120:
        raise BusinessError("Kategori dan nama wajib diisi dalam batas panjang yang tersedia.")
    if type(price) is not int or type(stock) is not int or price < 0 or stock < 0:
        raise BusinessError("Harga dan stok harus berupa bilangan bulat nonnegatif.")
    try:
        with connection(path) as db:
            if menu_id is None:
                return db.execute("INSERT INTO menu(category, name, price, stock) VALUES (?, ?, ?, ?)",
                                  (category, name, price, stock)).lastrowid
            changed = db.execute("UPDATE menu SET category=?, name=?, price=?, stock=? WHERE id=?",
                                 (category, name, price, stock, menu_id)).rowcount
            if not changed:
                raise BusinessError("Menu tidak ditemukan.")
            return menu_id
    except sqlite3.IntegrityError as exc:
        raise BusinessError("Nama menu sudah digunakan.") from exc


def archive_menu(path, menu_id, active=False):
    with connection(path) as db:
        if not db.execute("UPDATE menu SET active=? WHERE id=?", (int(active), menu_id)).rowcount:
            raise BusinessError("Menu tidak ditemukan.")


def complete_sale(path, ticket_id, quantities):
    """Complete the first ticket and reduce stock together in one transaction."""
    if not quantities or any(type(k) is not int or type(v) is not int or v <= 0
                             for k, v in quantities.items()):
        raise BusinessError("Pesanan harus berisi jumlah menu yang valid.")
    with connection(path) as db:
        db.execute("BEGIN IMMEDIATE")
        first = db.execute("SELECT id FROM tickets WHERE status='waiting' ORDER BY id LIMIT 1").fetchone()
        if not first or first[0] != ticket_id:
            raise BusinessError("Antrean terdepan telah berubah. Muat ulang antrean.")
        lines = []
        for menu_id, quantity in quantities.items():
            item = db.execute("SELECT * FROM menu WHERE id=? AND active=1", (menu_id,)).fetchone()
            if not item or item['stock'] < quantity:
                raise BusinessError("Menu tidak tersedia atau stok tidak mencukupi.")
            lines.append((item, quantity))
        total = sum(item['price'] * qty for item, qty in lines)
        sale_id = db.execute("INSERT INTO sales(ticket_id, total) VALUES (?, ?)",
                             (ticket_id, total)).lastrowid
        for item, quantity in lines:
            db.execute("UPDATE menu SET stock=stock-? WHERE id=?", (quantity, item['id']))
            db.execute("INSERT INTO sale_items(sale_id, menu_id, name, unit_price, quantity) VALUES (?, ?, ?, ?, ?)",
                       (sale_id, item['id'], item['name'], item['price'], quantity))
        db.execute("UPDATE tickets SET status='served' WHERE id=?", (ticket_id,))
        return sale_id, total


def skip_ticket(path, ticket_id):
    """Remove an unplaced order from the queue without deleting its record."""
    with connection(path) as db:
        db.execute("BEGIN IMMEDIATE")
        first = db.execute("SELECT id FROM tickets WHERE status='waiting' ORDER BY id LIMIT 1").fetchone()
        if not first or first[0] != ticket_id:
            raise BusinessError("Antrean terdepan telah berubah.")
        db.execute("UPDATE tickets SET status='served' WHERE id=?", (ticket_id,))
