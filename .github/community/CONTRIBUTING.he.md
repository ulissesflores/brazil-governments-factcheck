<!--
SPDX-License-Identifier: CC-BY-4.0
SPDX-FileCopyrightText: 2026 Carlos Ulisses Flores (Codex Hash Ltda.)
-->

# איך לתרום

[English](../../CONTRIBUTING.md) · [Português (Brasil)](CONTRIBUTING.pt-BR.md) · [Español](CONTRIBUTING.es.md) · [Italiano](CONTRIBUTING.it.md) · **עברית**

תודה על ההתעניינות. זהו מאגר מחקר שהמספרים שפורסמו בו חתומים בחותם, ולכן כמה כללים שונים מאלה של פרויקט רגיל.

## הכנה

```bash
pip install -r requirements.txt   # Python 3.11 or 3.12
pip install ruff interrogate   # only for the lint step of the gate
```

## שער האיכות

כל שינוי חייב לעבור בהצלחה את כל הבדיקות הבאות (אלו הבדיקות שמערכת ה־CI מריצה):

```bash
python make_provenance.py --verify && \
python run_all.py && \
ruff format --check . && ruff check . && \
interrogate -f 100 code scripts make_provenance.py run_all.py
```

**מגבלה ידועה של הבדיקה.** הבדיקה המלאה היא זו שרצה על לינוקס, ב-CI. ב-macOS, `python run_all.py` עלול להיכשל בבדיקות האיורים של האינפוגרפיקה המחודשת (`output/figures/pesquisa-causal/pt-br/fig-6.png` יוצא בגובה 1252 פיקסלים במקום 1220), והוא נכשל כך גם על `main`; הסיבה הסבירה, שלא הוכחה, היא גרסת Pillow בלי פריסת הטקסט raqm. אם הוא נכשל רק שם, כתבו זאת ב-pull request וסמכו על תוצאת ה-CI.

## כללים

1. **כל מספר שפורסם מאומת באמצעות בדיקה.** אם מספר משתנה, שנו את הבדיקה והסבירו את הסיבה ב-pull request.
2. **לעולם אל תערכו קובץ קפוא.** קפואים: `data/`, `docs/**/*.md`, `docs/**/*.bib`, `code/`, `scripts/*.py`, `tests/`, `run_all.py`, `make_provenance.py`, `REPRODUCIBILITY.md`, `output/*.json`. יש לפרסם כל תיקון בהודעת תיקון מתוארכת (erratum) או בגרסה חדשה, בלי לשנות את המקור.
3. **בדקו את החותם לפני השינוי ואחריו** באמצעות `python make_provenance.py --verify`. קבצים תחת החותם: 2551, רשומים ב-`output/provenance.json`. תחת החותם: `data/`, `docs/**/*.md`, `docs/**/*.bib`, `code/`, `tests/`, `run_all.py`, `make_provenance.py`, `REPRODUCIBILITY.md`. קפואים לפי כלל זה בלבד, ולכן שינוי בהם לא יגרום לכישלון הבדיקה: `scripts/*.py` (קבצים חתומים: 5 מתוך 10), `output/*.json` (קבצים חתומים: 9 מתוך 15); התיקייה `.github/` וקובצי הקהילה נמצאים מחוץ לו; אם קובץ חתום חייב להשתנות, ציינו זאת ב-pull request, כי הדבר מחייב חותם חדש וגרסה חדשה.
4. **אין מידע פרטי.** אין נתיבים אישיים, אסימונים (tokens) או כתובות דוא"ל פרטיות; החריג היחיד הוא המטא-נתונים הציבוריים של המחבר.

## מה מתקבל בברכה

אפשר לפתוח issue ציבורי בנוגע לפקודה מהתיעוד שנכשלת, לבדיקת שלמות שנכשלת בעותק שלא שונה, למספר שפורסם ואינו תואם לפלט שלו, לבעיית תלויות או למחלוקת מדעית או עריכתית.

## Pull requests

תארו במספר שורות מה השתנה ומדוע. שמרו על commits קטנים; הודעות ה-commit באנגלית, בציווי, עם כותרת של 50 תווים לכל היותר. שינויים מגיעים ל-`main` רק דרך pull request שעובר את בדיקות ה-CI.

עצם הגשת התרומה מהווה הסכמה לכך שהקוד יופץ ברישיון Apache-2.0 והטקסט והנתונים ברישיון CC-BY-4.0, כמפורט ב־`NOTICE`.

## אבטחה

דווחו על פגיעויות באופן פרטי; ראו `SECURITY.md`.

ההשתתפות כפופה ל[קוד ההתנהגות](../../CODE_OF_CONDUCT.md).
