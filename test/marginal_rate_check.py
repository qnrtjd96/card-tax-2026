"""한계세율 추천(총급여 → 예상 과세표준 → 한계세율) 교차검증.

index.html의 estTaxable()/marginalRate()와 같은 식을 파이썬으로 옮겨
2026년 귀속 소득세법 제55조 기본세율 구간(1,400만 / 5,000만 / 8,800만 / 1.5억 / 3억)의
경계 총급여와 추천 세율을 확인한다.

가정(본인 1인): 근로소득공제 + 국민연금 4.5%(연 7,644만 상한 근사)
+ 건강보험 3.545% + 장기요양 0.459% + 고용보험 0.9% + 기본공제 150만원.
"""
import json


def labor_deduction(sal):
    if sal <= 5_000_000:
        d = sal * 0.7
    elif sal <= 15_000_000:
        d = 3_500_000 + (sal - 5_000_000) * 0.4
    elif sal <= 45_000_000:
        d = 7_500_000 + (sal - 15_000_000) * 0.15
    elif sal <= 100_000_000:
        d = 12_000_000 + (sal - 45_000_000) * 0.05
    else:
        d = 14_750_000 + (sal - 100_000_000) * 0.02
    return min(d, 20_000_000)


def est_taxable(sal):
    np = 0.045 * min(sal, 76_440_000)
    ins = sal * (0.03545 + 0.00459 + 0.009)
    return max(0, sal - labor_deduction(sal) - np - ins - 1_500_000)


def marginal_rate(sal):
    t = est_taxable(sal)
    if t <= 14_000_000:
        return 6
    if t <= 50_000_000:
        return 15
    if t <= 88_000_000:
        return 24
    if t <= 150_000_000:
        return 35
    return 38


def crossing(taxable_target):
    lo, hi = 0.0, 500_000_000.0
    for _ in range(80):
        mid = (lo + hi) / 2
        if est_taxable(mid) < taxable_target:
            lo = mid
        else:
            hi = mid
    return hi


CASES = [
    ("3,600만", 36_000_000, 15),
    ("5,000만", 50_000_000, 15),
    ("6,500만", 65_000_000, 15),
    ("7,160만", 71_600_000, 24),
    ("8,000만", 80_000_000, 24),
    ("1억", 100_000_000, 24),
    ("1억 2,000만", 120_000_000, 35),
    ("2억", 200_000_000, 38),
]

if __name__ == "__main__":
    out = {
        "crossings": {
            "6%→15% (과세표준 1,400만)": round(crossing(14_000_000) / 10_000),
            "15%→24% (과세표준 5,000만)": round(crossing(50_000_000) / 10_000),
            "24%→35% (과세표준 8,800만)": round(crossing(88_000_000) / 10_000),
            "35%→38% (과세표준 1.5억)": round(crossing(150_000_000) / 10_000),
        },
        "cases": [],
        "failed": 0,
    }
    for name, sal, expected in CASES:
        got = marginal_rate(sal)
        ok = got == expected
        if not ok:
            out["failed"] += 1
        out["cases"].append({
            "total_salary": name, "taxable_est": round(est_taxable(sal)),
            "rate": got, "expected": expected, "ok": ok,
        })
    print(json.dumps(out, ensure_ascii=False, indent=1))
