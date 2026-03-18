from fastapi import FastAPI
from pydantic import BaseModel, Field
from typing import Optional, List

app = FastAPI()

class OrderItem(BaseModel):
    product_id: int = Field(..., gt=0)
    quantity: int = Field(..., ge=1, le=50)

class BulkOrder(BaseModel):
    company_name: str = Field(..., min_length=2)
    contact_email: str = Field(..., min_length=5)
    items: List[OrderItem] = Field(..., min_items=1)

class CustomerFeedback(BaseModel):
    customer_name: str = Field(..., min_length=2)
    product_id: int = Field(..., gt=0)
    rating: int = Field(..., ge=1, le=5)
    comment: Optional[str] = Field(None, max_length=300)

class Order(BaseModel):
    product_id: int = Field(..., gt=0)
    quantity: int = Field(..., ge=1, le=50)

products = [
    {"id": 1, "name": "Smartphone", "price": 699, "category": "Electronics", "in_stock": True},
    {"id": 2, "name": "Headphones", "price": 199, "category": "Electronics", "in_stock": True},
    {"id": 3, "name": "Coffee Maker", "price": 99, "category": "Home Appliances", "in_stock": False},
    {"id": 4, "name": "Desk Lamp", "price": 49, "category": "Furniture", "in_stock": True},

    {"id": 5, "name": "Laptop Stand", "price": 39, "category": "Accessories", "in_stock": True},
    {"id": 6, "name": "Mechanical Keyboard", "price": 129, "category": "Electronics", "in_stock": True},
    {"id": 7, "name": "Webcam", "price": 89, "category": "Electronics", "in_stock": True}
]

feedback_list = []

orders = []
order_counter = 1

# ✅ Basic route
@app.get("/products")
def get_products():
    return {
        "products": products,
        "total": len(products)
    }

# ✅ Filter endpoint (ADD THIS)
@app.get("/products/filter")
def filter_products(
    category: str = None,
    min_price: int = None,
    max_price: int = None
):
    filtered = products

    if category:
        filtered = [
            p for p in filtered
            if p["category"].lower() == category.lower()
        ]

    if min_price is not None:
        filtered = [
            p for p in filtered
            if p["price"] >= min_price
        ]

    if max_price is not None:
        filtered = [
            p for p in filtered
            if p["price"] <= max_price
        ]

    if not filtered:
        return {"message": "No products found with given filters"}

    return {
        "products": filtered,
        "total": len(filtered)
    }

# ✅ Static routes first (good practice)
@app.get("/products/instock")
def get_instock_products():
    in_stock_products = [
        product for product in products
        if product["in_stock"]
    ]

    return {
        "in_stock_products": in_stock_products,
        "count": len(in_stock_products)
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

@app.get("/products/{product_id}/price")
def get_product_price(product_id: int):
    for product in products:
        if product["id"] == product_id:
            return {
                "name": product["name"],
                "price": product["price"]
            }

    return {"error": "Product not found"}

# ✅ Dynamic routes after static ones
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

# ✅ Store summary
@app.get("/store/summary")
def get_store_summary():
    total_products = len(products)

    in_stock_count = len([
        product for product in products if product["in_stock"]
    ])

    out_of_stock_count = total_products - in_stock_count

    categories = sorted(set(product["category"] for product in products))

    return {
        "store_name": "My E-commerce Store",
        "total_products": total_products,
        "in_stock": in_stock_count,
        "out_of_stock": out_of_stock_count,
        "categories": categories
    }

@app.post("/feedback")
def submit_feedback(feedback: CustomerFeedback):
    feedback_list.append(feedback.model_dump())

    return {
        "message": "Feedback submitted successfully",
        "feedback": feedback.model_dump(),
        "total_feedback": len(feedback_list)
    }


@app.get("/products/summary")
def get_products_summary():
    total_products = len(products)

    in_stock_count = len([p for p in products if p["in_stock"]])
    out_of_stock_count = total_products - in_stock_count

    # 💰 cheapest & most expensive
    cheapest_product = min(products, key=lambda p: p["price"])
    most_expensive_product = max(products, key=lambda p: p["price"])

    # 📋 unique categories
    categories = sorted(set(p["category"] for p in products))

    return {
        "total_products": total_products,
        "in_stock_count": in_stock_count,
        "out_of_stock_count": out_of_stock_count,
        "most_expensive": {
            "name": most_expensive_product["name"],
            "price": most_expensive_product["price"]
        },
        "cheapest": {
            "name": cheapest_product["name"],
            "price": cheapest_product["price"]
        },
        "categories": categories
    }

@app.post("/orders/bulk")
def place_bulk_order(order: BulkOrder):
    confirmed = []
    failed = []
    grand_total = 0

    for item in order.items:
        # 🔍 find product
        product = next((p for p in products if p["id"] == item.product_id), None)

        # ❌ product not found
        if not product:
            failed.append({
                "product_id": item.product_id,
                "reason": "Product not found"
            })
            continue

        # ❌ out of stock
        if not product["in_stock"]:
            failed.append({
                "product_id": item.product_id,
                "reason": f'{product["name"]} is out of stock'
            })
            continue

        # ✅ valid item → calculate subtotal
        subtotal = product["price"] * item.quantity
        grand_total += subtotal

        confirmed.append({
            "product": product["name"],
            "qty": item.quantity,
            "subtotal": subtotal
        })

    return {
        "company": order.company_name,
        "confirmed": confirmed,
        "failed": failed,
        "grand_total": grand_total
    }

# ✅ Create single order (status = pending)
@app.post("/orders")
def create_order(order: Order):
    global order_counter

    product = next((p for p in products if p["id"] == order.product_id), None)

    if not product:
        return {"error": "Product not found"}

    if not product["in_stock"]:
        return {"error": f'{product["name"]} is out of stock'}

    new_order = {
        "id": order_counter,
        "product": product["name"],
        "quantity": order.quantity,
        "total_price": product["price"] * order.quantity,
        "status": "pending"
    }

    orders.append(new_order)
    order_counter += 1

    return new_order


# ✅ Get order by ID
@app.get("/orders/{order_id}")
def get_order(order_id: int):
    order = next((o for o in orders if o["id"] == order_id), None)

    if not order:
        return {"error": "Order not found"}

    return order


# ✅ Confirm order
@app.patch("/orders/{order_id}/confirm")
def confirm_order(order_id: int):
    order = next((o for o in orders if o["id"] == order_id), None)

    if not order:
        return {"error": "Order not found"}

    if order["status"] == "confirmed":
        return {"message": "Order already confirmed"}

    order["status"] = "confirmed"

    return {
        "message": "Order confirmed successfully",
        "order": order
    }