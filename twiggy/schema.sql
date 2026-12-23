-- User accounts and profiles
CREATE TABLE IF NOT EXISTS users (
    id TEXT PRIMARY KEY,

    email TEXT UNIQUE,

    password_hash TEXT,

    name TEXT NOT NULL,

    profile JSONB NOT NULL,

    cart_version INTEGER NOT NULL DEFAULT 0
        CHECK (cart_version >= 0),

    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),

    CHECK (
        (email IS NULL AND password_hash IS NULL)
        OR
        (email IS NOT NULL AND password_hash IS NOT NULL)
    )
);


-- Authentication tokens
CREATE TABLE IF NOT EXISTS tokens (
    token_hash TEXT PRIMARY KEY,

    user_id TEXT NOT NULL
        REFERENCES users(id)
        ON DELETE CASCADE,

    expires_at TIMESTAMPTZ NOT NULL,

    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);


-- Shopping cart
CREATE TABLE IF NOT EXISTS cart (
    user_id TEXT NOT NULL
        REFERENCES users(id)
        ON DELETE CASCADE,

    dish_id TEXT NOT NULL,

    quantity INTEGER NOT NULL
        CHECK (quantity BETWEEN 1 AND 99),

    PRIMARY KEY (user_id, dish_id)
);


-- Order confirmations
CREATE TABLE IF NOT EXISTS confirmations (
    id TEXT PRIMARY KEY,

    user_id TEXT NOT NULL
        REFERENCES users(id)
        ON DELETE CASCADE,

    cart_version INTEGER NOT NULL,

    cart_digest TEXT NOT NULL,

    snapshot JSONB NOT NULL,

    expires_at TIMESTAMPTZ NOT NULL,

    used_at TIMESTAMPTZ,

    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);


-- Orders
CREATE TABLE IF NOT EXISTS orders (
    id TEXT PRIMARY KEY,

    user_id TEXT NOT NULL
        REFERENCES users(id)
        ON DELETE CASCADE,

    confirmation_id TEXT NOT NULL UNIQUE
        REFERENCES confirmations(id),

    snapshot JSONB NOT NULL,

    status TEXT NOT NULL DEFAULT 'PLACED'
        CHECK (
            status IN (
                'PLACED',
                'ACCEPTED',
                'PREPARING',
                'OUT_FOR_DELIVERY',
                'DELIVERED',
                'CANCELLED'
            )
        ),

    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),

    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);


-- Conversation memory
CREATE TABLE IF NOT EXISTS chat_state (
    user_id TEXT PRIMARY KEY
        REFERENCES users(id)
        ON DELETE CASCADE,

    state JSONB NOT NULL DEFAULT '{}'::JSONB,

    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);


-- Indexes
CREATE INDEX IF NOT EXISTS idx_tokens_user
ON tokens(user_id);

CREATE INDEX IF NOT EXISTS idx_orders_user
ON orders(user_id, created_at);

CREATE INDEX IF NOT EXISTS idx_confirmations_user
ON confirmations(user_id);