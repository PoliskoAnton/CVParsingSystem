-- CV table for storing metadata
CREATE TABLE IF NOT EXISTS cv (
    id SERIAL PRIMARY KEY,
    filename VARCHAR NOT NULL,
    filepath VARCHAR NOT NULL,
    file_size INTEGER NOT NULL,
    status VARCHAR NOT NULL DEFAULT 'uploaded',
    uploaded_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Index for faster status queries
CREATE INDEX IF NOT EXISTS idx_cv_status ON cv(status);
