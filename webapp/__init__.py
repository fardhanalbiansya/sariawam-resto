"""Sariawam restaurant website application factory."""
import os
from pathlib import Path

from flask import Flask, jsonify, redirect, render_template, request, url_for

from . import services
from .db import ROOT, migrate


def create_app(config=None):
    app = Flask(__name__)
    app.config.from_mapping(DATABASE_PATH=os.environ.get("DATABASE_PATH", str(ROOT / "instance" / "sariawam.sqlite3")))
    if config:
        app.config.update(config)
    db_path = Path(app.config['DATABASE_PATH'])
    if not db_path.is_absolute():
        db_path = ROOT / db_path
    app.config['DATABASE_PATH'] = str(db_path)
    migrate(db_path)

    @app.template_filter('rupiah')
    def rupiah(value):
        return "Rp" + f"{value:,}".replace(",", ".")

    @app.template_filter('food_style')
    def food_style(category):
        return {"Makanan Utama": "rice", "Soup & Salad": "soup", "Dimsum & Siomay": "dimsum",
                "Aneka Pasta": "pasta", "Cemilan": "snack", "Mie": "pasta", "Kopi": "coffee",
                "Non-Kopi": "drink"}.get(category, "rice")

    @app.get('/')
    def home():
        category = request.args.get('category', '')[:80]
        query = request.args.get('q', '').strip()[:120]
        sort = request.args.get('sort', 'variety')
        if sort not in ('variety', 'default', 'price_asc', 'price_desc', 'name'):
            sort = 'variety'
        try:
            page = max(1, int(request.args.get('page', 1)))
        except ValueError:
            page = 1
        total = services.count_menu(db_path, category, query)
        pages = max(1, (total + 7) // 8)
        page = min(page, pages)
        items = services.list_menu(db_path, category, query, sort, limit=8, offset=(page-1)*8)
        def page_url(number):
            return url_for('home', category=category, q=query, sort=sort, page=number) + '#menu'
        return render_template('home.html', items=items, total=total,
                               categories=services.categories(db_path), category=category, query=query,
                               sort=sort, page=page, pages=pages, page_url=page_url,
                               queue=services.queue_status(db_path))

    @app.route('/ticket', methods=['GET', 'POST'])
    def ticket():
        error = None
        if request.method == 'POST':
            try:
                number = services.take_ticket(db_path, request.form.get('customer', ''),
                                              request.form.get('service_type', ''))
                return redirect(url_for('ticket_receipt', number=number))
            except services.BusinessError as exc:
                error = str(exc)
        return render_template('ticket.html', error=error, customer=request.form.get('customer', ''),
                               service_type=request.form.get('service_type', 'Dine-in')), (400 if error else 200)

    @app.get('/ticket/<int:number>')
    def ticket_receipt(number):
        return render_template('receipt.html', number=number)

    @app.get('/api/queue')
    def queue_api():
        return jsonify(services.queue_status(db_path))

    @app.get('/health')
    def health():
        services.queue_status(db_path)
        return jsonify(status='ok')

    @app.errorhandler(404)
    def not_found(error):
        return render_template('error.html', title='Halaman tidak ditemukan',
                               message='Alamat yang Anda buka tidak tersedia.'), 404

    from .commands import register_commands
    register_commands(app, db_path)
    return app
