from fastapi import FastAPI

app = FastAPI()

products = [
    {"id": 1, "name": "Smartphone", "price": 699, "category": "Electronics", "in_stock": True},
    {"id": 2, "name": "Headphones", "price": 199, "category": "Electronics", "in_stock": True},
    {"id": 3, "name": "Coffee Maker", "price": 99, "category": "Home Appliances", "in_stock": False},
    {"id": 4, "name": "Desk Lamp", "price": 49, "category": "Furniture", "in_stock": True},

    #Newly added products
    {"id": 5, "name": "Laptop Stand", "price": 39, "category": "Accessories", "in_stock": True},
    {"id": 6, "name": "Mechanical Keyboard", "price": 129, "category": "Electronics", "in_stock": True},
    {"id": 7, "name": "Webcam", "price": 89, "category": "Electronics", "in_stock": True}
]

@app.get("/products")
def get_products():
    return {
        "products": products,
        "total": len(products)
    }

#New Endpoint
@app.get("/products/category/{category_name}")
def get_products_by_category(category_name: str):
    filtered_products = [
        product for product in products
        if product["category"].lower() == category_name.lower()
    ]

    if not filtered_products:
        return {"error": "No products found in this category"}

    return {
        "products": filtered_products,
        "total": len(filtered_products)
    }

@app.get("/products/instock")
def get_instock_products():
    in_stock_products = [
        product for product in products
        if product["in_stock"] == True
    ]

    return {
        "in_stock_products": in_stock_products,
        "count": len(in_stock_products)
    }

@app.get("/store/summary")
def get_store_summary():
    total_products = len(products)

    in_stock_count = len([
        product for product in products if product["in_stock"]
    ])

    out_of_stock_count = total_products - in_stock_count

    categories = list(set([
        product["category"] for product in products
    ]))

    return {
        "store_name": "My E-commerce Store",
        "total_products": total_products,
        "in_stock": in_stock_count,
        "out_of_stock": out_of_stock_count,
        "categories": categories
    }

@app.get("/products/search/{keyword}")
def search_products(keyword: str):
    matched_products = [
        product for product in products
        if keyword.lower() in product["name"].lower()
    ]

    if not matched_products:
        return {"message": "No products matched your search"}

    return {
        "products": matched_products,
        "total": len(matched_products)
    }

@app.get("/products/deals")
def get_product_deals():
    if not products:
        return {"message": "No products available"}

    best_deal = min(products, key=lambda product: product["price"])
    premium_pick = max(products, key=lambda product: product["price"])

    return {
        "best_deal": best_deal,
        "premium_pick": premium_pick
    }