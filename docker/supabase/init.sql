-- AI Diary Friend Database Initialization
-- This file sets up the PostgreSQL database with necessary extensions and initial data

-- Enable UUID extension
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";

-- Enable trigram extension for better text search
CREATE EXTENSION IF NOT EXISTS pg_trgm;

-- Enable btree_gin for better JSON indexing
CREATE EXTENSION IF NOT EXISTS btree_gin;

-- Create function to update updated_at timestamp
CREATE OR REPLACE FUNCTION update_updated_at_column()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = CURRENT_TIMESTAMP;
    RETURN NEW;
END;
$$ language 'plpgsql';

-- Grant necessary permissions
GRANT ALL PRIVILEGES ON DATABASE diary_db TO postgres;

-- Note: Tables will be created by SQLAlchemy when the application starts
-- The following are additional indexes and optimizations that will be created

-- Future indexes (will be created after tables exist)
-- These are commented out because SQLAlchemy will create the tables first

/*
-- Additional performance indexes (these will be created by the application)

-- Full-text search index on journal entries
CREATE INDEX CONCURRENTLY IF NOT EXISTS ix_journal_entries_content_fts 
ON journal_entries USING GIN (to_tsvector('english', content));

-- Trigram index for fuzzy text search
CREATE INDEX CONCURRENTLY IF NOT EXISTS ix_journal_entries_content_trgm
ON journal_entries USING GIN (content gin_trgm_ops);

-- JSON indexes for entities and themes
CREATE INDEX CONCURRENTLY IF NOT EXISTS ix_journal_entries_entities_gin
ON journal_entries USING GIN (entities);

CREATE INDEX CONCURRENTLY IF NOT EXISTS ix_journal_entries_themes_gin  
ON journal_entries USING GIN (themes);

-- Composite index for emotional pattern queries
CREATE INDEX CONCURRENTLY IF NOT EXISTS ix_emotional_patterns_composite
ON emotional_patterns (user_id, period, start_date DESC, end_date DESC);

-- Index for key events by significance and date
CREATE INDEX CONCURRENTLY IF NOT EXISTS ix_key_events_significance
ON key_events (user_id, intensity_score DESC, date DESC)
WHERE intensity_score >= 7;

-- Partial index for active insights
CREATE INDEX CONCURRENTLY IF NOT EXISTS ix_user_insights_active
ON user_insights (user_id, generated_date DESC, insight_type)
WHERE expires_at IS NULL OR expires_at > NOW();
*/

-- Insert default emotion categories for reference (optional)
-- Note: This is just for documentation, the app uses Python enums

-- Sample data (for development only)
-- Uncomment if you want some test data

/*
INSERT INTO users (id, username, email, created_at) VALUES
(uuid_generate_v4(), 'test_user', 'test@example.com', NOW())
ON CONFLICT DO NOTHING;
*/

-- Log successful initialization
DO $$
BEGIN
    RAISE NOTICE 'AI Diary Friend database initialized successfully!';
    RAISE NOTICE 'Extensions enabled: uuid-ossp, pg_trgm, btree_gin';
    RAISE NOTICE 'Tables will be created by SQLAlchemy on first application start';
END $$;