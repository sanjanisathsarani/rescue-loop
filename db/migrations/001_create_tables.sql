CREATE TABLE IF NOT EXISTS Users (
    user_id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    role ENUM('Household', 'Charity', 'Store') NOT NULL,
    phone VARCHAR(20) NOT NULL,
    loc_east DECIMAL(5,2) NOT NULL,
    loc_north DECIMAL(5,2) NOT NULL,
    notifications ENUM('Push', 'Email', 'Both') DEFAULT 'Push',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS Items (
    item_id INT AUTO_INCREMENT PRIMARY KEY,
    owner_id INT NOT NULL,
    name VARCHAR(100) NOT NULL,
    quantity VARCHAR(50),
    category ENUM('Dairy', 'Produce', 'Bakery', 'Meat & fish', 'Cooked meals', 'Pantry') NOT NULL,
    storage ENUM('Fridge', 'Freezer', 'Pantry') NOT NULL,
    shelf_life_days INT NOT NULL,
    expiry_date DATE NOT NULL,
    status ENUM('Safe', 'Use Soon', 'Critical', 'Listed', 'Claimed', 'Resolved') DEFAULT 'Safe',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (owner_id) REFERENCES Users(user_id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS Listings (
    listing_id INT AUTO_INCREMENT PRIMARY KEY,
    item_id INT NOT NULL,
    owner_id INT NOT NULL,
    pickup_start DATETIME NOT NULL,
    pickup_end DATETIME NOT NULL,
    status ENUM('open', 'locked', 'closed') DEFAULT 'open',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (item_id) REFERENCES Items(item_id) ON DELETE CASCADE,
    FOREIGN KEY (owner_id) REFERENCES Users(user_id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS Claims (
    claim_id INT AUTO_INCREMENT PRIMARY KEY,
    listing_id INT NOT NULL,
    receiver_id INT NOT NULL,
    claim_window_hours INT DEFAULT 6,
    expires_at DATETIME NOT NULL,
    owner_confirmed BOOLEAN DEFAULT FALSE,
    receiver_confirmed BOOLEAN DEFAULT FALSE,
    status ENUM('active', 'completed', 'expired') DEFAULT 'active',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (listing_id) REFERENCES Listings(listing_id) ON DELETE CASCADE,
    FOREIGN KEY (receiver_id) REFERENCES Users(user_id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS ImpactLog (
    log_id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NOT NULL,
    food_name VARCHAR(100) NOT NULL,
    category ENUM('Dairy', 'Produce', 'Bakery', 'Meat & fish', 'Cooked meals', 'Pantry') NOT NULL,
    outcome ENUM('used', 'shared', 'wasted') NOT NULL,
    weight_kg DECIMAL(5,2) NOT NULL,
    logged_date DATE NOT NULL,
    FOREIGN KEY (user_id) REFERENCES Users(user_id) ON DELETE CASCADE
);
