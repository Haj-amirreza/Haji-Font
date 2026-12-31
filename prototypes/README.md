# Haji Font · 0.101 · نمونه‌های آزمایشی

برای نصب، فایل TTF را از بسته باز کنید و در مدیر فونت سیستم نصب کنید. نام‌ها Haji Kadr، Haji Zarb و Haji Rava هستند. هر خانواده یک سبک ثابت دارد. برای توزیع، متن‌های مجوز و این اعلان را همراه فایل‌ها نگه دارید. آزمون خوانایی انسانی و سازگاری با نرم‌افزارهای تدوین و موتور بازی هنوز انجام نشده است.

## شمارنده و زمان‌سنج

برای ارقام فارسی هم‌عرض، ویژگی OpenType با نام tnum را فعال کنید. در CSS از `font-variant-numeric: tabular-nums` یا `font-feature-settings: "tnum" 1` استفاده کنید. با خاموش بودن این قابلیت، فاصلهٔ عادی حروف و ارقام حفظ می‌شود. نرم‌افزار یا موتور بازی باید از این ویژگی پشتیبانی کند.

در ۰٫۱۰۱ برای روا، نگاشت ارقام فارسی ۰ تا ۹ به شکل هم‌عرض اضافه شد. در کادر و ضرب حالا ۷ و ۸ هم‌عرض از همان فرم طراحی‌شدهٔ فارسی استفاده می‌کنند. منبع شکل‌های ۰، ۷ و ۸ در پوشهٔ sources قابل‌ویرایش است. [گزارش آزمون](../docs/tabular.md)

## Modification notice

Copyright 2026 Haji Font contributors for the new outlines. These modified fonts and the supplied SVG digit sources are distributed under the SIL Open Font License 1.1. No endorsement by upstream designers is implied. Each study instantiates one weight, revises Persian digits 0, 7 and 8 and dot outlines, and changes naming, version and vendor metadata. Version 0.101 adds Persian tabular figures to Rava and updates tabular forms of the custom digits in Kadr and Zarb. Original attribution and license metadata are retained in the fonts. See data/verified.csv in the repository for exact inputs.

- Haji Kadr (620) and Haji Zarb (880) derive from Vazirmatn by Saber Rastikerdar. Copyright 2015 The Vazirmatn Project Authors (https://github.com/rastikerdar/vazirmatn). See Vazirmatn-OFL.txt. Upstream describes early DejaVu 2.35 origins and identifies Latin data from Roboto Variable v3.004 under Apache 2.0 (https://github.com/davelab6/Roboto-Classic). See Apache-2.0.txt. The Latin design is inherited.
- Haji Rava (650) derives from Parastoo by Saber Rastikerdar. Copyright 2015 The Parastoo Project Authors (license file) and Copyright 2016 The Parastoo Project Authors (font metadata). See Parastoo-OFL.txt and https://github.com/googlefonts/parastoo-font for Latin integration. Copyright 2011 The Lora Project Authors (https://github.com/cyrealtype/Lora-Cyrillic), with Reserved Font Name "Lora". See Lora-OFL.txt.

License sources in addition to pinned font inputs:
https://www.apache.org/licenses/LICENSE-2.0.txt
https://github.com/google/fonts/blob/main/ofl/lora/OFL.txt
