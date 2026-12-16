
// RetailSync MongoDB Database Setup
// Creates analytics collections without inserting fake business data.

const database = db.getSiblingDB("retailsync_analytics");

const collections = [
    "product_analytics",
    "customer_activity",
    "product_reviews",
    "sync_metadata"
];

collections.forEach((collectionName) => {
    const exists = database
        .getCollectionNames()
        .includes(collectionName);

    if (!exists) {
        database.createCollection(collectionName);
        print("Created collection: " + collectionName);
    } else {
        print("Already exists: " + collectionName);
    }
});

// Indexes for analytics queries
database.product_analytics.createIndex({ product_id: 1 });
database.customer_activity.createIndex({ customer_id: 1 });
database.product_reviews.createIndex({ product_id: 1 });
database.product_reviews.createIndex({ customer_id: 1 });

// Record database setup information
database.sync_metadata.updateOne(
    { _id: "database_setup" },
    {
        $set: {
            database: "retailsync_analytics",
            status: "initialized",
            setup_date: new Date()
        }
    },
    { upsert: true }
);

print("RetailSync MongoDB setup completed successfully!");
print("Collections:", database.getCollectionNames());
