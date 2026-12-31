#!/usr/bin/env python3
"""تحديث النسخة المحفوظة جوه صفحة index.html على GitHub.

بيخلي زر التحميل يشتغل حتى لو GitHub API مش متاح للزائر (rate limit أو حجب شبكة).
الاستخدام: python3 update-page-version.py <token> <repo> <version> <apk-file>
"""
import base64, hashlib, json, os, re, sys, urllib.error, urllib.request

API = "https://api.github.com"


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


def main():
    token, repo, version, apk = sys.argv[1:5]
    size = os.path.getsize(apk)
    with open(apk, "rb") as f:
        sha = hashlib.sha256(f.read()).hexdigest()
    url = "https://github.com/%s/releases/download/v%s/adawaty-%s.apk" % (repo, version, version)

    cur = call("GET", "/repos/%s/contents/index.html?ref=main" % repo, token)
    html = base64.b64decode(cur["content"]).decode()
    new, n = re.subn(
        r'version:\s*"[^"]*",\s*\n\s*url:\s*"[^"]*",\s*\n\s*size:\s*\d+,\s*\n\s*sha:\s*"[^"]*"',
        'version: "%s",\n    url: "%s",\n    size: %d,\n    sha: "%s"' % (version, url, size, sha),
        html, count=1)
    if n != 1:
        print("STATIC block not found in index.html - page not updated")
        return 1
    if new == html:
        print("page already points at %s" % version)
        return 0
    body = {"message": "page: point the built-in download button at %s" % version,
            "content": base64.b64encode(new.encode()).decode(),
            "branch": "main", "sha": cur["sha"],
            "author": {"name": "AdawatyApp", "email": "293572211+AdawatyApp@users.noreply.github.com"},
            "committer": {"name": "AdawatyApp", "email": "293572211+AdawatyApp@users.noreply.github.com"}}
    call("PUT", "/repos/%s/contents/index.html" % repo, token, body)
    print("page updated to %s" % version)
    return 0


if __name__ == "__main__":
    sys.exit(main())
