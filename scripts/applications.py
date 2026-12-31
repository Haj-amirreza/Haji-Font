"""Build the Persian use guide from the local catalog."""
from pathlib import Path
import sqlite3

STAGES = {
    'early_study': 'اتود اولیهٔ خانواده‌ای که بعداً منتشر شد',
    'discarded_option': 'گزینهٔ کنارگذاشته‌شده در طراحی نشان',
    'unreleased_at_source': 'منتشرنشده در زمان گزارش منبع',
    'later_revival': 'بازطراحی متأخر اتود منتشرنشده',
}


def one(db, sql, *params):
    row = db.execute(sql, params).fetchone()
    if row is None:
        raise ValueError(f'Missing guide reference {params}')
    return row


def build(db):
    db.row_factory = sqlite3.Row
    lines = ['# انتخاب قلم برای تولید محتوا', '',
             '[گالری و فیلترها](visual.md) · [همهٔ سورس‌ها](../data/masters.csv) · '
             '[روش سنجش](readability.md) · [هر ۳۰ کانال](../data/channel_review.csv)', '',
             'در گالری از فیلتر «آزمون پیشنهادی» استفاده کنید. هر نمونه یک کاربرد اولویت‌دار دارد. '
             'سورس‌ها نقطهٔ شروع طراحی‌اند. نظر عمومی به محصولی تعلق دارد که نامش کنار نظر آمده است. '
             'پیام تلگرام برای پیگیری موضوع است.', '',
             'نمرهٔ OCR میانگین بازخوانی ماشینی سه عبارت کوتاه از فایل رندر مرجع در همان کاربرد است. '
             'نسخهٔ رندر و فایل طراحی ممکن است از دو انتشار متفاوت باشند. خط تیره یعنی آزمون انجام نشده است. '
             'ستون کمبود فقط نویسه‌های غایب [مجموعهٔ آزمون فارسی](../data/persian_checks.csv) را نشان می‌دهد.', '']
    for use in db.execute('SELECT * FROM applications ORDER BY rowid'):
        trial = use['trial']
        count, uploaded = one(db, """SELECT count(*),sum(publisher='typo.zip')
                                  FROM specimens WHERE trial=?""", trial)
        lines += [f'## {trial} · {count} نمونه، {uploaded} تصویر ارسالی', '', use['exercise'], '',
                  '| فایل طراحی | دریافت و مجوز | OCR از ۱۰۰ | کمبود |',
                  '|---|---|---:|---|']
        for key in use['masters'].split():
            m = one(db, """SELECT m.*,a.archive,p.missing_fa,o.mean_score
                           FROM masters m JOIN source_archives a USING(key)
                           JOIN persian_checks p ON m.name=p.name
                           LEFT JOIN ocr_summary o ON o.name=m.name AND o.scenario=?
                           WHERE m.key=?""", use['scenario'], key)
            score = m['mean_score'] if m['mean_score'] is not None else '—'
            lines.append(f"| [{m['name']} · {m['format']}]({m['master']}) | [ZIP]({m['archive']}) · "
                         f"[{m['terms']}]({m['license_url']}) | {score} | {m['missing_fa'] or 'ندارد'} |")
        f = one(db, """SELECT i.name,f.* FROM feedback f JOIN iran i USING(slug)
                       WHERE f.slug=? AND f.date=?""",use['feedback_slug'],use['feedback_date'])
        t = one(db, "SELECT * FROM channel_review WHERE handle=? AND example<>''", use['channel'])
        lines += ['', f"- [{f['name']} · {f['date']}]({f['source']}) — {f['signal']}",
                  f"- [{t['handle']}]({t['example']}) — {t['assessment']}"]
        for r in db.execute("SELECT * FROM design_cases WHERE trial=? ORDER BY id", (trial,)):
            lines.append(f"- [{r['name']}]({r['source']}) · {STAGES[r['stage']]} — {r['evidence']}")
        images = [f"[{r['name']}](typo/{r['slug'][5:]}.jpg)" for r in db.execute(
            "SELECT * FROM typo JOIN visual USING(slug,name) WHERE trial=? ORDER BY slug", (trial,))]
        if images:
            lines += ['', 'از مجموعهٔ ارسالی · ' + ' · '.join(images)]
        lines.append('')
    pending = one(db,"SELECT count(*) FROM specimens WHERE trial='بازبینی'")[0]
    lines += ['## موارد نیازمند بررسی', '',
              f'{pending} تصویر برای تعیین کاربرد به بررسی بیشتر نیاز دارند. '
              'وضعیت انتشار فونتِ ۵۲ تصویر ارسالی مشخص نیست. برای نمونه‌های تاریخی، برچسب منتشرنشده '
              'فقط مربوط به تاریخ گزارش است. برای دیدن تمرین هر طرح به [جدول شواهد](../data/design_cases.csv) بروید. '
              'قبل از استفاده از هر سورس، مجوز و نام‌های محفوظ آن را بخوانید.']
    return '\n'.join(lines) + '\n'


if __name__ == '__main__':
    with sqlite3.connect('file:build/fonts.db?mode=ro', uri=True) as db:
        Path('docs/applications.md').write_text(build(db), encoding='utf8')
