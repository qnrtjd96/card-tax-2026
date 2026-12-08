"""2026년 귀속 신용카드 등 소득공제 독립 참조 구현 (JS와 교차검증용).

근거: 조세특례제한법 제126조의2 (2026.9.18. 시행본), 국세청 연말정산 안내.
- 최저사용금액 = 총급여 × 25%
- 공제율: 신용 15%, 체크·직불·선불·현금영수증 30%, 전통시장·대중교통 40%, 문화체육 30%(총급여 7천만 이하)
- 문턱 차감: 낮은 공제율 구간부터
- 기본한도: 7천만 이하 300/350/400, 초과 250/275/300 (자녀 0/1/2+)
- 추가한도: 7천만 이하 300, 초과 200
"""
import json

def compute(salary, credit, debit, market=0, culture=0, kids=0):
    low = salary <= 70_000_000
    th = int(salary * 0.25)
    K = culture if low else 0
    base = credit*0.15 + debit*0.30 + market*0.40 + K*0.30
    t = th
    cut = 0.0
    takeC = min(credit, t); cut += takeC*0.15; t -= takeC
    takeD = min(debit + K, t); cut += takeD*0.30; t -= takeD
    takeM = min(market, t); cut += takeM*0.40; t -= takeM
    raw = max(0.0, base - cut)
    basic_limit = ([3_000_000, 3_500_000, 4_000_000] if low else [2_500_000, 2_750_000, 3_000_000])[kids]
    add_limit = 3_000_000 if low else 2_000_000
    basic = min(raw, basic_limit)
    excess = raw - basic
    add_cap = market*0.40 + (K*0.30 if low else 0)
    extra = max(0.0, min(excess, add_cap, add_limit))
    total = basic + extra
    used = credit + debit + market + K
    return {
        "threshold": th, "basicLimit": basic_limit, "maxLimit": basic_limit + add_limit,
        "used": used, "raw": round(raw), "basic": round(basic), "extra": round(extra), "total": round(total),
    }

CASES = [
    dict(name="5,000만 / 신용1,500·체크600", salary=50_000_000, credit=15_000_000, debit=6_000_000),
    dict(name="4,000만 / 신용만 2,500", salary=40_000_000, credit=25_000_000, debit=0),
    dict(name="4,000만 / 체크만 2,500 (한도 캡)", salary=40_000_000, credit=0, debit=25_000_000),
    dict(name="8,000만·자녀2 / 신용3,000·체크1,000", salary=80_000_000, credit=30_000_000, debit=10_000_000, kids=2),
    dict(name="6,000만 / 문턱 미달 1,200", salary=60_000_000, credit=6_000_000, debit=6_000_000),
    dict(name="5,000만·자녀1 / 신용3,000·체크2,000", salary=50_000_000, credit=30_000_000, debit=20_000_000, kids=1),
    dict(name="5,000만 / 전통시장 300 추가", salary=50_000_000, credit=15_000_000, debit=6_000_000, market=3_000_000),
    dict(name="3,600만 / 신용1,000·체크1,000", salary=36_000_000, credit=10_000_000, debit=10_000_000),
]

if __name__ == "__main__":
    out = [dict(c, expected=compute(**{k: v for k, v in c.items() if k != "name"})) for c in CASES]
    print(json.dumps(out, ensure_ascii=False, indent=1))
