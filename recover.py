#!/usr/bin/env python3
"""Recover a dropped table and mass-deleted rows from a Floo Postgres copy.

Usage: recover.py copy_url.txt source_url.txt
The copy is the database floo db branch printed a connection string for.
The source is production, which keeps its post-incident writes: every
merge below is insert-only, nothing in the source is overwritten.
"""
import json, subprocess, sys, time

try:
    import psycopg
except ImportError:
    subprocess.check_call([sys.executable, "-m", "pip", "install", "-q", "psycopg[binary]==3.2.3"])
    import psycopg

copy_url = open(sys.argv[1]).read().strip()
source_url = open(sys.argv[2]).read().strip()
t0 = time.time()
def step(name, **kw):
    print(json.dumps({"step": name, "elapsed_s": round(time.time() - t0, 3), **kw}), flush=True)

with psycopg.connect(copy_url) as copy, psycopg.connect(source_url) as src:
    step("connected")
    # 1. Recreate the dropped table's schema in the source.
    src.execute("""create table if not exists orders(
        id bigint primary key,
        customer_id bigint not null,
        amount_cents bigint not null,
        status text not null,
        note text not null,
        created_at timestamptz not null)""")
    src.commit()
    existing = src.execute("select count(*) from orders").fetchone()[0]
    assert existing == 0, f"orders already holds {existing} rows, refusing to merge blind"
    step("orders schema recreated")
    # 2. Stream the whole table back with COPY, no row-by-row inserts.
    n = 0
    with copy.cursor().copy("copy orders to stdout") as out, \
         src.cursor().copy("copy orders from stdin") as into:
        for chunk in out:
            into.write(chunk); n += bytes(chunk).count(b"\n")
    src.commit(); step("orders copied", approx_rows=n)
    # 3. Restore deleted customers through a temp table, insert-only,
    #    so the post-incident customer in the source survives.
    src.execute("create temp table customers_restore (like customers)")
    with copy.cursor().copy("copy customers to stdout") as out, \
         src.cursor().copy("copy customers_restore from stdin") as into:
        for chunk in out:
            into.write(chunk)
    cur = src.execute("""insert into customers select * from customers_restore
                         on conflict (id) do nothing""")
    restored_customers = cur.rowcount
    src.commit(); step("customers merged", restored=restored_customers)
    # 4. Index and foreign key last: building them after the load is faster.
    src.execute("create index orders_customer_idx on orders(customer_id)")
    src.execute("""alter table orders add constraint orders_customer_fk
                   foreign key (customer_id) references customers(id)""")
    src.commit(); step("index and fk rebuilt")
    # 5. Verify counts and checksums against the copy, plus post-incident rows.
    check = """select (select count(*) from customers),
                      (select coalesce(sum(balance_cents),0) from customers),
                      (select count(*) from orders),
                      (select coalesce(sum(amount_cents),0) from orders),
                      (select coalesce(sum(hashtext(status||note)),0) from orders),
                      (select count(*) from payments)"""
    print(json.dumps({"copy_check": [str(x) for x in copy.execute(check).fetchone()]}))
    print(json.dumps({"source_check": [str(x) for x in src.execute(check).fetchone()]}))
    print(json.dumps({"post_incident_customer": src.execute(
        "select count(*) from customers where id=999999").fetchone()[0],
        "post_incident_payment": src.execute(
        "select count(*) from payments where id=999999").fetchone()[0]}))
step("done")
