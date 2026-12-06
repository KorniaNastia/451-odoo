# Library Rental (`library_rental`) — Odoo 19

Навчальний модуль для Треку А («Бібліотека / прокат»), Odoo 19 Community.

## Практичне заняття 1: Каркас модуля

### Що згенерував AI-асистент
- Запит про структуру модулів в Odoo: пояснення призначення `models/`, `views/`, `security/` та `__manifest__.py`.
- Запит на генерацію каркасу модуля `library_rental` у папці `custom_addons/library_rental`.

### Що виправлено вручну
- Перевірено й виставлено версію `19.0.1.0.0` та ліцензію `LGPL-3` у `__manifest__.py`.
- Залишено в `depends` лише `["base"]` без зайвих залежностей.
- Перевірено зв'язок імпортів між `__init__.py` та `models/__init__.py`.

---

## Практичне заняття 2: Моделі бібліотеки та ORM

### Архітектура зв'язків
- `library.book` та `library.copy`: книга (`Clean Code`) і фізичні примірники (`INV-0001`, `INV-0002`) розділені через `One2many` (`copy_ids`) / `Many2one` (`book_id`), щоб зберігати окремий стан кожного примірника (`new`, `good`, `damaged`).
- `library.copy` та `library.loan`: видача прив'язується до конкретного примірника (`copy_id`), а не до книги загалом — так зрозуміло, який саме екземпляр на руках чи повернутий.
- `library.member`: обрано окрему модель `library.member` з унікальним номером читацького квитка (`membership_number`) без зайвого роздування через `res.partner`.

### Що згенерував AI без правок
- Базову структуру чотирьох моделей (`book.py`, `copy.py`, `member.py`, `loan.py`), `list`/`form` представлення, пункти меню та демо-записи в `demo/library_demo.xml`.
- Послідовність ORM-запитів для `odoo-bin shell` (`search`, `filtered`, `create`, `write`).

### Що виправлено вручну
- У всіх `Many2one` зв'язках (`copy.book_id`, `loan.copy_id`, `loan.member_id`) явно вказано `ondelete="restrict"` замість каскадного видалення.
- Додано унікальні обмеження для `inventory_number` і `membership_number`, а також виведено у форму та список `library.loan` пов'язані поля книги та автора (`book_id`, `book_author`).
- Додано права доступу для всіх чотирьох моделей у `security/ir.model.access.csv`.