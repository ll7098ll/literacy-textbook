# -*- coding: utf-8 -*-
"""
디지털 교과서를 빌드해 GitHub Pages(gh-pages 브랜치)에 올린다.

    python book/tools/publish_pages.py            # 빌드 → 사이트 조립 → gh-pages 강제 갱신
    python book/tools/publish_pages.py --dry-run  # 조립만 하고 올리지 않음

사이트 구성
    /            디지털 교과서 (book/digital 빌드 결과)
    /print/      종이책 조판 시안 PDF (book/pilot)
    /textbooks/  기존 HTML 교과서·지도서

gh-pages 브랜치는 배포 산출물만 담는 브랜치라 매번 커밋 하나로 덮어쓴다.
GitHub Actions 자동 배포를 쓰려면 book/deploy/pages.yml 을 .github/workflows/ 로 옮긴다
(이때 푸시하는 토큰에 workflow 권한이 필요하다).
"""
import argparse
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
BOOK = ROOT / "book"


def run(cmd, cwd, **kw):
    print("$", " ".join(cmd))
    subprocess.run(cmd, cwd=cwd, check=True, shell=(sys.platform == "win32" and cmd[0] == "npm"), **kw)


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--remote", default=None, help="기본값: 이 저장소의 origin 주소")
    args = ap.parse_args()

    run(["npm", "run", "build"], BOOK)
    remote = args.remote or subprocess.run(["git", "remote", "get-url", "origin"], cwd=ROOT, check=True,
                                           capture_output=True, text=True).stdout.strip()
    src_sha = subprocess.run(["git", "rev-parse", "--short", "HEAD"], cwd=ROOT, capture_output=True, text=True).stdout.strip()

    with tempfile.TemporaryDirectory() as tmp:
        site = Path(tmp) / "site"
        shutil.copytree(BOOK / "out" / "digital", site)
        (site / "print").mkdir()
        for pdf in sorted((BOOK / "pilot").glob("*.pdf")):
            shutil.copy(pdf, site / "print" / pdf.name)
        if (ROOT / "textbooks").is_dir():
            shutil.copytree(ROOT / "textbooks", site / "textbooks")
        (site / ".nojekyll").write_text("", encoding="utf-8")
        files = [p for p in site.rglob("*") if p.is_file()]
        print(f"사이트 파일 {len(files)}개, {sum(p.stat().st_size for p in files) / 1e6:.1f}MB")
        if args.dry_run:
            return
        run(["git", "init", "-q", "-b", "gh-pages"], site)
        for key in ("user.name", "user.email"):
            val = subprocess.run(["git", "config", key], cwd=ROOT, capture_output=True, text=True).stdout.strip()
            if val:
                run(["git", "config", key, val], site)
        run(["git", "add", "-A"], site)
        run(["git", "commit", "-q", "-m", f"deploy: 디지털 교과서 ({src_sha or 'local'})"], site)
        run(["git", "push", "-f", remote, "gh-pages"], site)
    print("올렸습니다. 1~2분 뒤 https://ll7098ll.github.io/literacy-textbook/ 에 반영됩니다.")


if __name__ == "__main__":
    main()
