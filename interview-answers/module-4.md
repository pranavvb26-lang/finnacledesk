# Module 4 Interview Answers

## Questions Covered by Module 4
- **Q3**: What is the agent not allowed to do, and how is that enforced? (partial)
- **Q6**: Which data structure or algorithm does your system rely on, and why?
- **Q7**: What does one answer cost, and how slow is it? (partial)
- **Q8**: What did you build, and how did you work? (partial)

---

## Q3: Security - AI Cannot Approve Claims

In Module 4, the model was **not allowed to approve a claim**. The pure-Python `decide_claim()` in `claim_rules.py` enforced FIN-001 (meal limit), FIN-003 (submission deadline), and FIN-008 (duplicate check), while anything uncertain went to manager review.

**How it's enforced:**
```python
# In claim_rules.py
def decide_claim(claim, employee, earlier_claims):
    # Check FIN-001: meal limit
    if claim.category == 'meal' and claim.amount > employee.meal_limit:
        return Decision(status='manager_review', failed=['FIN-001'])
    
    # Check FIN-003: 30-day deadline
    if days_since_expense > 30:
        return Decision(status='refused', rule='FIN-003')
    
    # Check FIN-008: duplicate
    if is_duplicate(claim, earlier_claims):
        return Decision(status='refused', rule='FIN-008')
    
    # Passed all checks
    return Decision(status='approved', rule='AUTO-001')
```

**Key points:**
- Decision logic is **pure Python code**, not AI
- Rules are enforced deterministically
- AI only extracts receipt data; it doesn't decide approval

**Testing proof (RC-14 integration check):**
- Receipt: ₹1,800 meal at "GRAND CENTRAL" on 2026-12-05
- Confirmed by employee: "yes"
- System approved it automatically under **AUTO-001**
- The receipt-reading AI made no decision about approval—only extracted the amount, vendor, and date
- Proves the Python code, not the AI, made the approval decision

---

## Q6: Data Structures and Algorithms (Module 4)

### Decision Table (Rule Card)
**What it is:** A CSV file (`rule_card.csv`) mapping employee grades to meal limits

**Why it matters:** A limit changes without a code change. HR can update the CSV, and the system immediately uses new limits without redeploying.

**Implementation:**
```python
# rule_card.csv
rule_id,parameter,grade,value
FIN-001,meal_limit_per_meal,1,500
FIN-001,meal_limit_per_meal,2,800
FIN-001,meal_limit_per_meal,3,1500
```

**Example:** Grade 3 employee has ₹1,500 meal limit; Grade 2 has ₹800.

### Duplicate Check (Set of Tuples)
**What it is:** A set of `(vendor, date)` pairs from the employee's earlier claims

**Why it matters:** Each duplicate check is **one lookup**, however many claims there are. Using a set makes the check O(1) instead of O(n).

**Implementation:**
```python
earlier_pairs = set()
for claim in earlier_claims:
    normalized_vendor = claim.vendor.strip().lower()
    earlier_pairs.add((normalized_vendor, claim.expense_date))

# Check new claim
new_pair = (new_claim.vendor.strip().lower(), new_claim.expense_date)
if new_pair in earlier_pairs:
    # Duplicate found
```

**Normalization:** Vendor names are normalized by ignoring capitalization and extra spaces, so "GRAND CENTRAL" and "grand central" are treated as duplicates.

---

## Q7: Cost and Latency (Module 4 contribution)

Receipt processing adds:
- **1 vision API call** to read the receipt image (~1,350-1,400 input tokens including image)
- **1-2 follow-up calls** for confirmation and filing

**Example from testing (RC-14):**
- Vision call: 1,358 input tokens, 175 output tokens, ~2.63 seconds
- Confirmation call: Similar token count
- Total: ~2,700 input tokens, ~350 output tokens, ~5-6 seconds total

**Cost calculation:**
- Vision calls cost the same as text calls for Gemini
- Average receipt processing: ~$0.001-0.002

---

## Q8: What I Built (Module 4)

I built the automatic claim decision system with rule enforcement and duplicate detection.

**What was given:**
- Receipt reading implementation
- Database schema for claims
- Rule card CSV structure
- Test framework

**What I built:**
- `claim_rules.py`: Pure Python rule enforcement
- `decide_claim()` function with FIN-001, FIN-003, FIN-008 checks
- Duplicate detection with normalized vendor names
- Rule card loading and lookup
- Integration with receipt reading
- Tests proving rules are enforced correctly

**Git tag:** (Check git log for Module 4 completion tag)

**Key done checks:**
- RC-14 (₹1,800 meal): Approved under AUTO-001 (under Grade 3 limit)
- RC-07 duplicate: Refused under FIN-008 (duplicate vendor + date)
- RC-08 too old: Refused under FIN-003 (over 30 days)
- Proved the Python code enforces rules, not the AI

**Workflow:** Followed G.U.I.D.E. methodology with all documentation in `guide-history/module-4/`.

**One recommendation I rejected:**
- Kiro suggested adding a grace period for the 30-day deadline
- I kept it strict at 30 days exactly, as specified in the handbook
- Reason: The rule should match the handbook precisely; any flexibility should come from updating the handbook first
