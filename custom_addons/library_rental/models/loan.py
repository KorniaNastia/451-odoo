from odoo import fields, models


class LibraryLoan(models.Model):
    _name = "library.loan"
    _description = "Library Loan"
    _order = "loan_date desc, id desc"

    name = fields.Char(string="Reference", compute="_compute_name", store=True)
    copy_id = fields.Many2one(
        comodel_name="library.copy",
        string="Copy",
        required=True,
        ondelete="restrict",
    )
    book_id = fields.Many2one(
        comodel_name="library.book",
        related="copy_id.book_id",
        string="Book",
        store=True,
        readonly=True,
    )
    book_author = fields.Char(
        related="copy_id.book_id.author",
        string="Book Author",
        store=True,
        readonly=True,
    )
    member_id = fields.Many2one(
        comodel_name="library.member",
        string="Member",
        required=True,
        ondelete="restrict",
    )
    loan_date = fields.Date(
        string="Loan Date",
        default=fields.Date.context_today,
        required=True,
    )
    due_date = fields.Date(string="Due Date", required=True)
    return_date = fields.Date(string="Return Date")
    state = fields.Selection(
        selection=[
            ("active", "Active"),
            ("returned", "Returned"),
        ],
        string="State",
        default="active",
        required=True,
    )

    def _compute_name(self):
        for record in self:
            inv = record.copy_id.inventory_number or "Copy"
            member = record.member_id.name or "Member"
            record.name = f"{inv} -> {member}"