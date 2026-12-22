INSERT INTO Users (user_id, name, email, password_hash, role, phone, area, loc_east, loc_north, notifications) VALUES
(1, 'Maya Fernando', 'maya@example.com', 'scrypt:32768:8:1$lL8xQ9mZp2vK4nRt$8b1d4e7f9a2c5b8e1d4f7a0c3b6e9d2f5a8c1b4e7d0a3c6b9e2f5a8c1b4e7d0a3c6b9e2f5a8c1b4e7d0a3c6b9e2f5a8c1b4e7d0a3c6b9e2f5a8c1b4e', 'Household', '+1 555-0101', 'Central', 2.0, 3.0, 'Push'),
(2, 'Daniel Cruz', 'daniel@example.com', NULL, 'Household', '+1 555-0102', 'East', 7.0, 1.0, 'Email'),
(3, 'Green Basket Café', 'greenbasket@example.com', NULL, 'Store', '+1 555-0103', 'Central', 3.0, 4.0, 'Both'),
(4, 'Hope Food Bank', 'hopefood@example.com', NULL, 'Charity', '+1 555-0104', 'Central', 4.0, 5.0, 'Both'),
(5, 'Sunrise Community Kitchen', 'sunrise@example.com', NULL, 'Charity', '+1 555-0105', 'North', 6.0, 6.0, 'Email'),
(6, 'Harbour Shelter', 'harbour@example.com', NULL, 'Charity', '+1 555-0106', 'Harbour', 9.0, 3.0, 'Push'),
(7, 'Leo Martin', 'leo@example.com', NULL, 'Household', '+1 555-0107', 'North', 1.0, 6.0, 'Push');

INSERT INTO Items (item_id, owner_id, name, quantity, category, storage, shelf_life_days, expiry_date, status) VALUES
(1, 1, 'Greek yogurt', '1.5 kg sealed', 'Dairy', 'Fridge', 10, DATE_ADD(CURDATE(), INTERVAL 1 DAY), 'Critical'),
(2, 1, 'Bananas', '0.9 kg', 'Produce', 'Pantry', 7, DATE_ADD(CURDATE(), INTERVAL 2 DAY), 'Use Soon'),
(3, 1, 'Spinach', '0.2 kg', 'Produce', 'Fridge', 7, DATE_ADD(CURDATE(), INTERVAL 3 DAY), 'Use Soon'),
(4, 3, 'Salad packs', '2 kg sealed', 'Produce', 'Fridge', 7, DATE_ADD(CURDATE(), INTERVAL 3 DAY), 'Claimed'),
(5, 1, 'Sourdough loaf', '0.7 kg', 'Bakery', 'Pantry', 5, DATE_ADD(CURDATE(), INTERVAL 4 DAY), 'Safe'),
(6, 1, 'Cheddar', '0.4 kg sealed', 'Dairy', 'Fridge', 10, DATE_ADD(CURDATE(), INTERVAL 9 DAY), 'Safe'),
(7, 2, 'Chicken breast', '0.6 kg sealed', 'Meat & fish', 'Fridge', 4, DATE_ADD(CURDATE(), INTERVAL 4 DAY), 'Safe'),
(8, 1, 'Tomato soup', '0.8 kg', 'Cooked meals', 'Fridge', 4, DATE_ADD(CURDATE(), INTERVAL 4 DAY), 'Safe'),
(9, 3, 'Croissants', '3 kg sealed', 'Bakery', 'Pantry', 5, DATE_ADD(CURDATE(), INTERVAL 5 DAY), 'Listed'),
(10, 2, 'Pasta', '1 kg sealed', 'Pantry', 'Pantry', 200, DATE_ADD(CURDATE(), INTERVAL 200 DAY), 'Safe'),
(11, 2, 'Basmati rice', '2 kg sealed', 'Pantry', 'Pantry', 150, DATE_ADD(CURDATE(), INTERVAL 150 DAY), 'Safe');

INSERT INTO Listings (listing_id, item_id, owner_id, pickup_start, pickup_end, status) VALUES
(1, 1, 1, NOW(), DATE_ADD(NOW(), INTERVAL 36 HOUR), 'open'),
(2, 9, 3, NOW(), DATE_ADD(NOW(), INTERVAL 96 HOUR), 'open'),
(3, 4, 3, NOW(), DATE_ADD(NOW(), INTERVAL 60 HOUR), 'locked');

INSERT INTO Claims (claim_id, listing_id, receiver_id, claim_window_hours, expires_at, status) VALUES
(1, 3, 4, 6, DATE_ADD(NOW(), INTERVAL 5 HOUR), 'active');

INSERT INTO ImpactLog (user_id, food_name, category, outcome, weight_kg, logged_date) VALUES
(1, 'Milk', 'Dairy', 'used', 1.0, DATE_SUB(CURDATE(), INTERVAL 2 DAY)),
(1, 'White bread', 'Bakery', 'wasted', 0.4, DATE_SUB(CURDATE(), INTERVAL 3 DAY)),
(3, 'Baguettes', 'Bakery', 'shared', 4.0, DATE_SUB(CURDATE(), INTERVAL 5 DAY)),
(1, 'Apples', 'Produce', 'used', 0.8, DATE_SUB(CURDATE(), INTERVAL 6 DAY)),
(2, 'Leftover curry', 'Cooked meals', 'used', 0.5, DATE_SUB(CURDATE(), INTERVAL 8 DAY)),
(3, 'Mixed veg box', 'Produce', 'shared', 5.0, DATE_SUB(CURDATE(), INTERVAL 9 DAY)),
(1, 'Brown bread', 'Bakery', 'wasted', 0.4, DATE_SUB(CURDATE(), INTERVAL 11 DAY)),
(1, 'Cheese slices', 'Dairy', 'used', 0.2, DATE_SUB(CURDATE(), INTERVAL 12 DAY)),
(2, 'Pasta sauce', 'Pantry', 'shared', 0.7, DATE_SUB(CURDATE(), INTERVAL 14 DAY)),
(1, 'Lettuce', 'Produce', 'wasted', 0.3, DATE_SUB(CURDATE(), INTERVAL 16 DAY)),
(3, 'Muffins', 'Bakery', 'shared', 2.5, DATE_SUB(CURDATE(), INTERVAL 18 DAY)),
(1, 'Eggs', 'Dairy', 'used', 0.6, DATE_SUB(CURDATE(), INTERVAL 20 DAY)),
(2, 'Canned beans', 'Pantry', 'shared', 1.2, DATE_SUB(CURDATE(), INTERVAL 22 DAY)),
(1, 'Tomatoes', 'Produce', 'used', 0.5, DATE_SUB(CURDATE(), INTERVAL 24 DAY));
