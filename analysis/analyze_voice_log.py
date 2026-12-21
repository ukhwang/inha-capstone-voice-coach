"""음성 로그 원자료(voice-log-raw-all.csv)에서 세션별 요약표를 다시 계산한다.

사용법: python3 analysis/analyze_voice_log.py data/voice-log-raw-all.csv
결과: 표준 출력에 세션별 지연(중앙값·p95·최대), 125ms 이내 건수, 1초 이상 건수,
      안내 멘트 수·실패 수·TTS 대체 수, 설문(q1/q2/q3)을 출력한다.
보고서의 session-summary.csv 와 같은 값을 확인하는 용도다.
"""
import csv
import statistics
import sys
from collections import defaultdict


def p95(values):
    # 선형 보간(inclusive) 방식. 보고서 표와 계산 방식이 달라 몇 ms 차이가 날 수 있다.
    if len(values) < 2:
        return values[0] if values else None
    return round(statistics.quantiles(values, n=20, method="inclusive")[-1], 1)


def main(path):
    rows = list(csv.DictReader(open(path, encoding="utf-8-sig")))
    by = defaultdict(list)
    for r in rows:
        by[r["session_id"]].append(r)
    cols = ["session", "version", "voice", "browser", "counts", "median_ms", "p95_ms",
            "max_ms", "within125", "over1000", "cue_total", "cue_fail", "cue_tts", "survey"]
    print(",".join(cols))
    for sid, rs in sorted(by.items()):
        counts = [float(r["latency_ms"]) for r in rs if r["type"] == "count" and r["latency_ms"]]
        cues = [r for r in rs if r["type"] == "cue"]
        survey = next((r for r in rs if r["type"] == "survey"), None)
        first = rs[0]
        out = [
            sid, first["version"], first["voice"], first["browser"], len(counts),
            statistics.median(counts) if counts else "",
            p95(counts) if counts else "", max(counts) if counts else "",
            sum(1 for v in counts if v <= 125), sum(1 for v in counts if v >= 1000),
            len(cues), sum(1 for r in cues if r["success"] != "true"),
            sum(1 for r in cues if r["source"] == "tts"),
            f'{survey["q1"]}/{survey["q2"]}/{survey["q3"]}' if survey else "",
        ]
        print(",".join(str(v) for v in out))


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "data/voice-log-raw-all.csv")
