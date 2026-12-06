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
---

## Практичне заняття 3: Бізнес-логіка, обчислення та обмеження цілісності

### Налаштовані параметри бізнес-логіки
- **Термін видачі (`LOAN_DURATION_DAYS`):** `14` днів від дати видачі (`due_date = loan_date + timedelta(days=14)`).
- **Ставка штрафу (`FINE_RATE_PER_DAY`):** `5.0` грн за кожен день прострочення (`return_date > due_date`).
- **Обчислювані поля у `library.loan`:**
  - `due_date` (`Date`, `compute="_compute_due_date"`, `store=True`, `@api.depends("loan_date")`) — автоматично перераховується при зміні дати видачі та доступне для пошуку, сортування і звітів.
  - `fine_amount` (`Float`, `compute="_compute_fine_amount"`, `store=True`, `@api.depends("state", "return_date", "due_date")`) — рахується як `(return_date - due_date).days * 5.0` лише тоді, коли запис повернуто (`state == "returned"`), `return_date` заповнено і пізніше за `due_date`; в інших випадках дорівнює `0.0`.
  - `is_overdue` (`Boolean`, `compute="_compute_is_overdue"`, без `store=True`, `@api.depends("state", "due_date")`) — нестор-поле для UI (`state == "active"` та `due_date < today`), не навантажує базу і не зберігається в таблиці.

### Підказка у формі (`@api.onchange`) та обмеження цілісності (`@api.constrains`)
- **`@api.onchange("copy_id")`:** попереджає у формі (`{"warning": ...}`), якщо обраний примірник уже має активну видачу, але не блокує збереження (оскільки `onchange` працює лише в UI і не гарантує захисту від паралельних операцій чи API).
- **Обмеження 1 — заборона двох активних видач на один примірник (`@api.constrains("copy_id", "state")`):** шукає інші активні видачі з тим самим `copy_id`, явно виключаючи поточний запис (`id != record.id`), та піднімає `ValidationError` українською. Запобігає подвійній видачі одного й того самого примірника.
- **Обмеження 2 — коректний плановий термін (`@api.constrains("loan_date", "due_date")`):** перевіряє, щоб `due_date > loan_date`, і піднімає `ValidationError` українською. Запобігає ситуації, коли термін повернення задано раніше або в день видачі.
- **Обмеження 3 — коректна дата повернення (`@api.constrains("loan_date", "return_date")`):** якщо `return_date` заповнено, перевіряє `return_date >= loan_date` і піднімає `ValidationError` українською. Запобігає поверненню книжки раніше, ніж її фактично видали.

### Що перевірено та виправлено після AI-генерації
- Перевірено, що `due_date` і `fine_amount` мають `store=True` і повний список полів у `@api.depends` (зокрема у `_compute_fine_amount` враховано `state`, `return_date` і `due_date`, щоб сума не «зависала» при зміні дат чи статусу).
- Перевірено, що `is_overdue` не має `store=True`, оскільки потрібне лише для відображення стану прострочення в інтерфейсі.
- Перевірено, що `@api.onchange("copy_id")` повертає саме попередження (`warning`), а не `ValidationError`, а `@api.constrains` коректно виключає `self.id` при редагуванні існуючого запису.
- Константи `LOAN_DURATION_DAYS` і `FINE_RATE_PER_DAY` винесено на рівень модуля, щоб не дублювати числа в кількох місцях, а також прибрано відсутнє в моделі поле `member_number` з `loan_views.xml` після усунення `OwlError`.