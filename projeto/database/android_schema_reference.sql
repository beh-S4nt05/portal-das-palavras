-- Portal das Palavras · esquema SQLite de referência v1.1; alinhar migrações com Room.
PRAGMA foreign_keys = ON;
CREATE TABLE IF NOT EXISTS bible_books (
 code TEXT PRIMARY KEY,
 canonical_order INTEGER NOT NULL UNIQUE CHECK(canonical_order BETWEEN 1 AND 66),
 name_pt TEXT NOT NULL,
 testament TEXT NOT NULL CHECK(testament IN ('AT','NT'))
);
CREATE TABLE IF NOT EXISTS bible_chapters (
 id INTEGER PRIMARY KEY,
 book_code TEXT NOT NULL REFERENCES bible_books(code) ON DELETE RESTRICT,
 chapter_no INTEGER NOT NULL CHECK(chapter_no > 0),
 UNIQUE(book_code, chapter_no)
);
CREATE TABLE IF NOT EXISTS bible_verses (
 id INTEGER PRIMARY KEY,
 chapter_id INTEGER NOT NULL REFERENCES bible_chapters(id) ON DELETE RESTRICT,
 verse_no INTEGER NOT NULL CHECK(verse_no > 0),
 verse_text_pt TEXT NOT NULL,
 UNIQUE(chapter_id, verse_no)
);
CREATE INDEX IF NOT EXISTS idx_bible_chapters_book ON bible_chapters(book_code,chapter_no);
CREATE INDEX IF NOT EXISTS idx_bible_verses_chapter ON bible_verses(chapter_id,verse_no);

CREATE TABLE IF NOT EXISTS hymnals (
 code TEXT PRIMARY KEY CHECK(code IN ('HARPA','CANTOR','HCC')),
 name_pt TEXT NOT NULL,
 edition_label TEXT NOT NULL,
 index_count INTEGER NOT NULL CHECK(index_count > 0)
);
CREATE TABLE IF NOT EXISTS hymns (
 id INTEGER PRIMARY KEY,
 hymnal_code TEXT NOT NULL REFERENCES hymnals(code) ON DELETE RESTRICT,
 official_no INTEGER NOT NULL CHECK(official_no > 0),
 title_pt TEXT NOT NULL,
 UNIQUE(hymnal_code,official_no)
);
CREATE INDEX IF NOT EXISTS idx_hymns_hymnal_title ON hymns(hymnal_code,title_pt);
CREATE TABLE IF NOT EXISTS people (
 id INTEGER PRIMARY KEY,
 credited_name TEXT NOT NULL,
 biographical_source TEXT
);
CREATE TABLE IF NOT EXISTS hymn_credits (
 hymn_id INTEGER NOT NULL REFERENCES hymns(id) ON DELETE CASCADE,
 person_id INTEGER NOT NULL REFERENCES people(id) ON DELETE RESTRICT,
 contribution TEXT NOT NULL CHECK(contribution IN ('letra','tradução','adaptação','melodia','revisão')),
 source_reference TEXT NOT NULL,
 PRIMARY KEY(hymn_id,person_id,contribution)
);
CREATE TABLE IF NOT EXISTS hymn_lyric_versions (
 id INTEGER PRIMARY KEY,
 hymn_id INTEGER NOT NULL REFERENCES hymns(id) ON DELETE CASCADE,
 version_label TEXT NOT NULL,
 lyrics_pt TEXT NOT NULL,
 authorization_basis TEXT NOT NULL CHECK(authorization_basis IN ('dominio_publico_verificado','licenca_escrita')),
 evidence_reference TEXT NOT NULL,
 language_tag TEXT NOT NULL DEFAULT 'pt-BR' CHECK(language_tag='pt-BR'),
 UNIQUE(hymn_id,version_label)
);

CREATE TABLE IF NOT EXISTS themes (
 code TEXT PRIMARY KEY,
 name_pt TEXT NOT NULL UNIQUE
);
CREATE TABLE IF NOT EXISTS cards (
 id TEXT PRIMARY KEY,
 kind TEXT NOT NULL CHECK(kind IN ('biblico','hino_editorial','conselho')),
 theme_code TEXT REFERENCES themes(code) ON DELETE RESTRICT,
 verse_id INTEGER REFERENCES bible_verses(id) ON DELETE RESTRICT,
 hymn_id INTEGER REFERENCES hymns(id) ON DELETE RESTRICT,
 title_pt TEXT NOT NULL,
 message_pt TEXT NOT NULL,
 reflection_pt TEXT,
 question_pt TEXT,
 provenance TEXT NOT NULL CHECK(provenance IN ('editorial','local','ia_validada')),
 created_at TEXT NOT NULL,
 CHECK((kind='biblico' AND verse_id IS NOT NULL AND hymn_id IS NULL)
    OR (kind='hino_editorial' AND hymn_id IS NOT NULL AND verse_id IS NULL)
    OR (kind='conselho' AND verse_id IS NULL AND hymn_id IS NULL))
);
CREATE INDEX IF NOT EXISTS idx_cards_theme ON cards(theme_code,kind);
CREATE TABLE IF NOT EXISTS daily_cards (
 local_day TEXT PRIMARY KEY,
 card_id TEXT NOT NULL REFERENCES cards(id) ON DELETE RESTRICT,
 source TEXT NOT NULL CHECK(source IN ('ia_gratuita','acervo_local')),
 created_at TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS expansion_state (
 singleton_id INTEGER PRIMARY KEY CHECK(singleton_id=1),
 unlocked_biblical_cards INTEGER NOT NULL DEFAULT 7 CHECK(unlocked_biblical_cards IN (7,14,21))
);
INSERT OR IGNORE INTO expansion_state(singleton_id,unlocked_biblical_cards) VALUES (1,7);

CREATE TABLE IF NOT EXISTS favorites (
 id INTEGER PRIMARY KEY,
 verse_id INTEGER REFERENCES bible_verses(id) ON DELETE CASCADE,
 hymn_id INTEGER REFERENCES hymns(id) ON DELETE CASCADE,
 card_id TEXT REFERENCES cards(id) ON DELETE CASCADE,
 created_at TEXT NOT NULL,
 CHECK((verse_id IS NOT NULL)+(hymn_id IS NOT NULL)+(card_id IS NOT NULL)=1)
);
CREATE UNIQUE INDEX IF NOT EXISTS idx_fav_verse ON favorites(verse_id) WHERE verse_id IS NOT NULL;
CREATE UNIQUE INDEX IF NOT EXISTS idx_fav_hymn ON favorites(hymn_id) WHERE hymn_id IS NOT NULL;
CREATE UNIQUE INDEX IF NOT EXISTS idx_fav_card ON favorites(card_id) WHERE card_id IS NOT NULL;

CREATE TABLE IF NOT EXISTS notes (
 id TEXT PRIMARY KEY,
 current_revision INTEGER NOT NULL DEFAULT 0 CHECK(current_revision >= 0),
 created_at TEXT NOT NULL,
 updated_at TEXT NOT NULL,
 deleted_at TEXT
);
CREATE TABLE IF NOT EXISTS note_revisions (
 note_id TEXT NOT NULL REFERENCES notes(id) ON DELETE CASCADE,
 revision_no INTEGER NOT NULL CHECK(revision_no > 0),
 title_pt TEXT NOT NULL,
 body_pt TEXT NOT NULL,
 saved_at TEXT NOT NULL,
 PRIMARY KEY(note_id,revision_no)
);
CREATE TABLE IF NOT EXISTS note_links (
 note_id TEXT NOT NULL REFERENCES notes(id) ON DELETE CASCADE,
 verse_id INTEGER REFERENCES bible_verses(id) ON DELETE RESTRICT,
 hymn_id INTEGER REFERENCES hymns(id) ON DELETE RESTRICT,
 card_id TEXT REFERENCES cards(id) ON DELETE RESTRICT,
 CHECK((verse_id IS NOT NULL)+(hymn_id IS NOT NULL)+(card_id IS NOT NULL)=1)
);
CREATE INDEX IF NOT EXISTS idx_note_links_note ON note_links(note_id);
CREATE INDEX IF NOT EXISTS idx_note_revisions_saved_at ON note_revisions(note_id,saved_at);

-- Caches da API; o Android nunca é fonte de verdade para créditos pagos.
CREATE TABLE IF NOT EXISTS wallet_cache (
 identity_id TEXT PRIMARY KEY,
 balance INTEGER NOT NULL CHECK(balance >= 0),
 reserved INTEGER NOT NULL CHECK(reserved >= 0 AND reserved <= balance),
 synced_at TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS credit_history_cache (
 id TEXT PRIMARY KEY,
 identity_id TEXT NOT NULL,
 delta INTEGER NOT NULL,
 reason TEXT NOT NULL,
 created_at TEXT NOT NULL
);
CREATE INDEX IF NOT EXISTS idx_credit_history_identity ON credit_history_cache(identity_id,created_at);
