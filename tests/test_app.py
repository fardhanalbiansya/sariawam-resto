import tempfile
import unittest
from pathlib import Path

from webapp import create_app, services
from webapp.db import connection, migrate


class RestaurantTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.path = str(Path(self.temp.name) / 'test.sqlite3')
        self.app = create_app({'TESTING': True, 'DATABASE_PATH': self.path})
        self.client = self.app.test_client()

    def tearDown(self):
        self.temp.cleanup()

    def test_catalog_and_pagination(self):
        self.assertEqual(self.client.get('/').status_code, 200)
        result = self.client.get('/?q=Kopi&sort=price_asc').get_data(as_text=True)
        self.assertIn('Kopi Hitam', result)
        self.assertNotIn('Nasi Ayam Bakar', result)
        self.assertIn('Hidangan tidak ditemukan', self.client.get('/?q=missing').get_data(as_text=True))
        self.assertIn('Halaman 2', self.client.get('/?page=2').get_data(as_text=True))
        self.assertEqual(self.client.get('/health').json, {'status': 'ok'})

    def test_ticket_validation_and_queue(self):
        self.assertEqual(self.client.post('/ticket', data={'customer': ' ', 'service_type': 'Dine-in'}).status_code, 400)
        response = self.client.post('/ticket', data={'customer': 'Ayu', 'service_type': 'Takeaway'}, follow_redirects=True)
        self.assertIn('#001', response.get_data(as_text=True))
        self.assertEqual(self.client.get('/api/queue').json, {'first': 1, 'count': 1})
        self.assertNotIn('Ayu', self.client.get('/api/queue').get_data(as_text=True))

    def test_sale_fifo_and_stock(self):
        first = services.take_ticket(self.path, 'Ayu', 'Dine-in')
        second = services.take_ticket(self.path, 'Bima', 'Takeaway')
        item = services.list_menu(self.path)[0]
        with self.assertRaises(services.BusinessError):
            services.complete_sale(self.path, second, {item['id']: 1})
        with self.assertRaises(services.BusinessError):
            services.complete_sale(self.path, first, {item['id']: item['stock'] + 1})
        sale_id, total = services.complete_sale(self.path, first, {item['id']: 2})
        self.assertEqual(total, item['price'] * 2)
        self.assertEqual(services.first_ticket(self.path)['id'], second)
        self.assertEqual(services.list_menu(self.path)[0]['stock'], item['stock'] - 2)
        with connection(self.path) as db:
            self.assertEqual(db.execute('SELECT quantity FROM sale_items WHERE sale_id=?', (sale_id,)).fetchone()[0], 2)

    def test_menu_management_and_migration_repeat(self):
        item_id = services.save_menu(self.path, 'Dessert', 'Puding', 9000, 7)
        services.save_menu(self.path, 'Dessert', 'Puding', 10000, 5, item_id)
        services.archive_menu(self.path, item_id)
        self.assertEqual(services.list_menu(self.path, query='Puding'), [])
        migrate(self.path)
        services.archive_menu(self.path, item_id, active=True)
        self.assertEqual(services.list_menu(self.path, query='Puding')[0]['price'], 10000)
        with self.assertRaises(services.BusinessError):
            services.save_menu(self.path, 'Dessert', 'Puding', 1, 1)

    def test_cashier_command(self):
        services.take_ticket(self.path, 'Ayu', 'Dine-in')
        result = self.app.test_cli_runner().invoke(args=['serve-next'], input='1\n2\n0\ny\n')
        self.assertEqual(result.exit_code, 0, result.output)
        self.assertIn('tercatat', result.output)
        self.assertEqual(services.queue_status(self.path)['count'], 0)


if __name__ == '__main__':
    unittest.main()
