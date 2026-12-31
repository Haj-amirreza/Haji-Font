# ساخت از ریشهٔ مخزن

برای اجرای خروجی‌های آماده هیچ نصب یا سروری لازم نیست. برای ساخت، Python 3.12، محیط مجازی و برای آزمون جاوااسکریپت Node.js جدید لازم است. دریافت اولیهٔ وابستگی‌ها و منابع تثبیت‌شده اینترنت می‌خواهد. ساخت مجدد منابع در کش، هش‌های ثبت‌شده را کنترل می‌کند. در اجرای عادی هیچ فایل قدیمی در docs/studio یا offline/Haji-Font.html بازنویسی نمی‌شود.

## هسته و دمو

برای اجرای دموی آماده فایل HTML کافی است. برای توسعه، ترتیب کد و نمونهٔ فراخوانی در [راهنما](../../studio/ink/README.md) است. بسته‌ساز پایتون مشترک به وابستگی‌های پروژه نیاز دارد. آن‌ها در خروجی وب استفاده نمی‌شوند.

```sh
python3 -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements.txt
python -m atelier.doodle
node studio/ink/core.test.js
node studio/next/rules.test.js
```

خروجی‌های تکمیل‌گر در offline/Haji-Doodle.html و docs/next/Haji-Doodle.zip قرار می‌گیرند. برای تنظیم رنگ و حرکت فایل‌های [کنترل‌ها](../../studio/controls/) و برای توسعهٔ بانک، [الگوها](../../studio/ink/patterns.js) را ویرایش کنید.

## فونت و استودیو

[مسیرهای فارسی و عربی](../../atelier/arabic.py)، [لاتین](../../atelier/latin.py)، [رقم‌ها](../../atelier/numbers.py) و [جدول پارامترها](../../sources/atlas/directions.csv) مسترهای برنامه‌پذیر اطلس‌اند. برای طرح‌های اقتباسی [اصلاح فرم](../../atelier/redraw.py) و [تبدیل وزن‌ها](../../atelier/derivatives.py) را ببینید. نسخهٔ خوانایی از [تنظیمات مستقل هر خانواده](../../atelier/readable.py) و فایل‌های ثابت ۰٫۲۰۰ استفاده می‌کند. همهٔ وزن‌ها فایل‌های جداگانه هستند. خروجی نصبی TTF با جدول‌های OpenType است. فایل CFF با پسوند OTF تولید نشده است.

```sh
python -m atelier.sources
python -m atelier.build
python -m atelier.readable
python -m atelier.arcade
python -m atelier.test_games
python -m atelier.bundle
python scripts/portable.py
python -m atelier.bundle html
python -m atelier.audit
python -m atelier.sheet
python -m unittest discover -s tests
```

برای تکرار طراحی روی یک خانواده پس از ساخت کامل، مثلاً `python -m atelier.build 01` را اجرا کنید. پس از تغییر فونت، ابتدا bundle و بعد bundle html را تکرار کنید تا WOFF2، مجوز و فهرست داخلی به‌روز شوند. ساخت تصاویر مقایسه به Pillow با RAQM نیاز دارد. پوشه‌های build و .cache به مخزن اضافه نمی‌شوند.

## آزمون‌های مستقل

FontBakery به نسخهٔ دیگری از freetype-py نیاز دارد. محیط اصلی را فعال نگه دارید.

```sh
python -m venv build/bakery-env
build/bakery-env/bin/python -m pip install fontbakery==1.1.0
FONTBAKERY="$PWD/build/bakery-env/bin/fontbakery" sh atelier/bakery.sh
```

برای ساخت HTML بازی‌های جانبی، ابتدا مرحلهٔ arcade را اجرا کنید. اجرای npm فقط برای بسته‌بندی این صفحه لازم است. کد و تصاویر بازی‌ها در محیط‌های مجزای مرورگر اجرا می‌شوند.

```sh
(cd studio/arcade && npm ci --ignore-scripts --no-audit --no-fund)
python -m atelier.games
```

آزمون مرورگر از Chromium سیستم یا نسخهٔ Playwright استفاده می‌کند. اگر Chromium روی سیستم نصب است، دستور نصب مرورگر را حذف کنید. صفحه‌ها در حالت آفلاین آزمایش می‌شوند.

```sh
python -m pip install playwright==1.62.0
python -m playwright install chromium
python studio/ink/browser_test.py
python studio/next/browser_test.py
python studio/arcade/browser_test.py
```

برنامهٔ بازی سه‌بعدی در آزمون از SwiftShader استفاده می‌کند. این آزمون کارکرد رابط و شروع اجرا را می‌سنجد. نرخ فریم سخت‌افزار واقعی اندازه‌گیری نشده است.
