from odoo import fields, models


class LibraryCopy(models.Model):
    _name = "library.copy"
    _description = "Library Book Copy"
    _order = "inventory_number, id"

    name = fields.Char(string="Label", compute="_compute_name", store=True)
    book_id = fields.Many2one(
        comodel_name="library.book",
        string="Book",
        required=True,
        ondelete="restrict",
    )
    inventory_number = fields.Char(string="Inventory Number", required=True)
    condition = fields.Selection(
        selection=[
            ("new", "New"),
            ("good", "Good"),
            ("damaged", "Damaged"),
        ],
        string="Condition",
        default="good",
        required=True,
    )
    loan_ids = fields.One2many(
        comodel_name="library.loan",
        inverse_name="copy_id",
        string="Loans",
    )

    _sql_constraints = [
        (
            "inventory_number_unique",
            "unique(inventory_number)",
            "Inventory number must be unique!",
        ),
    ]

    def _compute_name(self):
        for record in self:
            title = record.book_id.name or "Book"
            inv = record.inventory_number or "NO-INV"
            record.name = f"{title} [{inv}]"