from odoo import fields, models


class LibraryMember(models.Model):
    _name = "library.member"
    _description = "Library Member"
    _order = "name, id"

    name = fields.Char(string="Full Name", required=True)
    membership_number = fields.Char(string="Membership Number", required=True)
    email = fields.Char(string="Email")
    phone = fields.Char(string="Phone")
    active = fields.Boolean(string="Active", default=True)
    user_id = fields.Many2one(
        comodel_name="res.users",
        string="Користувач Odoo",
        ondelete="set null",
    )
    loan_ids = fields.One2many(
        comodel_name="library.loan",
        inverse_name="member_id",
        string="Loans",
    )

    _membership_number_unique = models.Constraint(
        "unique(membership_number)",
        "Membership number must be unique!",
    )
    _user_id_unique = models.Constraint(
        "unique(user_id)",
        "Цей користувач Odoo вже прив'язаний до іншого читача!",
    )