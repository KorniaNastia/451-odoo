from odoo import fields, models


class LibraryBook(models.Model):
    _name = "library.book"
    _description = "Library Book"
    _order = "name, id"

    name = fields.Char(string="Title", required=True)
    author = fields.Char(string="Author", required=True)
    isbn = fields.Char(string="ISBN")
    publish_year = fields.Integer(string="Publish Year")
    copy_ids = fields.One2many(
        comodel_name="library.copy",
        inverse_name="book_id",
        string="Copies",
    )