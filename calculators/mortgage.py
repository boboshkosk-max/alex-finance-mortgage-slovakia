"""Спрощений калькулятор іпотеки за методикою НБС (орієнтовний, не банківський).

Що рахує:
  1) щомісячну ануїтетну виплату;
  2) максимальну суму за показником DSTI (виплата зі стрес-тестом +2 п. п.);
  3) максимальну суму за показником DTI (ліміт залежить від віку);
  4) початковий внесок за LTV.

Чого НЕ враховує: власні правила банку, винятки, податкові пільги, страхування, інші
кредити (їх можна передати окремо), точні значення прожиткового мінімуму.
Остаточну суму завжди визначає банк.
"""

def annuity_payment(principal: float, annual_rate: float, years: int) -> float:
    """Щомісячна виплата. annual_rate у частках (0.04 = 4 %)."""
    n = years * 12
    r = annual_rate / 12
    if r == 0:
        return principal / n
    return principal * r / (1 - (1 + r) ** -n)


def loan_from_payment(payment: float, annual_rate: float, years: int) -> float:
    """Яку суму можна взяти, якщо щомісячна виплата не більша за payment."""
    n = years * 12
    r = annual_rate / 12
    if r == 0:
        return payment * n
    return payment * (1 - (1 + r) ** -n) / r


def stress_rate(annual_rate: float) -> float:
    """Стрес-тест НБС: ставка +2 п. п., але не вище 6 % (якщо ставка вже вища, лишається своя)."""
    return max(annual_rate, min(annual_rate + 0.02, 0.06))


def dti_limit(age_oldest_borrower: int) -> float:
    """Ліміт DTI (кратність чистого річного доходу): 8 до 40 років, далі мінус 0,25 за кожен рік."""
    if age_oldest_borrower <= 40:
        return 8.0
    return max(8.0 - 0.25 * (age_oldest_borrower - 40), 0.0)


def max_loan(net_monthly_income: float, living_minimum: float, annual_rate: float,
             age_oldest_borrower: int, other_monthly_payments: float = 0.0,
             other_debts_total: float = 0.0, years: int = 30, dsti: float = 0.60) -> dict:
    """Орієнтовна максимальна сума: менше з двох значень (за DSTI і за DTI)."""
    payment_cap = dsti * (net_monthly_income - living_minimum) - other_monthly_payments
    by_dsti = max(loan_from_payment(max(payment_cap, 0), stress_rate(annual_rate), years), 0.0)
    by_dti = max(dti_limit(age_oldest_borrower) * net_monthly_income * 12 - other_debts_total, 0.0)
    best = min(by_dsti, by_dti)
    return {
        "max_loan": round(best, 2),
        "by_dsti": round(by_dsti, 2),
        "by_dti": round(by_dti, 2),
        "limiting_factor": "DSTI" if by_dsti <= by_dti else "DTI",
        "real_monthly_payment": round(annuity_payment(best, annual_rate, years), 2),
    }


def down_payment(property_price: float, ltv: float) -> float:
    """Власний внесок за LTV (0.8 → 20 %, 0.9 → 10 %, 0.7 → 30 %)."""
    return round(property_price * (1 - ltv), 2)


if __name__ == "__main__":
    # Ілюстрація. Значення прожиткового мінімуму тут умовне: підставте актуальне.
    r = max_loan(net_monthly_income=2000, living_minimum=500, annual_rate=0.04,
                 age_oldest_borrower=35)
    print("Орієнтовна максимальна сума:", r)
    for ltv in (0.7, 0.8, 0.9):
        print(f"LTV {int(ltv*100)} %: внесок з 150 000 € =", down_payment(150000, ltv), "€")
