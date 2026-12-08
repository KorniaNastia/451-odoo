import logging
from datetime import timedelta

from odoo import api, fields, models
from odoo.exceptions import ValidationError

_logger = logging.getLogger(__name__)

LOAN_DURATION_DAYS = 14
FINE_RATE_PER_DAY = 5.0


class LibraryLoan(models.Model):
    _name = "library.loan"
    _description = "Library Loan"
    _rec_name = "copy_id"
    _order = "loan_date desc, id desc"

    copy_id = fields.Many2one(
        comodel_name="library.copy",
        string="Примірник",
        required=True,
        ondelete="restrict",
    )
    book_id = fields.Many2one(
        comodel_name="library.book",
        string="Книга",
        related="copy_id.book_id",
        store=True,
        readonly=True,
    )
    book_author = fields.Char(
        string="Автор",
        related="copy_id.book_id.author",
        store=True,
        readonly=True,
    )
    member_id = fields.Many2one(
        comodel_name="library.member",
        string="Читач",
        required=True,
        ondelete="restrict",
    )
    member_number = fields.Char(
        string="Номер читацького квитка",
        related="member_id.membership_number",
        store=True,
        readonly=True,
    )
    loan_date = fields.Date(
        string="Дата видачі",
        required=True,
        default=fields.Date.context_today,
    )
    due_date = fields.Date(
        string="Повернути до",
        compute="_compute_due_date",
        store=True,
        readonly=False,
    )
    return_date = fields.Date(
        string="Фактична дата повернення",
    )
    state = fields.Selection(
        selection=[
            ("active", "Активна"),
            ("returned", "Повернено"),
        ],
        string="Статус",
        default="active",
        required=True,
    )
    fine_amount = fields.Float(
        string="Штраф (грн)",
        compute="_compute_fine_amount",
        store=True,
        readonly=True,
    )
    is_overdue = fields.Boolean(
        string="Прострочено",
        compute="_compute_is_overdue",
    )

    @api.depends("loan_date")
    def _compute_due_date(self):
        for record in self:
            if record.loan_date:
                record.due_date = record.loan_date + timedelta(days=LOAN_DURATION_DAYS)
            else:
                record.due_date = False

    @api.depends("state", "return_date", "due_date")
    def _compute_fine_amount(self):
        for record in self:
            if (
                record.state == "returned"
                and record.return_date
                and record.due_date
                and record.return_date > record.due_date
            ):
                overdue_days = (record.return_date - record.due_date).days
                record.fine_amount = overdue_days * FINE_RATE_PER_DAY
            else:
                record.fine_amount = 0.0

    @api.depends("state", "due_date")
    def _compute_is_overdue(self):
        today = fields.Date.context_today(self)
        for record in self:
            record.is_overdue = bool(
                record.state == "active" and record.due_date and record.due_date < today
            )

    @api.model
    def _cron_check_overdue_loans(self):
        today = fields.Date.context_today(self)
        overdue = self.search([
            ("state", "=", "active"),
            ("due_date", "<", today),
        ])
        for loan in overdue:
            try:
                overdue_days = (today - loan.due_date).days if loan.due_date else 0
                _logger.warning(
                    "Прострочена видача #%s: примірник '%s', читач '%s', термін повернення %s (прострочено днів: %s).",
                    loan.id,
                    loan.copy_id.display_name if loan.copy_id else "-",
                    loan.member_id.display_name if loan.member_id else "-",
                    loan.due_date,
                    overdue_days,
                )
            except Exception:
                _logger.exception("Не вдалося обробити видачу %s", loan.id)
                continue

    @api.onchange("copy_id")
    def _onchange_copy_id(self):
        for record in self:
            if not record.copy_id:
                continue
            domain = [
                ("copy_id", "=", record.copy_id.id),
                ("state", "=", "active"),
            ]
            if record.id and isinstance(record.id, int):
                domain.append(("id", "!=", record.id))
            active_loan = self.search(domain, limit=1)
            if active_loan:
                return {
                    "warning": {
                        "title": "Активна видача для цього примірника",
                        "message": (
                            f"Примірник '{record.copy_id.display_name}' уже має активну видачу "
                            f"для читача '{active_loan.member_id.display_name}' "
                            f"(термін повернення: {active_loan.due_date}). "
                            "Це попередження у формі не блокує збереження."
                        ),
                    }
                }

    @api.constrains("copy_id", "state")
    def _check_single_active_loan_per_copy(self):
        for record in self:
            if record.state == "active" and record.copy_id:
                domain = [
                    ("copy_id", "=", record.copy_id.id),
                    ("state", "=", "active"),
                ]
                if record.id and isinstance(record.id, int):
                    domain.append(("id", "!=", record.id))
                conflict = self.sudo().search(domain, limit=1)
                if conflict:
                    raise ValidationError(
                        f"Примірник '{record.copy_id.display_name}' уже має активну видачу "
                        f"(#{conflict.id}, читач: {conflict.member_id.display_name}). "
                        "Неможливо відкрити другу активну видачу на той самий примірник."
                    )

    @api.constrains("loan_date", "due_date")
    def _check_due_date_after_loan_date(self):
        for record in self:
            if record.loan_date and record.due_date and record.due_date <= record.loan_date:
                raise ValidationError(
                    "Дата планового повернення має бути пізнішою за дату видачі."
                )

    @api.constrains("loan_date", "return_date")
    def _check_return_date_not_before_loan_date(self):
        for record in self:
            if record.loan_date and record.return_date and record.return_date < record.loan_date:
                raise ValidationError(
                    "Фактична дата повернення не може бути раніше за дату видачі."
                )