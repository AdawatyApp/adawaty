#!/usr/bin/env bash
# نشر نسخة جديدة من «أدواتي» على GitHub Releases
# الاستخدام:
#   GH_TOKEN=ghp_xxx ./publish-release.sh /downloads/adawaty-2.2.171.apk "ملاحظات الإصدار"
set -euo pipefail

REPO="AdawatyApp/adawaty"
API="https://api.github.com"
TOKEN="${GH_TOKEN:-}"
APK="${1:-}"
NOTES="${2:-}"
VERSION_CODE="${3:-}"

die() { echo "خطأ: $*" >&2; exit 1; }

[ -n "$TOKEN" ] || die "حط التوكن في GH_TOKEN قبل التشغيل."
[ -n "$APK" ] || die "محتاج مسار ملف الـ APK."
[ -f "$APK" ] || die "الملف مش موجود: $APK"

BASE="$(basename "$APK" .apk)"
VERSION="${BASE#adawaty-}"
TAG="v$VERSION"
SIZE="$(stat -c%s "$APK")"
SHA="$(sha256sum "$APK" | cut -d' ' -f1)"
ASSET_NAME="$(basename "$APK")"

echo "النسخة: $VERSION"
echo "الحجم:  $SIZE بايت"
echo "SHA-256: $SHA"

# 1) إنشاء الإصدار
BODY="$(printf '%s\n\nالحجم: %s بايت\nSHA-256: %s\n' "$NOTES" "$SIZE" "$SHA")"
PAYLOAD="$(VERSION="$VERSION" TAG="$TAG" BODY="$BODY" python3 - <<'PY'
import json, os
print(json.dumps({
    "tag_name": os.environ["TAG"],
    "name": "أدواتي " + os.environ["VERSION"],
    "body": os.environ["BODY"],
}))
PY
)"

REL="$(curl -sS -X POST \
  -H "Authorization: Bearer $TOKEN" \
  -H "Accept: application/vnd.github+json" \
  -H "X-GitHub-Api-Version: 2022-11-28" \
  "$API/repos/$REPO/releases" -d "$PAYLOAD")"

REL_ID="$(printf '%s' "$REL" | python3 -c 'import json,sys;d=json.load(sys.stdin);print(d.get("id",""))' 2>/dev/null || true)"
if [ -z "$REL_ID" ]; then
  echo "رد GitHub:" >&2
  printf '%s\n' "$REL" >&2
  die "فشل إنشاء الإصدار."
fi
echo "اتعمل الإصدار: https://github.com/$REPO/releases/tag/$TAG"

# 2) رفع الـ APK على الإصدار
ASSET="$(curl -sS -X POST \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/vnd.android.package-archive" \
  --data-binary @"$APK" \
  "https://uploads.github.com/repos/$REPO/releases/$REL_ID/assets?name=$ASSET_NAME")"

URL="$(printf '%s' "$ASSET" | python3 -c 'import json,sys;d=json.load(sys.stdin);print(d.get("browser_download_url",""))' 2>/dev/null || true)"
if [ -z "$URL" ]; then
  echo "رد GitHub:" >&2
  printf '%s\n' "$ASSET" >&2
  die "فشل رفع الملف."
fi

# 3) الصفحة نفسها تشاور على النسخة الجديدة، عشان زر التحميل يشتغل
#    حتى لو GitHub API مش متاح للزائر (rate limit أو حجب شبكة).
#    وبيحدّث version.json اللي التطبيق بيقراه عشان يحدّث نفسه.
python3 "$(dirname "$0")/update-page-version.py" "$TOKEN" "$REPO" "$VERSION" "$APK" "${VERSION_CODE:-}" "$NOTES" \
  || echo "تحذير: ملفات الموقع ما اتحدثتش، لازم تتظبط بإيد."

echo "لينك التحميل المباشر: $URL"
echo "صفحة التحميل: https://adawatyapp.github.io/adawaty/"
