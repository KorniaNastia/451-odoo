from odoo import api, fields, models


class LibraryBook(models.Model):
    _name = "library.book"
    _description = "Library Book"
    _order = "name, id"

    name = fields.Char(
        string="Назва книги",
        required=True,
    )
    author = fields.Char(
        string="Автор",
        required=True,
    )
    publication_year = fields.Integer(
        string="Рік видання",
    )
    image = fields.Image(
        string="Обкладинка",
        max_width=1024,
        max_height=1024,
    )
    copy_ids = fields.One2many(
        comodel_name="library.copy",
        inverse_name="book_id",
        string="Примірники",
    )
    copy_count = fields.Integer(
        string="Усього примірників",
        compute="_compute_copy_counts",
        store=True,
    )
    available_copy_count = fields.Integer(
        string="Доступно примірників",
        compute="_compute_copy_counts",
        store=True,
    )

    @api.depends("copy_ids")
    def _compute_copy_counts(self):
        for book in self:
            copies = book.copy_ids
            book.copy_count = len(copies)
            if copies and "is_available" in copies._fields:
                book.available_copy_count = len(copies.filtered("is_available"))
            elif copies and "state" in copies._fields:
                book.available_copy_count = len(copies.filtered(lambda c: c.state != "rented"))
            else:
                book.available_copy_count = len(copies)