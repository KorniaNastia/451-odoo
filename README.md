# Library Rental (`library_rental`)

## Що згенерував AI-асистент
- Запит на генерацію каркасу модуля `library_rental` для Odoo 19 у папці `custom_addons/library_rental`.

## Що виправлено вручну
- Перевірено версію `19.0.1.0.0` у `__manifest__.py` та ліцензію `LGPL-3`.
- Залишено в `depends` лише `["base"]` без зайвих залежностей.
- Перевірено зв'язок імпортів між `__init__.py` та `models/__init__.py`.
