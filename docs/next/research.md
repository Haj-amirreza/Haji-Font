# دفتر منابع و مرز استفاده

### فناوری حروف

- [Slop Sans](https://github.com/context-dot-dev/slopsans) و [دمو](https://slopsans.context.dev) برای هشدار زمینه‌ای، [درست](https://github.com/artlesshand/dorost-font) و [مثال‌های نگارش](https://artlesshand.github.io/dorost-font/) برای فاصله و نیم‌فاصله بررسی شدند. قواعد فارسی و رابط پذیرش دستی جدا نوشته شده‌اند. تغییر متن در خود فونت انجام نمی‌شود.
- [Geist Mono Highlight](https://geist-mono-highlight.vercel.app) برای تفکیک قابلیت رنگ فونت از تحلیل کد و [Iosevka](https://typeof.net/Iosevka/) برای مقایسهٔ نویسه‌های مشابه در کدنویسی بررسی شدند. [Vibe Farsi UI](https://vibefarsi.ir) و [مخزن](https://github.com/TronIsHere/vibefarsiui) به چیدمان راست‌به‌چپ و [استعداد](https://github.com/aminabedi68/Estedad) به بررسی وزن‌ها کمک کردند.
- مرجع پیاده‌سازی شامل [GSUB](https://learn.microsoft.com/en-us/typography/opentype/spec/gsub)، [اتصال عربی](https://learn.microsoft.com/en-us/typography/script-development/arabic) و [HarfBuzz](https://harfbuzz.github.io/) بود. [Community Sans](https://communitysans.com) در زمان بررسی فقط صفحهٔ تماس ارائه کرد.
- صفحات [Neuron](https://glyphs.maxbridgland.com)، [Veritas](https://veritassans.com)، [INBETWEEN](https://etienne.design/tools/inbetween)، [Hack Playground](https://sourcefoundry.org/hack/playground.html)، [FontTools](https://fonttools.readthedocs.io/)، [FontBakery](https://fontbakery.readthedocs.io/) و [پرسش‌های OFL](https://openfontlicense.org/ofl-faq/) در این اجرا پاسخ ۴۰۳ دادند. دربارهٔ این دموها فقط توضیح مسئله مبنا بود. ابزارهای محلی FontTools و FontBakery اجرا شدند و متن مجوزهای همراه فایل‌ها بررسی شد. هیچ مدل تولید تصویر یا تعیین صحت خبر در فونت قرار نگرفته است.
- بررسی مجوز و نحوهٔ استفاده از مراجع ظاهری و هندسی در [کنترل‌ها](../../studio/controls/README.md) و [تکمیل‌گر](../../studio/ink/README.md) ثبت شده است.

### منشأ فایل‌ها

- در بستهٔ Next، فایل catalog.json خانوادهٔ مبنا و [فهرست نسخهٔ ۰٫۲۰۰](../studio/fonts/manifest.json) فایل پایه، URL دقیق و هش را مشخص می‌کنند. کادر، ضرب و پیکسل برگرفته از وزیرمتن، روا از پرستو، برش از قاهره و موج از میخک هستند. [مشخصات سازندگان](../studio/fonts/README.txt) و متن‌های OFL 1.1 و Apache 2.0 همراه بسته‌اند. سهم لاتین Roboto و Lora حفظ شده است. جیبی و دو نمونهٔ کد و نگارش از کادر ساخته شدند. در خانواده‌های کد، طرح ASCII از [JetBrains Mono](https://github.com/JetBrains/JetBrainsMono) با مجوز OFL 1.1 است. نشانی دقیق و هش فایل و مجوز در licenses/mono.json قرار دارند.
- برای اطلس، ستون base در [جدول طراحی](../../sources/atlas/directions.csv) به [نسخه و هش فایل و مجوز](../../sources/atlas/upstream.csv) ارجاع می‌دهد. نام سازندگان در سرآغاز OFL.txt هر پوشه و شرح تغییر در README.txt است. grid به هندسهٔ ترسیم‌شده در پروژه اشاره دارد. نام‌های رزروشدهٔ Arad و Lora برای نام اصلی مشتقات استفاده نشده‌اند. همهٔ فونت‌های تغییر‌یافته نام تازه دارند. [وزیرمتن، آراد، استعداد، ساحل و صمیم](../studio/references/manifest.json) هم در استودیوی اصلی به‌صورت مرجع جداگانه هستند. نسخهٔ صمیم برای اجزای Open Sans به Apache 2.0 اشاره می‌کند. تصاویر و نشان‌ها مشمول مجوز فونت نیستند.
- در بازتوزیع فونت، فایل‌های مجوز، حق مؤلف و منشأ همراه همان نسخه را حفظ کنید. در کارگاه آفلاین امکان دریافت یک‌جای متن مجوزها و منابع تازه در زیر تب‌ها وجود دارد.

### فونت‌های تعاملی و پروژه‌های کوچک

[Chessboard Font](https://chessboardfont.com/) ایدهٔ نمایش وضعیت از روی فرمان تایپی را داد. کد شطرنج استفاده نشد. در این شاخه [GameFont از Gokhan Kurt](https://github.com/gkurt/gamefont/tree/7a60b9d88139799cf4772361124c05fad75d4306) با مجوز MIT مبنای نسخهٔ سه‌بازی است. این بازی‌ها با شکل‌دهی متن عمل می‌کنند. حذف آخرین حرف یک قدم برمی‌گردد. بازی‌های زیر را با حروف لاتین و ویژگی‌های زمینه‌ای فعال امتحان کنید.

| آغاز متن | فرمان |
|---|---|
| `snake` | `wasd` و نقطه برای قدم بعد |
| `sokoban` | `wasd` برای حرکت و `n` برای مرحلهٔ بعد |
| `guess` | واژهٔ انگلیسی پنج‌حرفی |

در هر بازی ۲۰ دنبالهٔ فرمان با HarfBuzz و پیاده‌سازی مرجع مقایسه شد. سازگاری با Word تضمین نشده است.

۹ بازی کوچک [ABA Games](https://github.com/abagames/crisp-game-lib-games) شامل ۸ دوبعدی و یک بازی با عمق شبیه‌سازی‌شده، و یک [نبرد فضایی سه‌بعدی از Mujahidul Islam](https://github.com/mujahidul80/starfighter-3d-space-shooter) در HTML اجرا می‌شوند. بازی‌ها، crisp-game-lib 1.0.2 و Three.js و Tailwind مجوز MIT دارند. [نسخه‌ها و هش‌ها](../../studio/arcade/files.json)، [قفل بسته‌ها](../../studio/arcade/package-lock.json) و متن مجوزها در پایین دمو موجودند. بارگذاری خارجی و ذخیرهٔ رکورد خارج از صفحه حذف شده، صدای بستهٔ ABA غیرفعال است و هر بازی با تعویض قاب متوقف می‌شود.

[پیام Linuxor](https://t.me/Linuxor/7130) به [Sparse 3D](https://github.com/vivandoshi08/sparse-3d-234b/tree/adae9452d9af3fc40e6793a1e9977358b64930c7) رسید. ۲۳۴ بایت، اندازهٔ قطعهٔ پایتون برای تخمین حجم با ۱۷ نمونه است. NumPy، SciPy، داده، شبکهٔ مکعبی ۲۴×۲۴×۲۴ و رندر هزینهٔ جدا دارند. برای تکمیل‌گر از برازش هندسی استفاده شد و کد این پژوهش در آن وارد نشد.

[RepoFA](https://t.me/RepoFA/167) به [QR Font](https://github.com/jimparis/qr-font) و [پیام دیگر](https://t.me/RepoFA/798) به [رندر برداری برای میکروکنترلر](https://github.com/something-Constant/Vector-Font-Rendering-Engine-For-Embedded-MCU) اشاره داشت. جست‌وجوی عمومی AI_in_Projects برای این موضوع یافتهٔ قابل استناد نداد. یوتیوب و X پاسخ ۴۰۳ دادند. [گزارش بررسی ۳۰ کانال](../../data/channel_review.csv) جدا نگهداری شده است.

برای نمونه‌های بعدی، [Fira Code](https://github.com/tonsky/FiraCode) و [picon](https://github.com/yne/picon) سرنخ جایگزینی نشانه‌های محدود، [COLR](https://github.com/googlefonts/colr-gradients-spec) سرنخ پالت و لایهٔ رنگی، و [msdfgen](https://github.com/Chlumsky/msdfgen)، [tiny-renderer](https://github.com/rougier/tiny-renderer) و [QOI](https://github.com/phoboslab/qoi) گزینهٔ بررسی برای رندر و تصویر در برنامه‌اند. این موارد وابستگی نسخهٔ حاضر نیستند. پیش از ورود کد باید مجوز نسخهٔ انتخابی جدا بررسی شود.
