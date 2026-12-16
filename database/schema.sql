-- Medical Image Analysis System — database schema
-- Conceptual schema used for both MySQL and SQLite (SQLite types adapted in database.py)

CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY AUTO_INCREMENT,
    email VARCHAR(255) NOT NULL UNIQUE,
    password_hash VARCHAR(255) NOT NULL,
    full_name VARCHAR(255) NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS patient_profiles (
    id INTEGER PRIMARY KEY AUTO_INCREMENT,
    user_id INTEGER NOT NULL UNIQUE,
    date_of_birth DATE NULL,
    gender VARCHAR(32) NULL,
    phone VARCHAR(64) NULL,
    notes TEXT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS medical_images (
    id INTEGER PRIMARY KEY AUTO_INCREMENT,
    user_id INTEGER NOT NULL,
    original_filename VARCHAR(512) NOT NULL,
    stored_filename VARCHAR(512) NOT NULL,
    file_path VARCHAR(1024) NOT NULL,
    modality VARCHAR(32) NOT NULL,
    mime_type VARCHAR(128) NOT NULL,
    file_size INTEGER NOT NULL,
    uploaded_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS analysis_results (
    id INTEGER PRIMARY KEY AUTO_INCREMENT,
    image_id INTEGER NOT NULL UNIQUE,
    analysis_available INTEGER NOT NULL DEFAULT 0,
    image_type VARCHAR(32) NOT NULL,
    classification VARCHAR(128) NULL,
    confidence REAL NULL,
    model_name VARCHAR(128) NULL,
    message TEXT NULL,
    explanation TEXT NULL,
    condition_information TEXT NULL,
    common_symptoms TEXT NULL,
    suggested_specialist VARCHAR(255) NULL,
    sources_json TEXT NULL,
    disclaimer TEXT NULL,
    raw_cv_json TEXT NULL,
    raw_nlp_json TEXT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (image_id) REFERENCES medical_images(id) ON DELETE CASCADE
);
