# Homework 2 - Web Server Implementation

این پوشه شامل پیاده‌سازی سرور وب برای سوال ۱۰ از تمرین دوم درس شبکه‌های کامپیوتری است.

## ساختار پوشه

```
HW2/
├── README.md                    # این فایل
├── src/                         # فایل‌های کد منبع
│   ├── webserver.py            # سرور وب ساده
│   ├── webserver_multithreaded.py  # سرور وب چند رشته‌ای
│   └── test_client.py          # کلاینت تست
├── static/                      # فایل‌های HTML
│   ├── HelloWorld.html         # صفحه تست ساده
│   └── index.html              # صفحه اصلی
├── docs/                        # مستندات
│   ├── IMPLEMENTATION_SUMMARY.md
│   └── reorganization_plan.md
└── papers/                      # فایل‌های PDF و LaTeX
    ├── HW2_CN 2.pdf            # سوالات تمرین
    ├── HomeWork2.tex           # پاسخ تمرین
    ├── solutions.tex           # پاسخ‌های تفصیلی
    ├── Template___Student/     # قالب LaTeX برای گزارش
    └── Template___Student.zip  # آرشیو قالب
```

## نحوه استفاده

> **نکته مهم**: تمام فایل‌های سرور باید از داخل پوشه `src/` اجرا شوند.

### 1. اجرای سرور ساده

```bash
cd src
python3 webserver.py
```

سرور بر روی پورت 6790 اجرا می‌شود.

### 2. اجرای سرور چند رشته‌ای

```bash
cd src
python3 webserver_multithreaded.py
```

این نسخه قابلیت پردازش همزمان چند درخواست را دارد و بر روی پورت 6780 اجرا می‌شود.

### 3. تست با مرورگر

در مرورگر خود به آدرس‌های زیر مراجعه کنید:

- `http://localhost:6790/HelloWorld.html`
- `http://localhost:6790/index.html`
- `http://localhost:6790/nonexistent.html` (برای تست خطای 404)

### 4. تست با کلاینت

```bash
cd src

# تست فایل موجود
python3 test_client.py localhost 6790 HelloWorld.html

# تست فایل ناموجود (خطای 404)
python3 test_client.py localhost 6790 nonexistent.html
```

### 5. تست با curl

```bash
# تست موفق
curl http://localhost:6790/HelloWorld.html

# تست خطا
curl http://localhost:6790/nonexistent.html

# خروجی کامل
curl -v http://localhost:6790/index.html
```

## ویژگی‌های پیاده‌سازی شده

### سرور ساده (webserver.py)

- ✅ پشتیبانی از پروتکل HTTP/1.1
- ✅ مدیریت درخواست‌های GET
- ✅ شناسایی خودکار نوع محتوا
- ✅ مدیریت خطای 404
- ✅ برنامه‌نویسی سوکت با TCP/IP

### سرور چند رشته‌ای (webserver_multithreaded.py)

- ✅ تمام ویژگی‌های سرور ساده
- ✅ پردازش همزمان چند درخواست
- ✅ استفاده از ماژول threading
- ✅ لاگ‌گیری درخواست‌ها
- ✅ خاموش‌سازی صحیح با Ctrl+C

### کلاینت تست (test_client.py)

- ✅ رابط خط فرمان
- ✅ ارسال درخواست GET
- ✅ نمایش پاسخ سرور
- ✅ مدیریت خطاهای اتصال

## انواع محتوا پشتیبانی شده

- HTML: `text/html`
- JavaScript: `application/javascript`
- CSS: `text/css`
- PNG: `image/png`
- JPEG: `image/jpeg`
- GIF: `image/gif`

## مستندات

### فایل‌های توضیحات
- [خلاصه پیاده‌سازی](./docs/IMPLEMENTATION_SUMMARY.md) - توضیحات کامل پیاده‌سازی
- [طرح سازماندهی](./docs/reorganization_plan.md) - طرح سازماندهی پروژه

### فایل‌های تمرین
- [سوالات تمرین](./papers/HW2_CN%202.pdf) - متن سوالات
- [پاسخ تمرین](./papers/HomeWork2.tex) - پاسخ نوشتاری
- [پاسخ‌های تفصیلی](./papers/solutions.tex) - پاسخ‌های مشروح فارسی
- [قالب LaTeX](./papers/Template___Student/) - قالب آماده برای گزارش‌نویسی

## نکات فنی

- سرور از سوکت‌های TCP/IP استفاده می‌کند
- از پروتکل HTTP/1.1 برای ارتباط استفاده می‌شود
- سرور چند رشته‌ای می‌تواند به صورت موازی چندین درخواست را مدیریت کند
- تمام فایل‌های HTML در پوشه `static/` قرار دارند
