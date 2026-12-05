"""Idempotent migration of schema, fictional store data, knowledge base embeddings,
and support conversations from local PostgreSQL to Neon (via DATABASE_URL_UNPOOLED).

Local PostgreSQL is opened read-only and is never modified or deleted.
"""

import json
import os

from psycopg.rows import dict_row

from database import get_direct_connection, get_local_connection
from session_store import init_support_tables


SCHEMA_DDL = """
CREATE EXTENSION IF NOT EXISTS vector;

CREATE TABLE IF NOT EXISTS customers (
    customer_id SERIAL PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    email VARCHAR(150) NOT NULL UNIQUE,
    phone VARCHAR(15),
    created_at TIMESTAMP WITHOUT TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS products (
    product_id SERIAL PRIMARY KEY,
    name VARCHAR(150) NOT NULL,
    category VARCHAR(100) NOT NULL,
    description TEXT,
    price NUMERIC NOT NULL,
    stock_quantity INTEGER DEFAULT 0,
    created_at TIMESTAMP WITHOUT TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS orders (
    order_id SERIAL PRIMARY KEY,
    order_number VARCHAR(30) NOT NULL UNIQUE,
    customer_id INTEGER NOT NULL REFERENCES customers(customer_id),
    order_date TIMESTAMP WITHOUT TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    order_status VARCHAR(30) DEFAULT 'pending',
    total_amount NUMERIC NOT NULL
);

CREATE TABLE IF NOT EXISTS order_items (
    order_item_id SERIAL PRIMARY KEY,
    order_id INTEGER NOT NULL REFERENCES orders(order_id),
    product_id INTEGER NOT NULL REFERENCES products(product_id),
    quantity INTEGER NOT NULL,
    unit_price NUMERIC NOT NULL
);

CREATE TABLE IF NOT EXISTS deliveries (
    delivery_id SERIAL PRIMARY KEY,
    order_id INTEGER NOT NULL UNIQUE REFERENCES orders(order_id),
    tracking_number VARCHAR(100) UNIQUE,
    courier_name VARCHAR(100),
    delivery_status VARCHAR(30) DEFAULT 'processing',
    shipped_at TIMESTAMP WITHOUT TIME ZONE,
    estimated_delivery TIMESTAMP WITHOUT TIME ZONE,
    delivered_at TIMESTAMP WITHOUT TIME ZONE
);

CREATE TABLE IF NOT EXISTS support_requests (
    request_id SERIAL PRIMARY KEY,
    customer_id INTEGER NOT NULL REFERENCES customers(customer_id),
    order_id INTEGER REFERENCES orders(order_id),
    message TEXT NOT NULL,
    reply TEXT,
    status VARCHAR(30) DEFAULT 'needs_information',
    created_at TIMESTAMP WITHOUT TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP WITHOUT TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS knowledge_base (
    id BIGSERIAL PRIMARY KEY,
    content TEXT NOT NULL,
    source VARCHAR(255) NOT NULL,
    chunk_index INTEGER NOT NULL,
    embedding VECTOR(384)
);

CREATE UNIQUE INDEX IF NOT EXISTS uq_knowledge_base_source_chunk
    ON knowledge_base (source, chunk_index);
"""


def migrate() -> None:
    if not (os.getenv("DATABASE_URL_UNPOOLED") or os.getenv("DATABASE_URL")):
        raise RuntimeError("Neon DATABASE_URL_UNPOOLED or DATABASE_URL must be set in .env")

    # 1. Create extensions and tables on Neon using direct (non-pooled) connection.
    with get_direct_connection() as neon_conn:
        with neon_conn.cursor() as cur:
            cur.execute(SCHEMA_DDL)
        neon_conn.commit()

    init_support_tables()

    # 2. Read existing local PostgreSQL data without modifying local DB.
    with get_local_connection() as local_conn:
        with local_conn.cursor(row_factory=dict_row) as lcur:
            lcur.execute("SELECT * FROM customers ORDER BY customer_id")
            customers = lcur.fetchall()

            lcur.execute("SELECT * FROM products ORDER BY product_id")
            products = lcur.fetchall()

            lcur.execute("SELECT * FROM orders ORDER BY order_id")
            orders = lcur.fetchall()

            lcur.execute("SELECT * FROM order_items ORDER BY order_item_id")
            order_items = lcur.fetchall()

            lcur.execute("SELECT * FROM deliveries ORDER BY delivery_id")
            deliveries = lcur.fetchall()

            lcur.execute("SELECT * FROM support_requests ORDER BY request_id")
            support_requests = lcur.fetchall()

            lcur.execute(
                "SELECT id, content, source, chunk_index, embedding::text AS embedding_text "
                "FROM knowledge_base ORDER BY id"
            )
            kb_rows = lcur.fetchall()

            lcur.execute("SELECT * FROM support_conversations ORDER BY created_at")
            conversations = lcur.fetchall()

            lcur.execute("SELECT * FROM support_messages ORDER BY id")
            messages = lcur.fetchall()

    # 3. Upsert into Neon idempotently.
    with get_direct_connection() as neon_conn:
        with neon_conn.cursor() as cur:
            for row in customers:
                cur.execute(
                    """
                    INSERT INTO customers (customer_id, name, email, phone, created_at)
                    VALUES (%s, %s, %s, %s, %s)
                    ON CONFLICT (customer_id) DO UPDATE SET
                        name = EXCLUDED.name,
                        email = EXCLUDED.email,
                        phone = EXCLUDED.phone
                    """,
                    (row["customer_id"], row["name"], row["email"], row["phone"], row["created_at"]),
                )

            for row in products:
                cur.execute(
                    """
                    INSERT INTO products (product_id, name, category, description, price, stock_quantity, created_at)
                    VALUES (%s, %s, %s, %s, %s, %s, %s)
                    ON CONFLICT (product_id) DO UPDATE SET
                        name = EXCLUDED.name,
                        category = EXCLUDED.category,
                        description = EXCLUDED.description,
                        price = EXCLUDED.price,
                        stock_quantity = EXCLUDED.stock_quantity
                    """,
                    (
                        row["product_id"],
                        row["name"],
                        row["category"],
                        row["description"],
                        row["price"],
                        row["stock_quantity"],
                        row["created_at"],
                    ),
                )

            for row in orders:
                cur.execute(
                    """
                    INSERT INTO orders (order_id, order_number, customer_id, order_date, order_status, total_amount)
                    VALUES (%s, %s, %s, %s, %s, %s)
                    ON CONFLICT (order_id) DO UPDATE SET
                        order_number = EXCLUDED.order_number,
                        customer_id = EXCLUDED.customer_id,
                        order_status = EXCLUDED.order_status,
                        total_amount = EXCLUDED.total_amount
                    """,
                    (
                        row["order_id"],
                        row["order_number"],
                        row["customer_id"],
                        row["order_date"],
                        row["order_status"],
                        row["total_amount"],
                    ),
                )

            for row in order_items:
                cur.execute(
                    """
                    INSERT INTO order_items (order_item_id, order_id, product_id, quantity, unit_price)
                    VALUES (%s, %s, %s, %s, %s)
                    ON CONFLICT (order_item_id) DO UPDATE SET
                        order_id = EXCLUDED.order_id,
                        product_id = EXCLUDED.product_id,
                        quantity = EXCLUDED.quantity,
                        unit_price = EXCLUDED.unit_price
                    """,
                    (
                        row["order_item_id"],
                        row["order_id"],
                        row["product_id"],
                        row["quantity"],
                        row["unit_price"],
                    ),
                )

            for row in deliveries:
                cur.execute(
                    """
                    INSERT INTO deliveries (
                        delivery_id, order_id, tracking_number, courier_name,
                        delivery_status, shipped_at, estimated_delivery, delivered_at
                    )
                    VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
                    ON CONFLICT (delivery_id) DO UPDATE SET
                        order_id = EXCLUDED.order_id,
                        tracking_number = EXCLUDED.tracking_number,
                        courier_name = EXCLUDED.courier_name,
                        delivery_status = EXCLUDED.delivery_status,
                        shipped_at = EXCLUDED.shipped_at,
                        estimated_delivery = EXCLUDED.estimated_delivery,
                        delivered_at = EXCLUDED.delivered_at
                    """,
                    (
                        row["delivery_id"],
                        row["order_id"],
                        row["tracking_number"],
                        row["courier_name"],
                        row["delivery_status"],
                        row["shipped_at"],
                        row["estimated_delivery"],
                        row["delivered_at"],
                    ),
                )

            for row in support_requests:
                cur.execute(
                    """
                    INSERT INTO support_requests (
                        request_id, customer_id, order_id, message, reply, status, created_at, updated_at
                    )
                    VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
                    ON CONFLICT (request_id) DO UPDATE SET
                        message = EXCLUDED.message,
                        reply = EXCLUDED.reply,
                        status = EXCLUDED.status,
                        updated_at = EXCLUDED.updated_at
                    """,
                    (
                        row["request_id"],
                        row["customer_id"],
                        row["order_id"],
                        row["message"],
                        row["reply"],
                        row["status"],
                        row["created_at"],
                        row["updated_at"],
                    ),
                )

            for row in kb_rows:
                cur.execute(
                    """
                    INSERT INTO knowledge_base (content, source, chunk_index, embedding)
                    VALUES (%s, %s, %s, %s::vector)
                    ON CONFLICT (source, chunk_index) DO UPDATE SET
                        content = EXCLUDED.content,
                        embedding = EXCLUDED.embedding
                    """,
                    (row["content"], row["source"], row["chunk_index"], row["embedding_text"]),
                )

            for row in conversations:
                cur.execute(
                    """
                    INSERT INTO support_conversations (
                        request_id, status, order_number, customer_email, created_at, updated_at
                    )
                    VALUES (%s, %s, %s, %s, %s, %s)
                    ON CONFLICT (request_id) DO UPDATE SET
                        status = EXCLUDED.status,
                        order_number = COALESCE(EXCLUDED.order_number, support_conversations.order_number),
                        customer_email = COALESCE(EXCLUDED.customer_email, support_conversations.customer_email),
                        updated_at = EXCLUDED.updated_at
                    """,
                    (
                        row["request_id"],
                        row["status"],
                        row["order_number"],
                        row["customer_email"],
                        row["created_at"],
                        row["updated_at"],
                    ),
                )

            for row in messages:
                cur.execute(
                    """
                    INSERT INTO support_messages (id, request_id, role, content, sources, created_at)
                    VALUES (%s, %s, %s, %s, %s::jsonb, %s)
                    ON CONFLICT (id) DO NOTHING
                    """,
                    (
                        row["id"],
                        row["request_id"],
                        row["role"],
                        row["content"],
                        json.dumps(row["sources"]),
                        row["created_at"],
                    ),
                )

            # Synchronize sequences so new inserts on Neon never conflict with migrated IDs.
            sequence_targets = [
                ("customers", "customer_id"),
                ("products", "product_id"),
                ("orders", "order_id"),
                ("order_items", "order_item_id"),
                ("deliveries", "delivery_id"),
                ("support_requests", "request_id"),
                ("knowledge_base", "id"),
                ("support_messages", "id"),
            ]
            for table_name, col_name in sequence_targets:
                cur.execute(
                    f"SELECT setval(pg_get_serial_sequence(%s, %s), COALESCE((SELECT MAX({col_name}) FROM {table_name}), 1), true);",
                    (table_name, col_name),
                )

        neon_conn.commit()

    print(
        f"Migration complete: customers={len(customers)}, products={len(products)}, "
        f"orders={len(orders)}, order_items={len(order_items)}, deliveries={len(deliveries)}, "
        f"support_requests={len(support_requests)}, knowledge_base={len(kb_rows)}, "
        f"support_conversations={len(conversations)}, support_messages={len(messages)}"
    )


if __name__ == "__main__":
    migrate()
