import json
import os
import sys
import time

import psycopg
from dotenv import load_dotenv

sys.path.append(os.path.abspath(
    (os.path.join(os.path.dirname(__file__), ".."))
    ))
from agents.agent import run_agent

load_dotenv()
DB_URL = os.getenv("DATABASE_URL")
HERE = os.path.dirname(__file__)


def reset_orders():
    with psycopg.connect(DB_URL) as conn:
        conn.execute("TRUNCATE order_items, orders RESTART IDENTITY")


def get_saved_order():
    with psycopg.connect(DB_URL) as conn:
        order = conn.execute(
            """SELECT o.id, c.name, o.status
            FROM orders o JOIN customers c ON c.id = o.customer_id
            ORDER BY o.id DESC LIMIT 1"""
        ).fetchone()
        if order is None:
            return None
        items = conn.execute(
            """SELECT p.name, oi.quantity
            FROM order_items oi JOIN products p ON p.id = oi.product_id
            WHERE oi.order_id = %s""",
            (order[0],),
        ).fetchall()
    return {"customer": order[1], "decision": order[2], "items": set(items)}


def check(expected, saved):
    if saved is None:
        return ["no order was created"]
    problems = []
    if saved["customer"] != expected["customer"]:
        problems.append(f"customer: got {saved['customer']}")
    if saved["decision"] != expected["decision"]:
        problems.append(f"decision: got {saved['decision']}")
    if expected["decision"] == "draft_order":
        expected_items = {(i["product"], i["quantity"]) for i in expected["items"]}
        if saved["items"] != expected_items:
            problems.append(f"items: got {saved['items']}")
    return problems


with open(os.path.join(HERE, "test_cases.json")) as f:
    test_cases = json.load(f)

passed = 0
for case in test_cases:
    reset_orders()
    run_agent(f"From: {case['from']}\n\n{case['email']}")
    problems = check(case["expected"], get_saved_order())

    if problems:
        print(f"FAIL  {case['id']}: {'; '.join(problems)}")
    else:
        print(f"PASS  {case['id']}")
        passed += 1
    time.sleep(2)

print(f"\nScore: {passed}/{len(test_cases)}")