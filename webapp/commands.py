"""Local cashier and menu management commands using the website database."""
import click

from . import services


def register_commands(app, path):
    @app.cli.command('menu-list')
    def menu_list():
        """Display menu IDs, prices and stock, including archived items."""
        for item in services.list_menu(path, include_archived=True):
            state = '' if item['active'] else ' [arsip]'
            click.echo(f"{item['id']}: {item['name']} | {item['category']} | Rp{item['price']} | stok {item['stock']}{state}")

    @app.cli.command('menu-add')
    @click.option('--category', prompt='Kategori')
    @click.option('--name', prompt='Nama')
    @click.option('--price', type=click.IntRange(min=0), prompt='Harga')
    @click.option('--stock', type=click.IntRange(min=0), prompt='Stok')
    def menu_add(category, name, price, stock):
        """Add a menu item."""
        try:
            click.echo(f"Menu ditambahkan: {services.save_menu(path, category, name, price, stock)}")
        except services.BusinessError as exc:
            raise click.ClickException(str(exc)) from exc

    @app.cli.command('menu-update')
    @click.argument('menu_id', type=int)
    @click.option('--category', required=True)
    @click.option('--name', required=True)
    @click.option('--price', type=click.IntRange(min=0), required=True)
    @click.option('--stock', type=click.IntRange(min=0), required=True)
    def menu_update(menu_id, category, name, price, stock):
        """Update a menu item by ID."""
        try:
            services.save_menu(path, category, name, price, stock, menu_id)
            click.echo('Menu diperbarui.')
        except services.BusinessError as exc:
            raise click.ClickException(str(exc)) from exc

    @app.cli.command('menu-archive')
    @click.argument('menu_id', type=int)
    @click.option('--restore', is_flag=True, help='Aktifkan kembali menu.')
    def menu_archive(menu_id, restore):
        """Archive a menu item or restore it with --restore."""
        try:
            services.archive_menu(path, menu_id, active=restore)
            click.echo('Menu diaktifkan.' if restore else 'Menu diarsipkan.')
        except services.BusinessError as exc:
            raise click.ClickException(str(exc)) from exc

    @app.cli.command('serve-next')
    def serve_next():
        """Take an order for the first waiting ticket and record the sale."""
        ticket = services.first_ticket(path)
        if not ticket:
            click.echo('Antrean kosong.')
            return
        click.echo(f"Antrean {ticket['id']} | {ticket['customer']} | {ticket['service_type']}")
        items = {item['id']: item for item in services.list_menu(path)}
        for item in items.values():
            click.echo(f"{item['id']}: {item['name']} | Rp{item['price']} | stok {item['stock']}")
        cart = {}
        while True:
            menu_id = click.prompt('ID menu (0 untuk selesai)', type=click.IntRange(min=0))
            if menu_id == 0:
                break
            item = items.get(menu_id)
            if not item or item['stock'] <= cart.get(menu_id, 0):
                click.echo('Menu tidak tersedia.')
                continue
            qty = click.prompt('Jumlah', type=click.IntRange(min=1))
            if qty + cart.get(menu_id, 0) > item['stock']:
                click.echo('Jumlah melebihi stok.')
                continue
            cart[menu_id] = cart.get(menu_id, 0) + qty
        if not cart:
            if click.confirm('Tandai antrean tanpa pesanan sebagai selesai?', default=False):
                try:
                    services.skip_ticket(path, ticket['id'])
                    click.echo('Antrean selesai tanpa transaksi.')
                except services.BusinessError as exc:
                    raise click.ClickException(str(exc)) from exc
            return
        total = 0
        for menu_id, qty in cart.items():
            item = items[menu_id]
            total += item['price'] * qty
            click.echo(f"{qty} × {item['name']} | Rp{item['price'] * qty}")
        click.echo(f'Total: Rp{total}')
        if click.confirm('Konfirmasi transaksi?', default=False):
            try:
                sale_id, actual_total = services.complete_sale(path, ticket['id'], cart)
                click.echo(f'Transaksi {sale_id} tercatat. Total Rp{actual_total}.')
            except services.BusinessError as exc:
                raise click.ClickException(str(exc)) from exc
        else:
            click.echo('Transaksi dibatalkan; antrean dan stok tidak berubah.')
