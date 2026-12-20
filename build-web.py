#!/usr/bin/env python3
"""미니앱 페이지(mini-apps/ski-season/index.html)를 GitHub Pages용 정적 웹판으로 옮깁니다.

달라지는 곳은 네 군데뿐입니다.
  1) <head>에 PWA·검색 노출 메타와 manifest·아이콘 링크 추가
  2) 피클 전용 `prompt:` 새로고침 링크 → 페이지를 다시 여는 단추
  3) 아래쪽에 웹판 안내 한 줄
  4) 서비스 워커(sw.js) 등록
(시즌방 주간 이름은 브라우저 localStorage 에 저장되므로 웹판에서는 그 브라우저에만 남습니다.)

사용법:
    python3 build-web.py                       # 이 파일 옆에 index.html을 씁니다
    python3 build-web.py --src ../mini-apps/ski-season/index.html
"""
import argparse
import pathlib
import re

BASE = pathlib.Path(__file__).resolve().parent
CANDIDATES = [
    pathlib.Path("mini-apps/ski-season/index.html"),
    BASE.parent / "mini-apps/ski-season/index.html",
    BASE.parent.parent / "mini-apps/ski-season/index.html",
]

HEAD_ADD = """<title>스키 시즌</title>
<meta name="robots" content="noindex, nofollow">
<meta name="description" content="휘닉스 평창 스키 시즌 — Snow-Forecast·Open-Meteo 고도별(1080·880·680m) 설질 지수, 슬로프 개장 일정, 시즌방 주간 일정, 셔틀·요가 시간표">
<link rel="manifest" href="manifest.json">
<link rel="apple-touch-icon" href="apple-touch-icon.png">
<meta name="apple-mobile-web-app-capable" content="yes">
<meta name="mobile-web-app-capable" content="yes">
<meta name="apple-mobile-web-app-title" content="스키 시즌">
<meta name="apple-mobile-web-app-status-bar-style" content="black-translucent">
<script>window.__SKI_WEB__=true;</script>"""

RELOAD_BUTTON = """    <button class="rf" type="button" onclick="location.reload()" title="페이지를 다시 엽니다">
      <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M20 12a8 8 0 1 1-2.3-5.6M20 4.2V9h-4.8"/></svg>
      새로고침
    </button>"""

FOOT_ADD = """<br>설질 지수는 위 지표를 합산한 참고값<br><span class="webnote">Snow-Forecast 12.20 20:00 발표 + 모자란 날은 Open-Meteo 자동 갱신 · 시즌방 이름은 이 브라우저에만 저장됩니다.</span></p>"""

CSS_ADD = """  button.rf{font-family:var(--ff);cursor:pointer;-webkit-appearance:none}
  button.rf:active{transform:scale(.97)}
  .webnote{color:var(--ink3)}

"""

SW_ADD = """<script>
if ('serviceWorker' in navigator && /^https?:$/.test(location.protocol)) {
  navigator.serviceWorker.register('sw.js');
}
</script>
"""


def find_src(explicit):
    if explicit:
        p = pathlib.Path(explicit)
        assert p.is_file(), f"미니앱 파일을 찾지 못했습니다: {p}"
        return p
    for c in CANDIDATES:
        if c.is_file():
            return c
    raise SystemExit("미니앱 파일(mini-apps/ski-season/index.html)을 찾지 못했습니다. --src 로 지정하세요.")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--src", help="미니앱 페이지 경로")
    ap.add_argument("--out", help="출력 경로 (기본: 이 파일 옆 index.html)")
    args = ap.parse_args()

    src_path = find_src(args.src)
    dst = pathlib.Path(args.out) if args.out else BASE / "index.html"
    out = src_path.read_text(encoding="utf-8")

    # 1) head
    assert out.count("<title>스키 시즌</title>") == 1
    out = out.replace("<title>스키 시즌</title>", HEAD_ADD, 1)

    # 2) prompt: 링크 → 다시 열기 단추
    m = re.search(r'    <a class="rf" href="prompt:[^"]*">.*?</a>', out, re.S)
    assert m, "prompt: 새로고침 링크를 찾지 못했습니다"
    out = out[:m.start()] + RELOAD_BUTTON + out[m.end():]
    assert "prompt:" not in out, "prompt: 링크가 남아 있습니다"

    # 3) 웹판 안내
    assert out.count("<br>설질 지수는 위 지표를 합산한 참고값</p>") == 1
    out = out.replace("<br>설질 지수는 위 지표를 합산한 참고값</p>", FOOT_ADD, 1)

    # 4) CSS + 서비스 워커
    assert out.count("</style>") == 1
    out = out.replace("</style>", CSS_ADD + "</style>", 1)
    assert out.count("</body>") == 1
    out = out.replace("</body>", SW_ADD + "</body>", 1)

    dst.write_text(out, encoding="utf-8")
    print(f"wrote {dst} ({len(out.encode())} bytes) from {src_path}")


if __name__ == "__main__":
    main()
