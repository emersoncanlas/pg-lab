from app.db.pool import pool
from app.repositories.product_repo import (
    delete_product,
    get_product_by_id,
    update_product_price,
    list_products_by_category,
    create_product

)

#(sku:str, name:str, category:str, price:float, stock:int)
"""

def get_product_by_id(product_id:int)->dict|None:
"""
def run_tests()->None:
    # a1=create_product("1","faafsfas","Beauty",20.00,10)
    # a2=create_product("2","dadadada","Essential",25.00,15)
    # a3=create_product("3","adadad","Beauty",10.00,20)
    # print ("Created:",a1,a2,a3, sep=",")
    
    print("Fetched id: ", 1)
    print("Category list: ", list_products_by_category("Beauty"))
    res=update_product_price(2,1999.00)
    print("response: ", res)

if __name__=="__main__" :
    try:
        run_tests()
    finally:
        pool.close()