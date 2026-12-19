#!/usr/bin/env python3
"""Cost of keeping one pre-agent database copy for 24 hours, per agent per day.
Listed prices read Dec 19, 2026: getfloo.com/pricing, neon.com/docs/introduction/plans,
supabase.com docs (backups, branching usage). Modeled, not measured bills.
Model: 10 GiB database, 1 GiB of changes per day, copy or branch kept one day.
"""
DB_GIB = 10
CHANGES_GIB_PER_DAY = 1

# Floo listed: storage 0.627586/GiB-month, instant restore 0.358549/GiB-month,
# compute 0.37074/CU-hour, $3/database-month minimum (usage counts toward it).
floo_copy_storage_day = DB_GIB * 0.627586 / 30
floo_history_day = CHANGES_GIB_PER_DAY * 8 * 0.358549 / 30  # 8-day kept window

# Neon Launch listed: compute $0.106/CU-hour, storage $0.35/GB-month,
# history $0.20/GB-month up to 7 days, 10 branches/project included,
# extra branches $1.50/branch-month. Child branch storage bills on changes,
# so a fresh copy-on-write branch adds about $0 storage on day one.
neon_extra_branch_day = 1.50 / 30
neon_history_day = CHANGES_GIB_PER_DAY * 7 * 0.20 / 30

# Supabase listed: preview branch Micro compute $0.01344/hour, branches start
# without data; PITR add-on about $100/month per project for 7-day retention.
supabase_branch_day = 0.01344 * 24
supabase_pitr_day = 100 / 30

rows = [
    ("Floo copy, storage modeled at full size", floo_copy_storage_day),
    ("Floo instant-restore history, 8 days of churn", floo_history_day),
    ("Neon branch beyond the 10 included", neon_extra_branch_day),
    ("Neon history, 7 days of churn", neon_history_day),
    ("Supabase preview branch, Micro, no data in it", supabase_branch_day),
    ("Supabase PITR add-on, 7-day retention", supabase_pitr_day),
]
for name, cost in rows:
    print(f"{name:52s} ${cost:.4f} per agent-day")
print()
print("Measured probe database: 56 MB. Floo copy storage modeled:",
      f"${0.052 * 0.627586 / 30:.5f} per day")
