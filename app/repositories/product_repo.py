from app.db.pool import pool

def create_product(sku:str, name:str, category:str, price:float, stock:int) -> dict:
    sql="""INSERT INTO products (sku,name,category,price,stock) 
            VALUES (%s,%s,%s,%s,%s) RETURNING *;
        """
    with pool.connection() as conn:
        with conn.cursor() as cur:
            cur.execute(sql,(sku,name,category,price,stock))
            return cur.fetchone()


def get_product_by_id(product_id:int)->dict|None:
    sql="""SELECT * 
            FROM products 
            WHERE id=%s;
        """

    with pool.connection() as conn:
        with conn.cursor as cur:
            cur.execute(sql,(product_id,))
            return cur.fetchone()



def list_products_by_category(category:str)->list[dict]:
    sql="""SELECT * 
            FROM products 
            WHERE category=%s
            ORDER BY price DESC;
        """

    with pool.connection() as conn:
        with conn.cursor() as cur:
            cur.execute(sql,(category,))
            return cur.fetchone()

def update_product_price(product_id:int, new_price: float)->dict|None:
    sql="""UPDATE products 
            SET price=%s 
            WHERE id=%s RETURNING *;
        """

    with pool.connection() as conn:
        with conn.cursor() as cur:
            cur.execute(sql,(new_price,product_id))
            return cur.fetchone()

def delete_product(product_id:int)->dict|None:
    sql="""DELETE 
            FROM products 
            WHERE id=%s RETURNING *;
        """

    with pool.connection() as conn:
        with conn.cursor() as cur:
            cur.execute(sql,(product_id, ))
            return cur.fetchone()








