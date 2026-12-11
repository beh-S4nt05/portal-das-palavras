-- Portal das Palavras · PostgreSQL DDL de referência v1.1 (sem migração aplicada).
CREATE TABLE IF NOT EXISTS identities (
 id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
 kind text NOT NULL CHECK(kind IN ('guest','recoverable')),
 provider text,
 provider_subject text,
 created_at timestamptz NOT NULL DEFAULT now(),
 CHECK ((kind='guest' AND provider IS NULL AND provider_subject IS NULL) OR
        (kind='recoverable' AND provider IS NOT NULL AND provider_subject IS NOT NULL)),
 UNIQUE(provider,provider_subject)
);
CREATE TABLE IF NOT EXISTS wallets (
 identity_id uuid PRIMARY KEY REFERENCES identities(id) ON DELETE RESTRICT,
 balance integer NOT NULL DEFAULT 0 CHECK(balance >= 0),
 reserved integer NOT NULL DEFAULT 0 CHECK(reserved >= 0 AND reserved <= balance),
 updated_at timestamptz NOT NULL DEFAULT now()
);
CREATE TABLE IF NOT EXISTS generation_requests (
 id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
 identity_id uuid NOT NULL REFERENCES identities(id) ON DELETE RESTRICT,
 idempotency_key text NOT NULL,
 kind text NOT NULL CHECK(kind IN ('DAILY','PAID_EXTRA')),
 state text NOT NULL CHECK(state IN ('PENDING','SUCCEEDED','FAILED')),
 theme_code text,
 canonical_reference text,
 result_card_id text,
 model_name text,
 prompt_version text,
 content_sha256 text,
 error_code text,
 created_at timestamptz NOT NULL DEFAULT now(),
 completed_at timestamptz,
 UNIQUE(identity_id,idempotency_key)
);
CREATE INDEX IF NOT EXISTS idx_generations_identity_created ON generation_requests(identity_id,created_at DESC);
CREATE TABLE IF NOT EXISTS daily_entitlements (
 identity_id uuid NOT NULL REFERENCES identities(id) ON DELETE RESTRICT,
 local_date date NOT NULL,
 generation_id uuid REFERENCES generation_requests(id) ON DELETE RESTRICT,
 card_id text NOT NULL,
 source text NOT NULL CHECK(source IN ('llm_free','local_fallback')),
 created_at timestamptz NOT NULL DEFAULT now(),
 PRIMARY KEY(identity_id,local_date)
);
CREATE TABLE IF NOT EXISTS purchases (
 id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
 identity_id uuid NOT NULL REFERENCES identities(id) ON DELETE RESTRICT,
 provider text NOT NULL CHECK(provider IN ('google_play')),
 purchase_token_sha256 char(64) NOT NULL UNIQUE,
 product_id text NOT NULL,
 credits_awarded integer NOT NULL DEFAULT 0 CHECK(credits_awarded >= 0),
 verification_status text NOT NULL CHECK(verification_status IN ('PENDING','VERIFIED','REJECTED','REFUNDED')),
 provider_order_ref text,
 created_at timestamptz NOT NULL DEFAULT now(),
 verified_at timestamptz
);
CREATE TABLE IF NOT EXISTS wallet_ledger (
 id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
 identity_id uuid NOT NULL REFERENCES wallets(identity_id) ON DELETE RESTRICT,
 idempotency_key text NOT NULL UNIQUE,
 delta integer NOT NULL CHECK(delta <> 0),
 reason text NOT NULL CHECK(reason IN ('PURCHASE','PAID_GENERATION','REVERSAL','ADJUSTMENT')),
 purchase_id uuid REFERENCES purchases(id) ON DELETE RESTRICT,
 generation_id uuid REFERENCES generation_requests(id) ON DELETE RESTRICT,
 related_ledger_id uuid REFERENCES wallet_ledger(id) ON DELETE RESTRICT,
 created_at timestamptz NOT NULL DEFAULT now(),
 CHECK((reason='PURCHASE' AND delta>0 AND purchase_id IS NOT NULL)
 OR (reason='PAID_GENERATION' AND delta<0 AND generation_id IS NOT NULL)
 OR (reason IN ('REVERSAL','ADJUSTMENT')))
);
CREATE INDEX IF NOT EXISTS idx_wallet_ledger_identity_time ON wallet_ledger(identity_id,created_at DESC);
CREATE TABLE IF NOT EXISTS provider_daily_usage (
 provider text NOT NULL,
 model_name text NOT NULL,
 usage_day date NOT NULL,
 requests_count integer NOT NULL DEFAULT 0 CHECK(requests_count >= 0),
 total_tokens integer NOT NULL DEFAULT 0 CHECK(total_tokens >= 0),
 PRIMARY KEY(provider,model_name,usage_day)
);
-- Permissões do papel do banco, gatilhos append-only, auditoria, migrações e RLS
-- precisam ser implementados antes de produção. O DDL não implementa sozinho o ledger.
