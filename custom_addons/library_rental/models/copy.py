from odoo import api, fields, models


class LibraryCopy(models.Model):
    _name = 'library.copy'
    _description = 'Library Copy'
    _rec_name = 'inventory_number'

    inventory_number = fields.Char(string='Інвентарний номер', required=True)
    book_id = fields.Many2one('library.book', string='Книга', required=True, ondelete='cascade')
    condition = fields.Selection([
        ('new', 'Новий'),
        ('good', 'Добрий'),
        ('worn', 'Зношений'),
        ('damaged', 'Пошкоджений'),
    ], string='Стан', default='good')
    state = fields.Selection([
        ('available', 'Доступний'),
        ('loaned', 'Виданий'),
    ], string='Статус', default='available')
    loan_ids = fields.One2many('library.loan', 'copy_id', string='Видачі')

    @api.depends('book_id.name', 'inventory_number')
    def _compute_display_name(self):
        for rec in self:
            book_title = rec.book_id.name if rec.book_id else ''
            inv_num = rec.inventory_number or ''
            if inv_num and book_title:
                rec.display_name = f"{inv_num} — {book_title}"
            elif book_title:
                rec.display_name = book_title
            elif inv_num:
                rec.display_name = inv_num
            else:
                rec.display_name = f"Примірник #{rec.id}" if rec.id else "Новий примірник"