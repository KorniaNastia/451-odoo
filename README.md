# Library Rental (`library_rental`) — Odoo 19

Навчальний модуль для Треку А («Бібліотека / прокат»), Odoo 19 Community.

---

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
- `library.book` та `library.copy`: книга (`Clean Code`) і фізичні примірники (`INV-0001`, `INV-0002`) розділені через `One2many` (`copy_ids`) / `Many2one` (`book_id`), щоб зберігати окремий стан кожного примірника (`new`, `good`, `worn`, `damaged`).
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

---

## Практичне заняття 4: Безпека `library_rental` — групи доступу, права та record rules

### Групи доступу (`security/library_security.xml`)
- У спільній категорії доступу бібліотеки створено дві групи: `group_library_librarian` («Бібліотекар», повний доступ) та `group_library_reader` («Читач», обмежений доступ).
- У `__manifest__.py` файл `security/library_security.xml` підключено **раніше** за `security/ir.model.access.csv`, щоб XML ID груп існували на момент завантаження прав.

### Прив'язка користувача до читача (`models/member.py`)
- Додано поле `user_id` (`Many2one` до `res.users`) для зв'язку картки читача з обліковим записом Odoo та обмеження унікальності (`models.Constraint` / `_sql_constraints`), щоб один обліковий запис Odoo не прив'язувався до кількох читачів одночасно.

### Права доступу на рівні моделей (`security/ir.model.access.csv`)
- **«Бібліотекар»:** повні права (`read=1, write=1, create=1, unlink=1`) на всіх чотирьох моделях (`library.book`, `library.copy`, `library.member`, `library.loan`).
- **«Читач»:** лише читання (`read=1, write=0, create=0, unlink=0`) на `library.book`, `library.copy` та `library.loan` (з обмеженням рядків через record rule), без прав на зміну даних та без доступу до карток інших читачів (`library.member`).

### Record rule на видачах (`library.loan`)
- Для `group_library_reader` налаштовано правило записів (`ir.rule`) з доменом `[('member_id.user_id', '=', user.id)]` та **непорожнім полем `groups`** (`group_library_reader`).
- Правило застосовується лише до «Читача» (він бачить тільки свої видачі), тоді як «Бібліотекар» та адміністратор не підпадають під це обмеження і бачать усі видачі.

### Меню, відображення примірників і перевірка
- У `views/*.xml` на `<menuitem>` задано атрибути `groups`: «Читач» бачить лише пункт **«Мої видачі»**, а адміністративні пункти доступні лише «Бібліотекарю».
- Для `library.copy` задано `_rec_name = 'inventory_number'` та `_compute_display_name` (`INV-XXXX — Назва книги`), що усунуло помилку `UndefinedColumn` (`library_copy.name` не існує) і відображення `Unnamed` у списку видач.
- Перевірено вхід під користувачем-Читачем `alessandra` (прив'язаним до картки читача `Алессандра Сідор`): у меню відображаються лише «Мої видачі», у таблиці — лише видачі цього читача з коректними підписами примірників та без помилок доступу.

---

## Практичне заняття 5: Wizard «Оформити повернення» та QWeb-звіт

### Що згенерував AI-асистент
- Базовий код `models/return_wizard.py` (`models.TransientModel`) з полями `loan_id`, `condition_on_return`, `notes`, методом `default_get` і `action_confirm`.
- Шаблон форми візарда та `ir.actions.act_window` з `target="new"` у `views/return_wizard_views.xml`, а також кнопку на формі `library.loan`.
- Шаблон QWeb PDF-звіту `report/report_member_loan_history.xml` та запис `ir.actions.report`, прив'язаний до `library.member`.

### Що виправлено вручну та перевірено (Крок 6 — межові випадки)
- **Перевірка `ensure_one()` та роботи з одним записом:** у `action_confirm()` явно викликається `self.ensure_one()` замість ітерації по кількох записах (`for rec in self:`), щоб уникнути некоректної обробки кількох `active_ids` одночасно; метод оновлює `state='returned'`, `return_date`, `copy_id.condition` і запускає перерахунок `fine_amount`.
- **Відповідність моделі звіту (`library.member`):** звірено `model="library.member"` і `binding_model_id` з ітерацією по `docs` (`t-foreach="docs" t-as="member"`) та рядками видач по `member.loan_ids` усередині `web.external_layout`, щоб звіт формувався коректно з картки читача без помилок звернення до невідповідних полів.
- **Контекст візарда, права доступу та правила записів:** у `default_get` перевіряється `active_model == 'library.loan'`, додано правило доступу `rule_library_loan_librarian` (`[(1, '=', 1)]`) для групи `group_library_librarian` у `security/library_security.xml`, прописано права доступу в `security/ir.model.access.csv` для всіх моделей і `library.return.wizard`, а також відновлено файл `report/report_member_loan_history.xml` і перевірено завантаження реєстру БД `library_dev_19` та генерацію звіту «Історія видач читача».

## Практичне заняття 6: Автоматизація (`ir.cron`), демо-дані та наскрізна самоперевірка

### Заплановане завдання (`ir.cron`) та обробка помилок
- У моделі `library.loan` (`models/loan.py`) реалізовано метод `_cron_check_overdue_loans()` з декоратором `@api.model`, зареєстрований у `data/ir_cron_data.xml` (`ir_cron_check_overdue_loans`, інтервал `1 days`).
- Оскільки `library.loan` не успадковує `mail.thread`, обрано фіксацію прострочених видач через логування (`_logger.warning`), а не через `message_post()`.
- Обробку кожного запису у циклі `for loan in overdue:` обгорнуто в окремий блок `try / except Exception:` із `_logger.exception(...)` та `continue`, щоб помилка в одному записі не відкочувала транзакцію та не зупиняла обробку решти прострочених видач.

### AI-рев'ю: ORM проти сирого SQL
- Метод `_cron_check_overdue_loans()` використовує стандартні ORM-методи (`self.search(...)`) і не звертається напряму до `self.env.cr.execute(...)`, зберігаючи кеш ORM, обчислювані поля та модель прав доступу.

### Наскрізна самоперевірка (моделі → views → безпека → wizard → звіт → cron)
- [x] **Моделі**: `library.book`, `library.copy`, `library.member`, `library.loan` та зв'язки між ними працюють коректно.
- [x] **Views**: списки та форми відкриваються без помилок.
- [x] **Безпека**: групи та record rules (включно з обмеженим доступом для користувача-Читача) активні та перевірені.
- [x] **Wizard**: майстер повернення коректно оновлює стан видачі, дату повернення та штраф.
- [x] **Звіт**: QWeb-звіт «Історія видач читача» формується без `Internal Server Error` (у середовищі без `wkhtmltopdf` зберігається у PDF через друк браузера).
- [x] **Cron**: ручний запуск через `Settings → Technical → Scheduled Actions → Run Manually` відпрацьовує без помилок.