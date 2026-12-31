# کنترل‌های سه‌رنگ

در هر صفحه `tri.css` را بارگذاری و یک بخش با کلاس `tri-zone` بسازید. پس از افزودن HTML، یک بار `setupTri(document)` را با `tri.js` اجرا کنید. نمونهٔ یکپارچه در `../ink/panel.html` قرار دارد. هیچ چارچوب یا وابستگی بیرونی لازم نیست.

- Button از `<button class="tri primary">SAVE</button>` و IconButton از کلاس `tri icon` و نام دسترس‌پذیر aria-label استفاده می‌کند. disabled جلوی ورودی را می‌گیرد. هنگام عملیات همزمان aria-busy و disabled تنظیم شوند.
- Toggle دکمهٔ `tri switcher` با role=switch و aria-checked است. تغییر آن رویداد change ایجاد می‌کند.
- Slider یک input نوع range با label و output در `tri slider` است. جهت اسلایدر چپ به راست است و با کلیدهای جهت، Home و End کار می‌کند.
- Tab دکمه‌ای با role=tab و aria-controls مرتبط با tabpanel است. در حالت RTL جهت حرکت بین تب‌ها برعکس می‌شود.
- Volume یک ظرف data-volume با دکمهٔ قطع صدا و Slider است. مقدار ۰ تا ۱ در detail رویداد gain است. صدا تنها با کلیک کاربر و Web Audio محلی آزمایش می‌شود.
- روی ظرف، `--split:5px` و `--duration:430ms` فاصله و زمان را تغییر می‌دهند. حالت عادی یک مرز سفید دارد. سایه‌های تزئینی در شبه‌عنصر بدون دریافت ورودی قرار دارند. کاهش حرکت سیستم انیمیشن را قطع می‌کند.

[Trichromy](https://trichromy.com/) و [دو تصویر کیت خبری](https://heliographe.studio/press/trichromy-presskit) برای فرم، حلقه‌ها و زمینه بررسی شدند. ویدئو در این صفحات پیدا نشد. تصاویر، کد یا نشان تجاری آن‌ها در خروجی قرار نگرفت. [bedimcode](https://github.com/bedimcode/skeuomorphic-toggle-switch) در مخزن بررسی‌شده مجوز مشخصی نداشت. [اسلایدر shadcn](https://ui.shadcn.com/docs/components/base/slider) با مجوز MIT بررسی شد. [Coyote](https://coyoteconcept.com/lab/glitch) و [Text Prism](https://dev.21st.dev/%40nikolas-sapa/components/text-prism-split) در این اجرا خطای ۵۰۰ و ۴۰۳ داشتند. همهٔ کنترل‌ها مستقل نوشته شدند.
