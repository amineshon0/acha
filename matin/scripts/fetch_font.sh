#!/usr/bin/env bash
# دانلود فونت فارسی (اگر سیستم فونت فارسی ندارد)
set -e
mkdir -p assets/fonts
curl -sL -o assets/fonts/Vazirmatn-Regular.ttf \
  "https://github.com/rastikerdar/vazirmatn/raw/master/fonts/ttf/Vazirmatn-Regular.ttf"
echo "✅ فونت ذخیره شد: assets/fonts/Vazirmatn-Regular.ttf"
