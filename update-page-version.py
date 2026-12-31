#!/usr/bin/env python3
"""تحديث ملفات الموقع بعد كل نشر:
   1) version.json — مانيفست صغير يقرأه التطبيق عشان يحدّث نفسه من غير GitHub API.
   2) index.html — القيم المحفوظة جوه الصفحة عشان زر التحميل يشتغل من أول لحظة.

الاستخدام:
  python3 update-page-version.py <token> <repo> <version> <apk> <versionCode> "<notes>"
"""
import base64, hashlib, json, os, re, sys, urllib.request

API = "https://api.github.com"
OWNER_NAME = "AdawatyApp"
OWNER_MAIL = "293572211+AdawatyApp@users.noreply.github.com"


def call(method, path, token, body=None):
    data = json.dumps(body).encode() if body is not None else None
    req = urllib.request.Request(
        API + path, data=data, method=method,
        headers={"Authorization": "Bearer " + token,
                 "Accept": "application/vnd.github+json",
                 "X-GitHub-Api-Version": "2022-11-28",
                 "Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=60) as r:
        raw = r.read().decode()
        return json.loads(raw) if raw else {}


def put_file(repo, token, path, text, message):
    cur_sha = ""
    try:
        cur = call("GET", "/repos/%s/contents/%s?ref=main" % (repo, path), token)
        cur_sha = cur.get("sha", "")
        old = base64.b64decode(cur["content"]).decode()
        if old == text:
            print("%s already up to date" % path)
            return
    except Exception:
        pass
    body = {"message": message,
            "content": base64.b64encode(text.encode()).decode(),
            "branch": "main",
            "author": {"name": OWNER_NAME, "email": OWNER_MAIL},
            "committer": {"name": OWNER_NAME, "email": OWNER_MAIL}}
    if cur_sha:
        body["sha"] = cur_sha
    call("PUT", "/repos/%s/contents/%s" % (repo, path), token, body)
    print("%s updated" % path)


def total_downloads(repo, token):
    """إجمالي تحميلات كل النسخ من GitHub (download_count على كل أصل)."""
    total, page = 0, 1
    while True:
        rels = call("GET", "/repos/%s/releases?per_page=100&page=%d" % (repo, page), token)
        if not isinstance(rels, list) or not rels:
            break
        for r in rels:
            for a in r.get("assets") or []:
                total += a.get("download_count") or 0
        if len(rels) < 100:
            break
        page += 1
    return total


def main():
    if len(sys.argv) < 6:
        print(__doc__)
        return 2
    token, repo, version, apk, code = sys.argv[1:6]
    notes = sys.argv[6] if len(sys.argv) > 6 else ""
    size = os.path.getsize(apk)
    with open(apk, "rb") as f:
        sha = hashlib.sha256(f.read()).hexdigest()
    url = "https://github.com/%s/releases/download/v%s/adawaty-%s.apk" % (repo, version, version)

    manifest = {
        "versionName": version,
        "versionCode": int(code) if str(code).isdigit() else code,
        "apkUrl": url,
        "sha256": sha,
        "size": size,
        "notes": notes,
    }
    put_file(repo, token, "version.json",
             json.dumps(manifest, ensure_ascii=False, indent=2) + "\n",
             "version.json: %s" % version)

    dl = total_downloads(repo, token)
    html = base64.b64decode(
        call("GET", "/repos/%s/contents/index.html?ref=main" % repo, token)["content"]).decode()
    new, n = re.subn(
        r'version:\s*"[^"]*",\s*\n\s*url:\s*"[^"]*",\s*\n\s*size:\s*\d+,\s*\n\s*sha:\s*"[^"]*"'
        r'(?:\s*,\s*\n\s*downloads:\s*\d+)?',
        'version: "%s",\n    url: "%s",\n    size: %d,\n    sha: "%s",\n    downloads: %d'
        % (version, url, size, sha, dl),
        html, count=1)
    if n != 1:
        print("STATIC block not found in index.html - page not updated")
        return 1
    put_file(repo, token, "index.html", new, "page: point the built-in download button at %s" % version)
    return 0


if __name__ == "__main__":
    sys.exit(main())
