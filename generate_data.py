"""
generate_data.py — UPI Pulse Synthetic Dataset Generator
=========================================================
Produces exactly 15,000 user profiles and 300,000 transactions
(15,000 users × 20 transactions each).

Every behavioral decision here is documented inline.
"""

import pandas as pd
import numpy as np
import os
import random
from datetime import datetime, timedelta

# ── Reproducibility ────────────────────────────────────────────────────────────
np.random.seed(42)
random.seed(42)

NUM_USERS        = 15_000
TXNS_PER_USER    = 20          # exactly 20 per user → 300,000 total
OUTPUT_PATH      = os.path.join(os.path.dirname(__file__), "transactions.parquet")

# ── Reference tables ───────────────────────────────────────────────────────────
MONTHS_MAP = {1:"Jan",2:"Feb",3:"Mar",4:"Apr",5:"May",6:"Jun",
              7:"Jul",8:"Aug",9:"Sep",10:"Oct",11:"Nov",12:"Dec"}

CITIES = {
    "metro":  ["Mumbai","Delhi","Bengaluru","Chennai","Hyderabad",
               "Kolkata","Pune","Ahmedabad"],
    "tier2":  ["Jaipur","Lucknow","Surat","Indore","Bhopal","Patna",
               "Nagpur","Coimbatore","Visakhapatnam","Kochi"],
    "tier3":  ["Udaipur","Shimla","Jammu","Agartala","Shillong",
               "Bilaspur","Raipur","Guwahati"],
    "rural":  ["Nandurbar","Barwani","Dindori","Surguja",
               "Bijapur","Narayanpur","Malkangiri"],
}

MERCHANT_CATEGORIES = [
    "Food Delivery","Grocery","Restaurant","Retail Shopping",
    "Cab/Transport","Utilities","Medical","Education",
    "Entertainment","Donations","Recharge","Travel",
]

APPS = ["PhonePe","Google Pay","Paytm","BHIM","Amazon Pay"]

# Festivals: (name, month, days_of_month)
FESTIVALS = [
    ("New Year",    1,  [1, 2]),
    ("Holi",        3,  [24, 25, 26]),
    ("Eid",         4,  [10, 11, 12]),
    ("Navratri",    10, list(range(1, 11))),
    ("Diwali",      10, [20, 21, 22, 23, 24]),
    ("Christmas",   12, [24, 25, 26]),
]


def is_festival(month: int, day: int) -> int:
    for _, m, days in FESTIVALS:
        if m == month and day in days:
            return 1
    return 0


# ══════════════════════════════════════════════════════════════════════════════
# USER PROFILE GENERATION
# ══════════════════════════════════════════════════════════════════════════════

def generate_users() -> pd.DataFrame:
    """
    Build 15,000 user profiles where every attribute is causally linked
    to upstream attributes — not drawn independently.

    Chain:
      city_tier → digital_literacy → device_type
      age_group → occupation → income_group
      age_group → living_environment
      city_tier → preferred_app
    """

    # ── Age group weights ──────────────────────────────────────────────────────
    # Mirrors India's working-age population distribution with UPI usage weighting.
    # 26-40 is largest because that cohort drives the bulk of merchant payments.
    AGE_GROUPS   = ["16-18","18-22","23-25","26-40","41-55","55+"]
    AGE_WEIGHTS  = [0.07,    0.17,   0.13,   0.30,   0.21,   0.12]

    # ── City tier weights ──────────────────────────────────────────────────────
    # India's UPI penetration is highest in metro; rural is growing but smaller.
    TIER_WEIGHTS = {"metro":0.37, "tier2":0.31, "tier3":0.19, "rural":0.13}

    # ── Occupations allowed per age group ─────────────────────────────────────
    OCC_BY_AGE = {
        "16-18": ["student"],
        "18-22": ["student","student","student","part-time worker"],
        "23-25": ["salaried","salaried","self-employed","student"],
        "26-40": ["salaried","salaried","business owner","homemaker","government employee"],
        "41-55": ["salaried","business owner","homemaker","government employee"],
        "55+":   ["retired","business owner","homemaker"],
    }

    # ── Income group per occupation ────────────────────────────────────────────
    # Students are always low; business owners skew high; etc.
    def income_for_occ(occ: str) -> str:
        if occ in ["student","part-time worker","homemaker"]:
            return "low"
        elif occ == "government employee":
            return np.random.choice(["low","middle","high"], p=[0.15,0.65,0.20])
        elif occ == "salaried":
            return np.random.choice(["low","middle","high"], p=[0.25,0.55,0.20])
        elif occ == "self-employed":
            return np.random.choice(["low","middle","high"], p=[0.20,0.50,0.30])
        elif occ == "business owner":
            return np.random.choice(["middle","high"], p=[0.45,0.55])
        elif occ == "retired":
            return np.random.choice(["low","middle"], p=[0.50,0.50])
        return "middle"

    # ── Digital literacy distribution per city tier ────────────────────────────
    # Metro residents have more exposure to smartphones and internet.
    LIT_BY_TIER = {
        "metro":  [0.05, 0.30, 0.65],
        "tier2":  [0.15, 0.45, 0.40],
        "tier3":  [0.30, 0.50, 0.20],
        "rural":  [0.55, 0.35, 0.10],
    }
    LIT_LEVELS = ["low","medium","high"]

    # ── Device type distribution per digital literacy ─────────────────────────
    DEV_BY_LIT = {
        "low":    [0.60, 0.35, 0.05],
        "medium": [0.20, 0.55, 0.25],
        "high":   [0.05, 0.35, 0.60],
    }
    DEVICES = ["low-end Android","mid-range smartphone","premium smartphone"]

    # ── App preference per city tier ───────────────────────────────────────────
    # PhonePe dominates metros; Paytm retains stronger share in smaller towns;
    # BHIM is government-promoted so higher in rural.
    APP_BY_TIER = {
        "metro":  [0.36, 0.38, 0.14, 0.05, 0.07],
        "tier2":  [0.38, 0.30, 0.22, 0.07, 0.03],
        "tier3":  [0.30, 0.25, 0.30, 0.12, 0.03],
        "rural":  [0.25, 0.20, 0.35, 0.18, 0.02],
    }

    # ── Living environment per age group ──────────────────────────────────────
    LIVING_BY_AGE = {
        "16-18": ["family household","hostel"],
        "18-22": ["hostel","shared apartment","family household"],
        "23-25": ["shared apartment","independent professional","family household"],
        "26-40": ["family household","independent professional"],
        "41-55": ["family household"],
        "55+":   ["family household"],
    }

    users = []
    tier_keys   = list(TIER_WEIGHTS.keys())
    tier_vals   = list(TIER_WEIGHTS.values())

    for uid in range(NUM_USERS):
        age_group   = np.random.choice(AGE_GROUPS, p=AGE_WEIGHTS)
        city_tier   = np.random.choice(tier_keys,  p=tier_vals)
        city        = random.choice(CITIES[city_tier])
        occupation  = random.choice(OCC_BY_AGE[age_group])
        income      = income_for_occ(occupation)
        gender      = np.random.choice(["Male","Female","Other"], p=[0.54,0.44,0.02])
        digital_lit = np.random.choice(LIT_LEVELS, p=LIT_BY_TIER[city_tier])
        device      = np.random.choice(DEVICES,    p=DEV_BY_LIT[digital_lit])
        app         = np.random.choice(APPS,        p=APP_BY_TIER[city_tier])
        living_env  = random.choice(LIVING_BY_AGE[age_group])

        users.append({
            "user_id":           f"U{uid:05d}",
            "age_group":         age_group,
            "gender":            gender,
            "occupation":        occupation,
            "income_group":      income,
            "city_tier":         city_tier,
            "city":              city,
            "digital_literacy":  digital_lit,
            "device_type":       device,
            "preferred_app":     app,
            "living_environment":living_env,
        })

    return pd.DataFrame(users)


# ══════════════════════════════════════════════════════════════════════════════
# BEHAVIORAL HELPERS
# ══════════════════════════════════════════════════════════════════════════════

def hour_probability(age_group: str) -> np.ndarray:
    """
    Return a 24-element probability vector for transaction timing.

    Rules:
      16-18, 18-22  →  heavy evening + late-night (study/hostel lifestyle)
      23-25         →  morning commute + evening, mild late-night
      26-40         →  commute hours + early evening; almost nothing post-11pm
      41-55, 55+    →  9am–8pm window; barely any late-night
    """
    w = np.full(24, 0.05)   # floor so every hour has a nonzero probability

    if age_group in ("16-18", "18-22"):
        w[6:9]   += 0.4
        w[12:14] += 1.2
        w[18:23] += 3.0
        w[23:24] += 2.0
        w[0:3]   += 2.5
        w[3:6]   += 0.2

    elif age_group == "23-25":
        w[7:9]   += 1.8
        w[12:14] += 2.0
        w[18:22] += 2.8
        w[22:24] += 0.6
        w[0:2]   += 0.3

    elif age_group == "26-40":
        w[7:10]  += 2.2
        w[12:14] += 2.0
        w[17:21] += 2.8
        w[21:23] += 0.4

    else:   # 41-55, 55+
        w[8:12]  += 2.8
        w[14:18] += 2.0
        w[18:20] += 1.5

    return w / w.sum()


def merchant_category_weights(age_group: str, city_tier: str, hour: int) -> np.ndarray:
    """
    Return probability weights over MERCHANT_CATEGORIES based on the
    intersection of who the user is, where they live, and what time it is.

    This creates the 'messy' human pattern — a student at midnight in a metro
    gets a very different basket than a retired person in a rural town at 10am.
    """
    idx = {c: i for i, c in enumerate(MERCHANT_CATEGORIES)}
    w   = np.ones(len(MERCHANT_CATEGORIES))

    # Age-based category inclinations ─────────────────────────────────────────
    if age_group in ("16-18", "18-22"):
        w[idx["Food Delivery"]] += 6 if (hour >= 22 or hour < 4) else 3
        w[idx["Restaurant"]]    += 2
        w[idx["Entertainment"]] += 3
        w[idx["Recharge"]]      += 3
        w[idx["Cab/Transport"]] += 2

    elif age_group == "23-25":
        w[idx["Food Delivery"]] += 3
        w[idx["Grocery"]]       += 2
        w[idx["Utilities"]]     += 2
        w[idx["Cab/Transport"]] += 3
        w[idx["Retail Shopping"]] += 2

    elif age_group == "26-40":
        w[idx["Grocery"]]       += 3
        w[idx["Utilities"]]     += 4
        w[idx["Medical"]]       += 2
        w[idx["Education"]]     += 3
        w[idx["Retail Shopping"]] += 2

    else:   # 41+
        w[idx["Utilities"]]     += 5
        w[idx["Medical"]]       += 4
        w[idx["Grocery"]]       += 3
        w[idx["Donations"]]     += 3
        w[idx["Recharge"]]      += 2

    # City-tier adjustments ────────────────────────────────────────────────────
    if city_tier == "rural":
        w[idx["Food Delivery"]]  *= 0.15   # almost no delivery infrastructure
        w[idx["Entertainment"]]  *= 0.30
        w[idx["Cab/Transport"]]  *= 0.40
        w[idx["Grocery"]]        += 3      # kirana stores dominate

    elif city_tier == "metro":
        w[idx["Food Delivery"]]  += 3
        w[idx["Cab/Transport"]]  += 3
        w[idx["Entertainment"]]  += 2

    elif city_tier == "tier3":
        w[idx["Food Delivery"]]  *= 0.50
        w[idx["Utilities"]]      += 2

    # Time-of-day adjustments ──────────────────────────────────────────────────
    if 7 <= hour < 9:
        w[idx["Recharge"]]      += 1
        w[idx["Cab/Transport"]] += 2       # morning commute
    if 12 <= hour < 14:
        w[idx["Restaurant"]]    += 4       # lunch hour
        w[idx["Food Delivery"]] += 2
    if 18 <= hour < 21:
        w[idx["Grocery"]]       += 4       # evening grocery run
        w[idx["Restaurant"]]    += 3
    if hour >= 22 or hour < 4:
        w[idx["Food Delivery"]] += 4       # midnight cravings
        w[idx["Cab/Transport"]] += 2       # late cab rides

    w = np.maximum(w, 0.01)
    return w / w.sum()


def transaction_amount(age_group: str, income_group: str,
                        merchant_category: str, festival: bool) -> float:
    """
    Draw a transaction amount from a log-normal distribution.

    Log-normal is used because real payment distributions have a long right tail —
    most payments are small, but a few are very large.

    The mean is set by age × income × category multiplier.
    """
    # Base range (lo, hi) by age × income ──────────────────────────────────────
    base = {
        ("16-18",  "low"):    (50,   400),
        ("18-22",  "low"):    (80,   700),
        ("18-22",  "middle"): (100,  900),
        ("23-25",  "low"):    (150,  2000),
        ("23-25",  "middle"): (200,  3000),
        ("23-25",  "high"):   (300,  5000),
        ("26-40",  "low"):    (200,  4000),
        ("26-40",  "middle"): (400,  8000),
        ("26-40",  "high"):   (800,  15000),
        ("41-55",  "low"):    (200,  3500),
        ("41-55",  "middle"): (500,  9000),
        ("41-55",  "high"):   (1000, 20000),
        ("55+",    "low"):    (100,  2500),
        ("55+",    "middle"): (300,  6000),
        ("55+",    "high"):   (500,  12000),
    }.get((age_group, income_group), (100, 2000))

    # Category multiplier ──────────────────────────────────────────────────────
    cat_mult = {
        "Food Delivery":   0.55,
        "Grocery":         0.80,
        "Restaurant":      0.90,
        "Retail Shopping": 1.40,
        "Cab/Transport":   0.50,
        "Utilities":       1.30,
        "Medical":         1.60,
        "Education":       2.20,
        "Entertainment":   0.85,
        "Donations":       0.65,
        "Recharge":        0.35,
        "Travel":          2.80,
        "P2P Transfer":    0.70,
    }.get(merchant_category, 1.0)

    lo  = max(20, int(base[0] * cat_mult))
    hi  = max(lo + 50, int(base[1] * cat_mult))
    mu  = np.log((lo + hi) / 2)
    amt = np.random.lognormal(mean=mu, sigma=0.65)
    amt = float(np.clip(amt, lo, hi))

    # Festival boost on shopping-adjacent categories ───────────────────────────
    if festival and merchant_category in ("Retail Shopping","Food Delivery",
                                           "Travel","Restaurant","Entertainment"):
        amt *= np.random.uniform(1.20, 1.80)

    return round(amt, 2)


def p2p_probability(age_group: str, city_tier: str) -> float:
    """
    Probability that a given transaction is peer-to-peer rather than merchant.

    Rural users rely more on P2P (less merchant infrastructure).
    Younger users split bills more often.
    """
    base = {"metro":0.22, "tier2":0.33, "tier3":0.50, "rural":0.65}[city_tier]
    if age_group in ("18-22","23-25"):
        base += 0.10    # roommate splits, group dinners
    elif age_group in ("41-55","55+"):
        base -= 0.08    # older adults prefer direct merchant payments
    return float(np.clip(base, 0.05, 0.90))


# ══════════════════════════════════════════════════════════════════════════════
# TRANSACTION GENERATION
# ══════════════════════════════════════════════════════════════════════════════

def generate_transactions(users_df: pd.DataFrame) -> pd.DataFrame:
    """
    For each user, generate exactly TXNS_PER_USER transactions.

    Key behavioral rules applied here:
      1. Timestamp drawn from the user's age-specific hourly probability curve.
      2. Day-of-month shift: extra bill/rent transactions cluster in days 1-5;
         transactions thin out near end-of-month (day 25+) to simulate low balance.
      3. Merchant category is drawn from the joint (age, tier, hour) distribution.
      4. P2P vs Merchant is decided first; if P2P, category becomes "P2P Transfer".
      5. Amount drawn from log-normal scaled by (age, income, category).
      6. Festival flag drives a multiplicative amount boost on eligible categories.
      7. Weekend flag drives a mild amount boost on leisure categories.
      8. Cashback: 18% chance on merchant payments, capped at ₹100.
    """
    START_DATE = datetime(2024, 1, 1)
    END_DATE   = datetime(2024, 12, 31)
    DATE_SPAN  = (END_DATE - START_DATE).days   # 365

    records = []

    for _, user in users_df.iterrows():
        age_group  = user["age_group"]
        city_tier  = user["city_tier"]
        income     = user["income_group"]
        h_probs    = hour_probability(age_group)
        p2p_prob   = p2p_probability(age_group, city_tier)

        for t in range(TXNS_PER_USER):
            # ── Timestamp ─────────────────────────────────────────────────────
            day_offset    = np.random.randint(0, DATE_SPAN)
            base_date     = START_DATE + timedelta(days=day_offset)
            day_of_month  = base_date.day
            month         = base_date.month

            # Monthly cycle: randomly skip some end-of-month transactions
            # to reflect low-balance behavior (but we still need exactly 20,
            # so we just jitter the probability of a *late* timestamp).
            # Instead of skipping (which breaks the count guarantee), we
            # re-weight: if day >= 25, amounts will be smaller (handled below).

            hour   = int(np.random.choice(24, p=h_probs))
            minute = np.random.randint(0, 60)
            ts     = base_date.replace(hour=hour, minute=minute)

            # ── Payment type ──────────────────────────────────────────────────
            is_p2p       = np.random.random() < p2p_prob
            payment_type = "P2P" if is_p2p else "Merchant"

            # ── Merchant category ─────────────────────────────────────────────
            if is_p2p:
                merchant_cat = "P2P Transfer"
            else:
                cat_w        = merchant_category_weights(age_group, city_tier, hour)
                merchant_cat = np.random.choice(MERCHANT_CATEGORIES, p=cat_w)

            # ── Flags ─────────────────────────────────────────────────────────
            fest_flag       = is_festival(month, day_of_month)
            is_weekend      = ts.weekday() >= 5
            late_night_flag = 1 if (hour >= 23 or hour < 4) else 0

            # ── Amount ────────────────────────────────────────────────────────
            amt = transaction_amount(age_group, income, merchant_cat, bool(fest_flag))

            # End-of-month low-balance effect: shrink amounts for day >= 25
            if day_of_month >= 25:
                amt = round(amt * np.random.uniform(0.50, 0.80), 2)

            # Weekend leisure boost
            if is_weekend and merchant_cat in ("Restaurant","Entertainment",
                                                "Retail Shopping","Food Delivery"):
                amt = round(amt * np.random.uniform(1.05, 1.30), 2)

            # ── Cashback ──────────────────────────────────────────────────────
            cashback = 0.0
            if payment_type == "Merchant" and np.random.random() < 0.18:
                cashback = round(min(amt * 0.10, 100.0), 2)

            records.append({
                "transaction_id":      f"T{len(records):07d}",
                "user_id":             user["user_id"],
                "age_group":           age_group,
                "gender":              user["gender"],
                "city_tier":           city_tier,
                "city":                user["city"],
                "occupation":          user["occupation"],
                "income_group":        income,
                "transaction_type":    payment_type,
                "merchant_category":   merchant_cat,
                "transaction_amount":  amt,
                "timestamp":           ts,
                "hour":                hour,
                "day_of_week":         ts.strftime("%A"),
                "day_of_month":        day_of_month,
                "month":               month,
                "month_name":          MONTHS_MAP[month],
                "device_type":         user["device_type"],
                "app_used":            user["preferred_app"],
                "cashback_applied":    cashback,
                "festival_period_flag":fest_flag,
                "late_night_flag":     late_night_flag,
                "digital_literacy":    user["digital_literacy"],
                "living_environment":  user["living_environment"],
            })

    df = pd.DataFrame(records)
    print(f"  Users:        {NUM_USERS:,}")
    print(f"  Transactions: {len(df):,}")
    print(f"  Txns/user:    {len(df)//NUM_USERS}")
    return df


# ══════════════════════════════════════════════════════════════════════════════
# PUBLIC ENTRY POINT
# ══════════════════════════════════════════════════════════════════════════════

def get_or_generate() -> pd.DataFrame:
    """Load cached parquet if it exists, otherwise generate and cache."""
    if os.path.exists(OUTPUT_PATH):
        print("Loading cached dataset...")
        return pd.read_parquet(OUTPUT_PATH)

    print("Generating UPI Pulse synthetic dataset...")
    users_df = generate_users()
    txn_df   = generate_transactions(users_df)
    txn_df.to_parquet(OUTPUT_PATH, index=False)
    print(f"  Saved → {OUTPUT_PATH}")
    return txn_df


if __name__ == "__main__":
    df = get_or_generate()
    print("\nSample:")
    print(df.head(3).to_string())
    print("\nColumn dtypes:")
    print(df.dtypes)
