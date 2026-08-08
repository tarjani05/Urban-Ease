-- ============================================================
-- Urban Ease — Database Setup Script
-- Run with:  mysql -u root -p < database.sql
-- (or paste into MySQL Workbench / phpMyAdmin and execute)
-- ============================================================

DROP DATABASE IF EXISTS urban_ease;
CREATE DATABASE urban_ease CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE urban_ease;

-- ---------------------------------------------------------------
-- Customers
-- ---------------------------------------------------------------
CREATE TABLE users (
    id            INT AUTO_INCREMENT PRIMARY KEY,
    full_name     VARCHAR(120) NOT NULL,
    email         VARCHAR(150) NOT NULL UNIQUE,
    password_hash VARCHAR(255) NOT NULL,
    phone         VARCHAR(20),
    address       VARCHAR(255),
    created_at    TIMESTAMP DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB;

-- ---------------------------------------------------------------
-- Service categories (Cleaning, Plumbing, Electrical, ...)
-- ---------------------------------------------------------------
CREATE TABLE categories (
    id          INT AUTO_INCREMENT PRIMARY KEY,
    name        VARCHAR(100) NOT NULL,
    slug        VARCHAR(100) NOT NULL UNIQUE,
    description VARCHAR(255),
    icon        VARCHAR(50) NOT NULL DEFAULT 'sparkles'
) ENGINE=InnoDB;

-- ---------------------------------------------------------------
-- Individual bookable services within a category
-- ---------------------------------------------------------------
CREATE TABLE services (
    id                INT AUTO_INCREMENT PRIMARY KEY,
    category_id       INT NOT NULL,
    name              VARCHAR(120) NOT NULL,
    slug              VARCHAR(120) NOT NULL UNIQUE,
    description       TEXT,
    base_price        DECIMAL(10,2) NOT NULL,
    duration_minutes  INT NOT NULL DEFAULT 60,
    FOREIGN KEY (category_id) REFERENCES categories(id) ON DELETE CASCADE
) ENGINE=InnoDB;

-- ---------------------------------------------------------------
-- Local professionals (workers)
-- ---------------------------------------------------------------
CREATE TABLE workers (
    id                INT AUTO_INCREMENT PRIMARY KEY,
    full_name         VARCHAR(120) NOT NULL,
    email             VARCHAR(150),
    phone             VARCHAR(20),
    bio               TEXT,
    years_experience  INT NOT NULL DEFAULT 1,
    rating            DECIMAL(2,1) NOT NULL DEFAULT 4.5,
    jobs_completed    INT NOT NULL DEFAULT 0,
    price_per_hour    DECIMAL(10,2) NOT NULL,
    avatar_seed       VARCHAR(50),
    is_active         TINYINT(1) NOT NULL DEFAULT 1
) ENGINE=InnoDB;

-- ---------------------------------------------------------------
-- Which workers offer which services (many-to-many)
-- ---------------------------------------------------------------
CREATE TABLE worker_services (
    worker_id  INT NOT NULL,
    service_id INT NOT NULL,
    PRIMARY KEY (worker_id, service_id),
    FOREIGN KEY (worker_id)  REFERENCES workers(id)  ON DELETE CASCADE,
    FOREIGN KEY (service_id) REFERENCES services(id) ON DELETE CASCADE
) ENGINE=InnoDB;

-- ---------------------------------------------------------------
-- Bookings placed by customers (the "work order")
-- ---------------------------------------------------------------
CREATE TABLE bookings (
    id            INT AUTO_INCREMENT PRIMARY KEY,
    ticket_code   VARCHAR(20) NOT NULL UNIQUE,
    user_id       INT NOT NULL,
    worker_id     INT NOT NULL,
    service_id    INT NOT NULL,
    booking_date  DATE NOT NULL,
    booking_time  TIME NOT NULL,
    address       VARCHAR(255) NOT NULL,
    notes         TEXT,
    status        ENUM('pending','confirmed','in_progress','completed','cancelled') NOT NULL DEFAULT 'pending',
    total_price   DECIMAL(10,2) NOT NULL,
    created_at    TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id)    REFERENCES users(id)    ON DELETE CASCADE,
    FOREIGN KEY (worker_id)  REFERENCES workers(id)  ON DELETE RESTRICT,
    FOREIGN KEY (service_id) REFERENCES services(id) ON DELETE RESTRICT
) ENGINE=InnoDB;

-- ---------------------------------------------------------------
-- Customer feedback for a completed booking
-- ---------------------------------------------------------------
CREATE TABLE reviews (
    id         INT AUTO_INCREMENT PRIMARY KEY,
    booking_id INT NOT NULL UNIQUE,
    user_id    INT NOT NULL,
    worker_id  INT NOT NULL,
    rating     TINYINT NOT NULL CHECK (rating BETWEEN 1 AND 5),
    comment    TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (booking_id) REFERENCES bookings(id) ON DELETE CASCADE,
    FOREIGN KEY (user_id)    REFERENCES users(id)    ON DELETE CASCADE,
    FOREIGN KEY (worker_id)  REFERENCES workers(id)  ON DELETE CASCADE
) ENGINE=InnoDB;

-- ================================================================
-- SEED DATA
-- ================================================================

INSERT INTO categories (name, slug, description, icon) VALUES
('Home Cleaning',        'cleaning',    'Deep cleans, regular tidy-ups and move-out cleaning', 'broom'),
('Plumbing',              'plumbing',    'Leaks, fittings, drainage and bathroom installs',      'droplet'),
('Electrical',            'electrical',  'Wiring, switchboards, fittings and safety checks',     'bolt'),
('Painting',              'painting',    'Interior and exterior painting, touch-ups and texture','paint'),
('Appliance Repair',      'appliances',  'Repair and servicing for major home appliances',       'wrench'),
('Gardening & Landscaping','gardening',  'Lawn care, pruning and garden makeovers',              'leaf'),
('Moving & Packing',      'moving',      'Packing, loading and local relocation help',           'box'),
('Pest Control',          'pest-control','Inspection and treatment for common household pests',  'bug');

INSERT INTO services (category_id, name, slug, description, base_price, duration_minutes) VALUES
(1, 'Standard Home Cleaning',   'standard-home-cleaning', 'A full sweep, mop, dust and surface clean for every room.', 45.00, 90),
(1, 'Deep Cleaning',            'deep-cleaning',          'Detailed cleaning including grout, appliances and skirting.', 89.00, 180),
(1, 'Move-Out Cleaning',        'move-out-cleaning',      'End-of-lease clean to help you get your deposit back.', 99.00, 180),
(2, 'Leak Repair',              'leak-repair',            'Diagnose and fix leaking pipes, taps and fittings.', 55.00, 60),
(2, 'Bathroom Fitting Install', 'bathroom-fitting-install','Installation of taps, showers and sanitaryware.', 75.00, 90),
(3, 'Switchboard & Wiring Check','switchboard-wiring-check','Safety inspection and minor wiring corrections.', 65.00, 60),
(3, 'Light & Fan Installation', 'light-fan-installation', 'Fit new lighting fixtures, fans and switches.', 40.00, 45),
(4, 'Interior Wall Painting',   'interior-wall-painting', 'Fresh coat of paint for one or more rooms.', 120.00, 240),
(4, 'Exterior Touch-Up',        'exterior-touch-up',      'Weatherproof touch-ups for exterior walls and trims.', 150.00, 240),
(5, 'Washing Machine Repair',   'washing-machine-repair', 'Diagnosis and repair for washers not draining or spinning.', 60.00, 60),
(5, 'Refrigerator Repair',      'refrigerator-repair',    'Cooling, compressor and seal repairs.', 65.00, 60),
(6, 'Lawn Mowing & Trim',       'lawn-mowing-trim',       'Mowing, edging and hedge trimming.', 35.00, 60),
(6, 'Garden Makeover',          'garden-makeover',        'Planting, mulching and garden bed refresh.', 110.00, 180),
(7, 'Local Packing Help',       'local-packing-help',     'Professional packing of boxes and fragile items.', 40.00, 120),
(7, 'Full Move Assistance',     'full-move-assistance',   'Loading, transport support and unloading help.', 130.00, 240),
(8, 'General Pest Inspection',  'general-pest-inspection','Full property check for common pest activity.', 50.00, 60),
(8, 'Termite Treatment',        'termite-treatment',      'Targeted treatment for termite infestations.', 140.00, 120);

INSERT INTO workers (full_name, email, phone, bio, years_experience, rating, jobs_completed, price_per_hour, avatar_seed) VALUES
('Miguel Hart',      'miguel.hart@urbanease.com',    '555-0101', 'Detail-focused cleaner who treats every home like it is a hotel suite.', 6, 4.9, 412, 22.00, 'miguel'),
('Priya Nandan',     'priya.nandan@urbanease.com',   '555-0102', 'Specialist in deep cleans and move-out turnovers, quick and thorough.', 4, 4.8, 268, 20.00, 'priya'),
('Tomasz Wolak',     'tomasz.wolak@urbanease.com',   '555-0103', 'Licensed plumber with a decade fixing leaks big and small.', 10, 4.9, 601, 34.00, 'tomasz'),
('Ade Okafor',       'ade.okafor@urbanease.com',     '555-0104', 'Bathroom fit-out specialist, calm under pressure, tidy work.', 8, 4.7, 355, 32.00, 'ade'),
('Lena Fischer',     'lena.fischer@urbanease.com',   '555-0105', 'Certified electrician focused on home safety and clean wiring.', 7, 4.9, 289, 38.00, 'lena'),
('Carlos Duarte',    'carlos.duarte@urbanease.com',  '555-0106', 'Fast, friendly fixture and fan installation expert.', 5, 4.6, 190, 27.00, 'carlos'),
('Grace Lindqvist',  'grace.lindqvist@urbanease.com','555-0107', 'Painter with an eye for clean lines and even coverage.', 9, 4.8, 402, 30.00, 'grace'),
('Samuel Otieno',    'samuel.otieno@urbanease.com',  '555-0108', 'Exterior specialist, works around weather and tricky surfaces.', 11, 4.7, 331, 33.00, 'samuel'),
('Nadia Petrov',     'nadia.petrov@urbanease.com',   '555-0109', 'Appliance technician, especially quick with washer diagnostics.', 6, 4.8, 245, 29.00, 'nadia'),
('Jonah Reyes',      'jonah.reyes@urbanease.com',    '555-0110', 'Refrigeration-trained, no-fuss repairs done right the first time.', 8, 4.6, 198, 31.00, 'jonah'),
('Bianca Souza',     'bianca.souza@urbanease.com',   '555-0111', 'Garden lover who treats every lawn like her own.', 5, 4.9, 276, 24.00, 'bianca'),
('Declan Murphy',    'declan.murphy@urbanease.com',  '555-0112', 'Landscaping all-rounder, from mulch to full garden redesigns.', 9, 4.7, 344, 28.00, 'declan'),
('Rosa Jimenez',     'rosa.jimenez@urbanease.com',   '555-0113', 'Careful, efficient packer who labels everything so nothing gets lost.', 4, 4.8, 156, 21.00, 'rosa'),
('Victor Adeyemi',   'victor.adeyemi@urbanease.com', '555-0114', 'Leads full moving crews with zero drama and zero dents.', 7, 4.7, 233, 30.00, 'victor'),
('Emily Chastain',   'emily.chastain@urbanease.com', '555-0115', 'Pest control technician trained in low-toxicity treatments.', 6, 4.8, 210, 26.00, 'emily'),
('Farid Haidari',    'farid.haidari@urbanease.com',  '555-0116', 'Termite specialist known for thorough inspections.', 12, 4.9, 389, 36.00, 'farid'),
('Olivia Bennett',   'olivia.bennett@urbanease.com', '555-0117', 'Warm, reliable house cleaner, regulars request her by name.', 5, 4.9, 301, 21.00, 'olivia'),
('Hassan Malik',     'hassan.malik@urbanease.com',   '555-0118', 'Emergency leak response specialist, available on short notice.', 9, 4.8, 452, 35.00, 'hassan'),
('Ingrid Solberg',   'ingrid.solberg@urbanease.com', '555-0119', 'Electrical safety inspector with a meticulous checklist habit.', 10, 4.9, 298, 39.00, 'ingrid'),
('Marcus Webb',      'marcus.webb@urbanease.com',    '555-0120', 'Fast-turnaround interior painter for occupied homes.', 6, 4.6, 224, 28.00, 'marcus');

-- Map workers to the services they offer
INSERT INTO worker_services (worker_id, service_id) VALUES
(1,1),(1,2),(2,2),(2,3),(17,1),(17,3),
(3,4),(3,5),(18,4),(4,5),(4,4),
(5,6),(5,7),(6,7),(19,6),
(7,8),(7,9),(8,9),(20,8),
(9,10),(10,11),(9,11),
(11,12),(11,13),(12,13),(12,12),
(13,14),(13,15),(14,15),
(15,16),(15,17),(16,17);

-- No demo customer is seeded here — passwords must be hashed by the app.
-- Create your first account from the Sign Up page after the app is running.
