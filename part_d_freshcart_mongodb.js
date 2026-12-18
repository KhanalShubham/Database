// ============================================================================
// Part D: "FreshCart" Online Grocery Platform — MongoDB (mongosh) Script
// Run via: mongosh < part_d_freshcart_mongodb.js
// ============================================================================

use freshcart_db;

// Reset collections for clean reproducible execution
db.customers.drop();
db.products.drop();

// Seed initial documents from assignment brief
db.customers.insertMany([
  {
    _id: "6423abc789def0123456789a",
    customerId: "cust101",
    name: "Anisha Poudel",
    email: "anisha@example.com"
  },
  {
    _id: "6423abc789def0123456789b",
    customerId: "cust102",
    name: "David Lee",
    email: "david@example.com"
  }
]);

db.products.insertMany([
  {
    _id: "7534bcd890efa1234567890a",
    productId: "P001",
    name: "Organic Bananas (1kg)",
    category: "Produce",
    price: 2.49
  },
  {
    _id: "7534bcd890efa1234567890b",
    productId: "P002",
    name: "Whole Wheat Bread",
    category: "Bakery",
    price: 3.20
  },
  {
    _id: "7534bcd890efa1234567890c",
    productId: "P003",
    name: "Free-Range Eggs (12pc)",
    category: "Dairy",
    price: 4.75
  },
  {
    _id: "7534bcd890efa1234567890d",
    productId: "P004",
    name: "Croissant Pack (6pc)",
    category: "Bakery",
    price: 5.10
  }
]);

// Query 1: Retrieve all product details (name, category, price) where price < $5
print("=== Query 1: Products with price < $5 ===");
db.products.find(
  { price: { $lt: 5 } },
  { _id: 0, name: 1, category: 1, price: 1 }
).forEach(printjson);

// Query 2: Update the price of productId "P003" to $5.25
print("=== Query 2: Update P003 price to $5.25 ===");
printjson(
  db.products.updateOne(
    { productId: "P003" },
    { $set: { price: 5.25 } }
  )
);
printjson(db.products.findOne({ productId: "P003" }));

// Query 3: Insert new product P005 (Greek Yogurt 500g, Dairy, $3.99)
print("=== Query 3: Insert product P005 ===");
printjson(
  db.products.insertOne({
    productId: "P005",
    name: "Greek Yogurt (500g)",
    category: "Dairy",
    price: 3.99
  })
);

// Query 4: Delete all products from the "Bakery" category
print("=== Query 4: Delete all Bakery products ===");
printjson(
  db.products.deleteMany({ category: "Bakery" })
);

print("=== Final Products Collection State ===");
db.products.find({}, { _id: 0 }).forEach(printjson);
