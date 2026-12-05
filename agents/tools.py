import os 
import psycopg
from dotenv import load_dotenv

load_dotenv()
DB_URL = os.getenv("DATABASE_URL")

def find_customer(email):
    with psycopg.connect(DB_URL) as conn:
        row = conn.execute("SELECT id, name, address FROM customers WHERE email = %s" , (email,)).fetchone()
    if row is None:
        return {"found" : False}
    return {"found" : True, "id": row[0] , "name": row[1] , "address" : row[2]}

def match_product(search_text):
    with psycopg.connect(DB_URL) as conn:
        rows = conn.execute("SELECT id ,code, name, price, stock FROM products WHERE name ILIKE %s OR code ILIKE %s",
                            (f"%{search_text}%",f"%{search_text}%")).fetchall()
        print("rows" , rows)
    matches = [{"id": row[0], "code": row[1], "name": row[2] , "price": row[3], "stock": row[4]} for row in rows]
    return {"count" : len(matches) , "matches" : matches}



def check_stock(product_id , quantity):
    with psycopg.connect(DB_URL) as conn:
        row = conn.execute("SELECT name, stock FROM products WHERE id = %s" , (product_id,)).fetchone()
    if row is None:
        return {"found" : False}

    name, stock = row
    return {
        "found" : True,
        "product" : name,
        "requested": quantity,
        "in_stock" : stock,
        "enough" : stock >= quantity,
    }

def create_order(customer_id, items, status):
    with psycopg.connect(DB_URL) as conn:
        order_id = conn.execute(
            "INSERT INTO orders(customer_id , status) VALUES (%s , %s) RETURNING id",
            (customer_id , status),
        ).fetchone()[0]

        for item in items:
            conn.execute(
                "INSERT INTO order_items (order_id, product_id, quantity) VALUES (%s , %s , %s)",
                (order_id ,item["product_id"], item["quantity"]),
            )
    return {
        "created" : True,
        "order_id" : order_id,
        "customer_id" : customer_id,
        "items" : items,
        "status" : status,
    }

if __name__ == "__main__":
    # print(find_customer('ravi@saktifab.in'))
    # print(find_customer('ravi56@saktifab.in'))
    # print(find_customer('rakesh@empower.in'))
    # print(match_product('hinge'))

    # print(check_stock(1, 78)) #pass
    # print(check_stock(8, 78)) #fail
    # print(check_stock(1, 120)) #pass
    # print(check_stock(3, 120)) #fail


    print(create_order(2,[{"product_id" : 1 , "quantity": 100}, {"product_id" : 2 , "quantity": 80}], "draft_order"))