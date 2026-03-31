# UPI Pulse

A behaviorally realistic UPI transaction analytics dashboard built with Python and Streamlit.
Simulates 15,000 Indian users across 6 institution-specific views with 300,000 transactions.

---

## Quick Start

### 1. Install dependencies

```bash
pip install streamlit pandas numpy plotly faker pyarrow
```

### 2. Run the dashboard

```bash
python -m streamlit run app.py
```

Open the URL that appears in your terminal (usually `http://localhost:8501`).

The first run generates the dataset and caches it as `transactions.parquet`.
Every run after that loads instantly from the cache.

---

## Project Structure

```
upi_pulse/
├── app.py               # Streamlit dashboard (all 6 institution views)
├── generate_data.py     # Synthetic dataset generator
├── transactions.parquet # Auto-generated on first run (do not commit)
└── README.md            # This file
```

---

## Dataset Numbers

| Stat | Value |
|---|---|
| Users | 15,000 |
| Transactions | 300,000 (exactly 20 per user) |
| Time Period | 1 Jan 2024 – 31 Dec 2024 |
| Fields per transaction | 24 |

---

## Institution Views

Select your institution from the sidebar dropdown. Each view loads a different
set of charts, insight cards, and analytics tailored to that institution's goals.

| Institution | Core Focus |
|---|---|
| **Bank** | Monthly cycles, demographic spend, risk scatter, activity heatmap |
| **Fintech / UPI App** | Hourly engagement, cashback lift, device breakdown, app share |
| **Government / RBI** | P2P vs merchant by tier, inclusion index, digital literacy |
| **Retail / Merchant** | Peak hour heatmap, basket size histogram, day-of-week sales |
| **Food Delivery Platform** | Food order heatmap, late-night demographics, city ranking |
| **Urban Researcher** | Youth commerce, night economy curves, living environment patterns |

---

## Filters

All filters in the sidebar apply globally to every chart in view.

| Filter | What it does |
|---|---|
| Age Group | Show only selected age brackets |
| City Tier | Metro / Tier-2 / Tier-3 / Rural |
| Income Group | Low / Middle / High |
| Transaction Type | P2P only, Merchant only, or both |
| Month Range | Slide to select Jan–Dec window |
| Device Type | Filter by handset class |
| App Used | Filter to specific UPI apps |
| Period | All / Festival Only / Non-Festival |

**Quick Combo buttons** pre-fill interesting filter combinations instantly:
- *Late-Night Metro Youth* → age 18–25 + metro + all types
- *Rural Low-Income P2P* → rural + low income + P2P only
- *Festival Season All* → festival-flagged transactions only

You can combine any filters freely. The transaction count in the top bar
updates live to show how many records match the current filter state.

---

## Synthetic Data Logic

This section explains every behavioral decision in `generate_data.py`.

### Why synthetic data looks real

Real UPI data is not uniformly distributed. A student at midnight in Bengaluru
behaves completely differently from a retired person in a rural town at 10 AM.
The generator encodes these differences through **causal chains**, not random draws.

---

### User Profile Generation

Every user attribute is derived from upstream attributes, not drawn independently.

#### Age Group Distribution

```
16-18   →  7%
18-22   →  17%
23-25   →  13%
26-40   →  30%   ← largest segment (working adults drive most UPI)
41-55   →  21%
55+     →  12%
```

The weights reflect India's working-age population with UPI adoption rates applied.
The 26-40 cohort is largest because salaried adults perform the widest variety
of UPI payments — utilities, groceries, school fees, online shopping.

#### City Tier Distribution

```
Metro   →  37%
Tier-2  →  31%
Tier-3  →  19%
Rural   →  13%
```

UPI penetration in India is highest in metros and drops off in rural areas,
though rural growth is the fastest. These weights capture the current state.

#### Occupation → Income Chain

Occupation is first drawn from what is realistic for each age group:
- Students can only be students or part-time workers
- 26-40 users can be salaried, business owners, homemakers, or government employees
- 55+ users are retired, business owners, or homemakers

Income is then drawn based on occupation:
- Students are always low income (they have no independent salary)
- Business owners roll between middle and high (skewed high)
- Salaried workers get a realistic spread: 25% low, 55% middle, 20% high
- Government employees skew middle
- Retired users split between low and middle

This prevents nonsensical combinations like a student with high income
or a retired user being salaried.

#### City Tier → Digital Literacy → Device Type Chain

Digital literacy is drawn from city tier:

```
Metro:  5% low, 30% medium, 65% high
Tier-2: 15% low, 45% medium, 40% high
Tier-3: 30% low, 50% medium, 20% high
Rural:  55% low, 35% medium, 10% high
```

Device type is then drawn from digital literacy:

```
Low literacy:    60% low-end Android, 35% mid-range, 5% premium
Medium literacy: 20% low-end Android, 55% mid-range, 25% premium
High literacy:   5% low-end Android,  35% mid-range, 60% premium
```

This means a rural user is very likely to have a low-end Android,
while a metro user is very likely to have a mid-range or premium phone.
The chain ensures the device distribution is geographically realistic.

#### App Preference by City Tier

```
Metro:  PhonePe 36%, Google Pay 38%, Paytm 14%, BHIM 5%, Amazon Pay 7%
Tier-2: PhonePe 38%, Google Pay 30%, Paytm 22%, BHIM 7%, Amazon Pay 3%
Tier-3: PhonePe 30%, Google Pay 25%, Paytm 30%, BHIM 12%, Amazon Pay 3%
Rural:  PhonePe 25%, Google Pay 20%, Paytm 35%, BHIM 18%, Amazon Pay 2%
```

Paytm and BHIM hold stronger shares in smaller towns and rural areas.
Google Pay dominates metros alongside PhonePe. This reflects real market data.

#### Living Environment by Age Group

- 16-18 → family household or hostel
- 18-22 → hostel, shared apartment, or family household
- 23-25 → shared apartment, independent professional, or family household
- 26-40 → family household or independent professional
- 41+ → family household

This is used in the Urban Researcher view to show that hostel residents
have the highest late-night transaction rates of any living environment.

---

### Transaction Generation

Each user generates exactly 20 transactions, spread randomly across 2024.

#### Timestamp Logic

Each age group has a hand-crafted 24-hour probability distribution:

**16-18, 18-22 (Students)**
- Heavy evening (6 PM–11 PM) and late-night (11 PM–3 AM)
- Reflects hostel lifestyle, online food ordering, late study sessions
- Almost no transactions before 6 AM

**23-25 (Young Professionals)**
- Morning commute spike (7–9 AM)
- Lunch hour spike (12–2 PM)
- Evening grocery/food spike (6–10 PM)
- Mild late-night tail (10 PM–12 AM)

**26-40 (Working Adults)**
- Strong morning commute (7–10 AM)
- Office lunch (12–2 PM)
- Evening shopping/groceries (5–9 PM)
- Very rare after 11 PM

**41-55, 55+ (Older Adults)**
- 9 AM–8 PM window only
- Peaks mid-morning and mid-afternoon
- Essentially zero after 9 PM

All distributions have a small floor value (0.05) so no hour is completely
impossible — real life always has edge cases.

#### Merchant Category Selection

The category probability is computed from three factors simultaneously:

1. **Age group** — a student weights food delivery and entertainment highly;
   a 50-year-old weights utilities and medical heavily
2. **City tier** — rural users have food delivery weighted down by 85%
   (almost no delivery infrastructure); metro users have cab and food boosted
3. **Hour of day** — restaurant payments spike at lunch hour (12–2 PM);
   grocery spikes in the evening (6–9 PM); food delivery spikes late at night

All three inputs combine multiplicatively, then are normalised to a probability
vector. This creates the realistic pattern where a student in a metro at midnight
gets a very different transaction category from a rural retiree at 10 AM.

#### P2P vs Merchant Split

Base probabilities are set by city tier:
```
Metro:  22% P2P
Tier-2: 33% P2P
Tier-3: 50% P2P
Rural:  65% P2P
```

Young users (18-25) add 10 percentage points to P2P (bill splitting, group dinners).
Older users (41+) subtract 8 percentage points (prefer direct merchant payments).

This produces the observed pattern where rural P2P dominance is far higher
than metro, and young users in any location split payments more.

#### Transaction Amount — Log-Normal Distribution

Amounts are drawn from a **log-normal distribution**, not a uniform one.

Log-normal is used because real payment data has a long right tail:
most transactions are small (₹50–₹300), but a few are very large (₹10,000+).
A uniform or normal distribution would produce artificial clustering around
a midpoint that doesn't match real behaviour.

The mean of the distribution is set by:
- Age group × income group → base range (lower bound, upper bound)
- Merchant category multiplier (e.g. Education = 2.2×, Recharge = 0.35×)
- Amount is clipped to (lower bound, upper bound) after drawing

Example base ranges:
```
18-22, low income:   ₹80  – ₹700
26-40, middle:       ₹400 – ₹8,000
41-55, high:         ₹1,000 – ₹20,000
```

#### End-of-Month Low Balance Effect

If the transaction falls on day 25 or later, the amount is multiplied by
a random factor between 0.50 and 0.80. This simulates the real pattern
where people run low on funds near month-end and make smaller payments.

#### Festival Amount Boost

Transactions during festival windows (Diwali, Holi, Eid, Navratri, Christmas,
New Year) get a random 1.20–1.80× multiplier applied to the amount,
but only for shopping-adjacent categories: Retail Shopping, Food Delivery,
Travel, Restaurant, Entertainment.

Utility payments and medical payments are not boosted by festivals.

#### Weekend Leisure Boost

Transactions on Saturday and Sunday in leisure categories
(Restaurant, Entertainment, Retail Shopping, Food Delivery) get a mild
1.05–1.30× multiplier. This reflects the real pattern of higher weekend
discretionary spending.

#### Cashback

- 18% probability on Merchant transactions (not P2P)
- Amount = min(10% of transaction amount, ₹100)
- Used in the Fintech view to compute cashback lift analysis

#### Festival Flag

Set to 1 if the transaction date falls within any of these windows:

```
New Year:   Jan 1–2
Holi:       Mar 24–26
Eid:        Apr 10–12
Navratri:   Oct 1–10
Diwali:     Oct 20–24
Christmas:  Dec 24–26
```

#### Late-Night Flag

Set to 1 if hour >= 23 or hour < 4. Used across multiple views to
identify the 11 PM–4 AM activity cluster.

---

## Key Patterns the Data Produces

Because all the behavioral rules above work together, the generated data
naturally shows these patterns without any post-hoc manipulation:

- **Students in hostels** have the highest late-night transaction rates
- **Rural users** have P2P-dominant transaction profiles with low average values
- **Festival months** (October) spike in value for shopping categories
- **Day 1–5 of each month** shows higher-value transactions (rent, utilities)
- **Day 25–31** shows lower-value transactions (low balance)
- **Metro cities** have the highest average transaction values and merchant share
- **Food delivery** spikes sharply at midnight among 18-25 age group
- **Older users (40+)** are almost absent from late-night activity
- **Cashback transactions** pull slightly higher average amounts

These patterns are emergent — they are not hardcoded outcomes, but the result
of many small behavioral rules interacting across 300,000 transactions.

---

## Customisation

To change dataset size, edit the top of `generate_data.py`:

```python
NUM_USERS     = 15_000   # change this
TXNS_PER_USER = 20       # change this
```

Then delete `transactions.parquet` and rerun to regenerate.

---

## Tech Stack

| Tool | Purpose |
|---|---|
| Python 3.9+ | Core language |
| Pandas | Data manipulation and aggregation |
| NumPy | Probability distributions, log-normal draws |
| Plotly | Interactive charts (heatmaps, bar, scatter, pie, line) |
| Streamlit | Dashboard framework |
| PyArrow | Parquet file format for fast caching |
