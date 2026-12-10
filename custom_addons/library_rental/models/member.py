from odoo import fields, models


class LibraryMember(models.Model):
    _name = "library.member"
    _description = "Library Member"
    _order = "name, id"

    name = fields.Char(
        string="ПІБ читача",
        required=True,
    )
    membership_number = fields.Char(
        string="Номер читацького квитка",
        required=True,
    )
    image = fields.Image(
        string="Фото",
        max_width=1024,
        max_height=1024,
    )
    email = fields.Char(
        string="Email",
    )
    phone = fields.Char(
        string="Телефон",
    )
    active = fields.Boolean(
        string="Активний",
        default=True,
    )
    user_id = fields.Many2one(
        comodel_name="res.users",
        string="Користувач Odoo",
    )
    loan_ids = fields.One2many(
        comodel_name="library.loan",
        inverse_name="member_id",
        string="Видачі",
    )