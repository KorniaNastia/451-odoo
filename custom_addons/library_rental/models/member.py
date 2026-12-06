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
    loan_ids = fields.One2many(
        comodel_name="library.loan",
        inverse_name="member_id",
        string="Loans",
    )

    _sql_constraints = [
        (
            "membership_number_unique",
            "unique(membership_number)",
            "Membership number must be unique!",
        ),
    ]
    