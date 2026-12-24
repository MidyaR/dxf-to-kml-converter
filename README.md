# DXF to KML Converter
# تبدیل DXF به KML

![Python](https://img.shields.io/badge/Python-3.9%2B-blue)
![License](https://img.shields.io/badge/License-MIT-green)
![Platform](https://img.shields.io/badge/Platform-Windows%20%7C%20Linux%20%7C%20macOS-lightgrey)

تبدیل‌کنندهٔ خط فرمان فایل‌های **DXF** با مختصات **UTM** به فایل **KML** با مختصات جغرافیایی **WGS84**، برای نمایش مستقیم در Google Earth و سایر نرم‌افزارهای GIS.

> DXF coordinates are assumed to be in **UTM (meters)**. The script converts them to **WGS84 (EPSG:4326)** longitude/latitude for KML output.

---

## ✨ قابلیت‌ها | Features

- دریافت فایل DXF و **شمارهٔ زون UTM از کاربر** (تعاملی یا از طریق خط فرمان)
- پشتیبانی از زون‌های UTM از **1 تا 60**
- پشتیبانی از هر دو نیمکره:
  - شمالی (`N`): کدهای EPSG از `32601` تا `32660`
  - جنوبی (`S`): کدهای EPSG از `32701` تا `32760`
- تبدیل دقیق مختصات UTM به WGS84 با کتابخانهٔ معتبر `pyproj` (بر پایهٔ PROJ)
- تبدیل عناصر زیر از DXF به KML:

  | عنصر DXF | خروجی در KML |
  |---|---|
  | `POINT` | نقطه (Placemark) |
  | `TEXT` / `MTEXT` | نقطهٔ متنی با متن به‌عنوان نام |
  | `LINE` | خط (LineString) |
  | `LWPOLYLINE` / `POLYLINE` باز | خط (LineString) |
  | `LWPOLYLINE` / `POLYLINE` بسته | چندضلعی (Polygon) |
  | `CIRCLE` | چندضلعی تقریبی با ۷۲ ضلع |

- حفظ نام لایه (Layer) به‌عنوان نام عارضه در فایل KML
- استایل‌بندی خروجی برای Google Earth:
  - نقاط آبی با آیکون دایره‌ای
  - خطوط آبی با ضخامت ۲
  - چندضلعی‌ها با پرشدگی نیمه‌شفاف و حاشیهٔ آبی
  - ارتفاع: `clampToGround` در سطح زمین
- گزارش تعداد عناصر تبدیل‌شده پس از اجرا (`point`، `line`، `polygon`، `text`)
- خروجی خوانا و فرمت‌بندی‌شده (Pretty-printed XML)
- بدون نیاز به نرم‌افزار واسط؛ فقط Python

---

## 📦 نصب کتابخانه‌ها | Installation

### پیش‌نیاز

- Python نسخهٔ 3.9 یا بالاتر — [دانلود Python](https://www.python.org/downloads/)

### نصب با pip

```bash
pip install ezdxf pyproj
```

یا با استفاده از فایل `requirements.txt` موجود در مخزن:

```bash
pip install -r requirements.txt
```

| کتابخانه | کاربرد |
|---|---|
| [`ezdxf`](https://pypi.org/project/ezdxf/) | خواندن و استخراج عناصر از فایل DXF |
| [`pyproj`](https://pypi.org/project/pyproj/) | تبدیل سیستم مختصات UTM ↔ WGS84 |

### دریافت کد

```bash
git clone https://github.com/MidyaR/dxf-to-kml-converter.git
cd <repository>
pip install -r requirements.txt
```

---

## 🚀 نحوه استفاده | Usage

### ساختار دستور

```text
python dxf_to_kml.py <input.dxf> [--zone ZONE] [--hemisphere N|S] [--output OUTPUT.kml]
```

### گزینه‌ها

| گزینه | توضیح | پیش‌فرض |
|---|---|---|
| `input.dxf` | مسیر فایل DXF ورودی (الزامی) | — |
| `--zone` | شمارهٔ زون UTM بین 1 تا 60؛ در صورت حذف، برنامه از کاربر می‌پرسد | تعاملی |
| `--hemisphere` | نیمکرهٔ زون: `N` شمالی یا `S` جنوبی | `N` |
| `--output`, `-o` | نام/مسیر فایل KML خروجی؛ در صورت حذف، با نام فایل ورودی و پسوند `.kml` ساخته می‌شود | `<input>.kml` |

### مثال ۱ — اجرای تعاملی

```bash
python dxf_to_kml.py example.dxf
```

سپس برنامه زون را می‌پرسد:

```text
UTM Zone (1-60) e.g. 39:
```

عدد زون (مثلاً `39`) را وارد کنید. نیمکرهٔ شمالی به‌عنوان پیش‌فرض در نظر گرفته می‌شود.

### مثال ۲ — زون ۳۹ شمالی (بدون سؤال)

```bash
python dxf_to_kml.py example.dxf --zone 39 --hemisphere N
```

خروجی:

```text
example.kml
```

### مثال ۳ — تعیین نام خروجی دلخواه

```bash
python dxf_to_kml.py example.dxf --zone 39 --hemisphere N --output example_zone39.kml
```

### مثال ۴ — نیمکرهٔ جنوبی

```bash
python dxf_to_kml.py survey.dxf --zone 33 --hemisphere S --output survey.kml
```

### مثال کامل (ویندوز)

```powershell
cd C:\Survey
pip install -r requirements.txt
py dxf_to_kml.py example.dxf --zone 39 --hemisphere N
```

> در ویندوز، اگر دستور `python` کار نکرد، از `py` استفاده کنید.

### خروجی نمونهٔ کنسول

```text
Done: example.kml
{'point': 12, 'line': 8, 'polygon': 3, 'text': 5}
```

ساختار پوشه پس از اجرا:

```text
project/
├── dxf_to_kml.py
├── example.dxf
└── example.kml        ← خروجی، قابل باز کردن در Google Earth
```

---

## ⚠️ نکات مهم | Notes

- مختصات فایل DXF باید **UTM برحسب متر** باشند. اگر فایل شما مختصات WGS84 (طول/عرض جغرافیایی) دارد، این تبدیل نباید اعمال شود.
- زون انتخابی باید با زون واقعی داده‌ها مطابقت داشته باشد؛ در غیر این صورت خروجی در محل نادرستی نمایش داده می‌شود.
- ایران عمدتاً در زون‌های **۳۸، ۳۹ و ۴۰ شمالی** قرار دارد.
- عناصر `ARC`، `SPLINE`، `INSERT` و `HATCH` در نسخهٔ فعلی تبدیل نمی‌شوند.

---

## 🛠 توسعه | Development

تابع اصلی تبدیل به‌صورت ماژولار قابل استفاده در کدهای دیگر است:

```python
from dxf_to_kml import convert_dxf_to_kml

output_path, counts = convert_dxf_to_kml(
    input_path="example.dxf",
    zone=39,
    hemisphere="N",
    output_path="example.kml",
)
print(output_path, counts)
```

ساختار کد:

| بخش | توضیح |
|---|---|
| `UTMConverter` | تبدیل مختصات UTM به WGS84 با `pyproj` بر اساس زون و نیمکره |
| `placemark()` | ساخت عارضهٔ KML (نقطه/خط/چندضلعی) همراه با استایل |
| `convert_dxf_to_kml()` | خواندن DXF با `ezdxf` و تولید فایل KML |
| `main()` | رابط خط فرمان (`argparse`) و دریافت تعاملی زون |

---

## 📄 مجوز | License

این پروژه تحت مجوز MIT منتشر شده است.
