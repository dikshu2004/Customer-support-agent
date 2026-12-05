import json
from typing import Optional

from psycopg.rows import dict_row

from database import get_connection, get_direct_connection


def init_support_tables() -> None:
    # Check via pooled runtime connection first so Cloud Run autoscaling containers
    # avoid unnecessary DDL locks when tables already exist.
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(
                """
                SELECT
                    to_regclass('public.support_conversations'),
                    to_regclass('public.support_messages');
                """
            )
            conv_tbl, msg_tbl = cur.fetchone()
            if conv_tbl is not None and msg_tbl is not None:
                return

    with get_direct_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(
                """
                CREATE TABLE IF NOT EXISTS support_conversations (
                    request_id TEXT PRIMARY KEY,
                    status TEXT NOT NULL DEFAULT 'needs_information',
                    order_number TEXT,
                    customer_email TEXT,
                    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
                    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
                );
                """
            )
            cur.execute(
                """
                CREATE TABLE IF NOT EXISTS support_messages (
                    id SERIAL PRIMARY KEY,
                    request_id TEXT NOT NULL REFERENCES support_conversations(request_id) ON DELETE CASCADE,
                    role TEXT NOT NULL CHECK (role IN ('customer', 'assistant')),
                    content TEXT NOT NULL,
                    sources JSONB NOT NULL DEFAULT '[]'::jsonb,
                    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
                );
                """
            )
        conn.commit()


def get_conversation(request_id: str) -> Optional[dict]:
    with get_connection() as conn:
        with conn.cursor(row_factory=dict_row) as cur:
            cur.execute(
                """
                SELECT request_id, status, order_number, customer_email
                FROM support_conversations
                WHERE request_id = %s
                """,
                (request_id,),
            )
            return cur.fetchone()


def save_conversation_turn(
    request_id: str,
    customer_message: str,
    assistant_reply: str,
    status: str,
    order_number: Optional[str],
    customer_email: Optional[str],
    sources: list[str],
) -> None:
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(
                """
                INSERT INTO support_conversations (
                    request_id, status, order_number, customer_email
                )
                VALUES (%s, %s, %s, %s)
                ON CONFLICT (request_id) DO UPDATE SET
                    status = EXCLUDED.status,
                    order_number = COALESCE(EXCLUDED.order_number, support_conversations.order_number),
                    customer_email = COALESCE(EXCLUDED.customer_email, support_conversations.customer_email),
                    updated_at = NOW();
                """,
                (request_id, status, order_number, customer_email),
            )

            cur.execute(
                """
                INSERT INTO support_messages (request_id, role, content, sources)
                VALUES (%s, 'customer', %s, '[]'::jsonb),
                       (%s, 'assistant', %s, %s::jsonb);
                """,
                (
                    request_id,
                    customer_message,
                    request_id,
                    assistant_reply,
                    json.dumps(sources),
                ),
            )
        conn.commit()