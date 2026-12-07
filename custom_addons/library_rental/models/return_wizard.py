from odoo import api, fields, models


class LibraryReturnWizard(models.TransientModel):
    _name = "library.return.wizard"
    _description = "Library Return Wizard"

    loan_id = fields.Many2one(
        comodel_name="library.loan",
        string="Видача",
        required=True,
    )
    condition_on_return = fields.Selection(
        selection=[
            ("new", "Новий"),
            ("good", "Добрий"),
            ("worn", "Зношений"),
            ("damaged", "Пошкоджений"),
        ],
        string="Стан примірника при поверненні",
        required=True,
    )
    notes = fields.Text(string="Коментар бібліотекаря")

    @api.model
    def default_get(self, fields_list):
        res = super().default_get(fields_list)
        if self.env.context.get("active_model") == "library.loan" and self.env.context.get("active_id"):
            res.setdefault("loan_id", self.env.context["active_id"])
        return res

    def action_confirm(self):
        self.ensure_one()
        self.loan_id.write({
            "state": "returned",
            "return_date": fields.Date.context_today(self),
        })
        if self.loan_id.copy_id:
            self.loan_id.copy_id.condition = self.condition_on_return
        return {"type": "ir.actions.act_window_close"}