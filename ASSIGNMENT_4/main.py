from fastapi import FastAPI, status, HTTPException, Query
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

class Product(BaseModel):
    name: str = Field(..., min_length=2)
    price: int = Field(..., gt=0)
    category: str = Field(..., min_length=2)
    in_stock: bool

class Checkout(BaseModel):
    customer_name: str = Field(..., min_length=2)
    delivery_address: str = Field(..., min_length=10)

products = [
    {"id": 1, "name": "Smartphone", "price": 699, "category": "Electronics", "in_stock": True},
    {"id": 2, "name": "Headphones", "price": 199, "category": "Electronics", "in_stock": True},
    {"id": 3, "name": "Coffee Maker", "price": 99, "category": "Home Appliances", "in_stock": False},
    {"id": 4, "name": "Desk Lamp", "price": 49, "category": "Furniture", "in_stock": True},

    {"id": 5, "name": "Laptop Stand", "price": 39, "category": "Accessories", "in_stock": True},
    {"id": 6, "name": "Mechanical Keyboard", "price": 129, "category": "Electronics", "in_stock": True},
    {"id": 7, "name": "Webcam", "price": 89, "category": "Electronics", "in_stock": True},
    {"id": 8, "name": "Wireless Mouse", "price": 499, "category": "Electronics", "in_stock": True}
]

feedback_list = []

orders = []
order_counter = 1

cart = []

#Basic route
@app.get("/products")
def get_products():
    return {
        "products": products,
        "total": len(products)
    }

@app.post("/products", status_code=status.HTTP_201_CREATED)
def add_product(product: Product):
    # check duplicate (case-insensitive)
    for p in products:
        if p["name"].lower() == product.name.lower():
            raise HTTPException(
                status_code=400,
                detail="Product with this name already exists"
            )

    # generate new ID
    new_id = max(p["id"] for p in products) + 1 if products else 1

    new_product = {
        "id": new_id,
        "name": product.name,
        "price": product.price,
        "category": product.category,
        "in_stock": product.in_stock
    }

    products.append(new_product)

    return {
        "message": "Product added",
        "product": new_product
    }

@app.put("/products/discount")
def apply_discount(
    category: str = Query(..., min_length=2),
    discount_percent: int = Query(..., ge=1, le=99)
):
    updated_products = []

    for product in products:
        if product["category"].lower() == category.lower():
            old_price = product["price"]

            # apply discount
            new_price = int(old_price * (1 - discount_percent / 100))
            product["price"] = new_price

            updated_products.append({
                "name": product["name"],
                "old_price": old_price,
                "new_price": new_price
            })

    if not updated_products:
        return {
            "message": f"No products found in category '{category}'"
        }

    return {
        "message": f"Discount applied to {len(updated_products)} products",
        "updated_products": updated_products
    }


@app.put("/products/{product_id}")
def update_product(
    product_id: int,
    price: int = Query(None, gt=0),
    in_stock: bool = Query(None)
):
    # find product
    product = next((p for p in products if p["id"] == product_id), None)

    if not product:
        raise HTTPException(status_code=404, detail="Product not found")

    # update fields if provided
    if price is not None:
        product["price"] = price

    if in_stock is not None:
        product["in_stock"] = in_stock

    return {
        "message": "Product updated successfully",
        "product": product
    }


#Filter endpoint (ADD THIS)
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

#Static routes first (good practice)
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

#Dynamic routes after static ones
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

#Store summary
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

@app.post("/cart/add")
def add_to_cart(
    product_id: int = Query(..., gt=0),
    quantity: int = Query(..., ge=1, le=50)
):
    # find product
    product = next((p for p in products if p["id"] == product_id), None)

    if not product:
        raise HTTPException(status_code=404, detail="Product not found")

    if not product["in_stock"]:
        raise HTTPException(
        status_code=400,
        detail=f'{product["name"]} is out of stock'
        )

    subtotal = product["price"] * quantity

    # check if item already in cart
    existing_item = next(
    (item for item in cart if item["product_id"] == product_id),
    None
    )

    if existing_item:
    # update quantity
        existing_item["quantity"] += quantity
        existing_item["subtotal"] = existing_item["quantity"] * existing_item["unit_price"]

        return {
        "message": "Cart updated",
        "cart_item": existing_item
        }
    
    # if not exists → add new item
    cart_item = {
        "product_id": product["id"],
        "product_name": product["name"],
        "quantity": quantity,
        "unit_price": product["price"],
        "subtotal": subtotal
    }

    cart.append(cart_item)

    return {
        "message": "Added to cart",
        "cart_item": cart_item
    }

@app.get("/cart")
def view_cart():
    if not cart:
        return {
            "message": "Cart is empty",
            "items": [],
            "item_count": 0,
            "grand_total": 0
        }

    grand_total = sum(item["subtotal"] for item in cart)

    return {
        "items": cart,
        "item_count": len(cart),  # unique products
        "grand_total": grand_total
    }

@app.post("/cart/checkout")
def checkout(data: Checkout):
    global order_counter
    
    if not cart:
        raise HTTPException(
        status_code=400,
        detail="CART_EMPTY"
        )

    orders_placed = []
    grand_total = 0

    for item in cart:
        order = {
            "order_id": order_counter,
            "customer_name": data.customer_name,
            "product": item["product_name"],
            "quantity": item["quantity"],
            "total_price": item["subtotal"],
            "delivery_address": data.delivery_address,
            "status": "confirmed"
        }

        orders.append(order)
        orders_placed.append(order)

        grand_total += item["subtotal"]
        order_counter += 1

    # clear cart after checkout
    cart.clear()

    return {
        "message": "Checkout successful",
        "orders_placed": orders_placed,
        "grand_total": grand_total
    }

@app.delete("/cart/{product_id}")
def remove_from_cart(product_id: int):
    for index, item in enumerate(cart):
        if item["product_id"] == product_id:
            removed_item = cart.pop(index)

            return {
                "message": f"{removed_item['product_name']} removed from cart"
            }

    raise HTTPException(status_code=404, detail="Item not found in cart")

@app.get("/products/summary")
def get_products_summary():
    total_products = len(products)

    in_stock_count = len([p for p in products if p["in_stock"]])
    out_of_stock_count = total_products - in_stock_count

    #cheapest & most expensive
    cheapest_product = min(products, key=lambda p: p["price"])
    most_expensive_product = max(products, key=lambda p: p["price"])

    #unique categories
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

@app.get("/products/audit")
def get_products_audit():
    total_products = len(products)

    # in-stock products
    in_stock_products = [p for p in products if p["in_stock"]]
    in_stock_count = len(in_stock_products)

    # out-of-stock product names
    out_of_stock_names = [
        p["name"] for p in products if not p["in_stock"]
    ]

    # total stock value (price × 10 for each in-stock product)
    total_stock_value = sum(
        p["price"] * 10 for p in in_stock_products
    )

    # most expensive product
    most_expensive_product = max(products, key=lambda p: p["price"])

    return {
        "total_products": total_products,
        "in_stock_count": in_stock_count,
        "out_of_stock_names": out_of_stock_names,
        "total_stock_value": total_stock_value,
        "most_expensive": {
            "name": most_expensive_product["name"],
            "price": most_expensive_product["price"]
        }
    }

@app.post("/orders/bulk")
def place_bulk_order(order: BulkOrder):
    confirmed = []
    failed = []
    grand_total = 0

    for item in order.items:
        #find product
        product = next((p for p in products if p["id"] == item.product_id), None)

        #product not found
        if not product:
            failed.append({
                "product_id": item.product_id,
                "reason": "Product not found"
            })
            continue

        #out of stock
        if not product["in_stock"]:
            failed.append({
                "product_id": item.product_id,
                "reason": f'{product["name"]} is out of stock'
            })
            continue

        #valid item → calculate subtotal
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

#Create single order (status = pending)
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


#Get order by ID
@app.get("/orders/{order_id}")
def get_order(order_id: int):
    order = next((o for o in orders if o["id"] == order_id), None)

    if not order:
        return {"error": "Order not found"}

    return order

@app.get("/orders")
def get_all_orders():
    return {
        "orders": orders,
        "total_orders": len(orders)
    }

#Confirm order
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

@app.delete("/products/{product_id}")
def delete_product(product_id: int):
    for index, product in enumerate(products):
        if product["id"] == product_id:
            deleted_product = products.pop(index)

            return {
                "message": f"Product '{deleted_product['name']}' deleted"
            }

    # if not found
    raise HTTPException(
        status_code=404,
        detail="Product not found"
    )