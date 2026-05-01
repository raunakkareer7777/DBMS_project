-- Run this in MySQL to create and seed the database
CREATE DATABASE IF NOT EXISTS waste_management;
USE waste_management;

CREATE TABLE IF NOT EXISTS Household (
    household_id INT PRIMARY KEY,
    address VARCHAR(200),
    zone VARCHAR(50)
);

CREATE TABLE IF NOT EXISTS WasteCollector (
    collector_id INT PRIMARY KEY,
    name VARCHAR(100),
    contact_no VARCHAR(15)
);

CREATE TABLE IF NOT EXISTS WasteType (
    type_id INT PRIMARY KEY,
    category VARCHAR(50)
);

CREATE TABLE IF NOT EXISTS RecyclingCenter (
    center_id INT PRIMARY KEY,
    location VARCHAR(100),
    capacity INT
);

CREATE TABLE IF NOT EXISTS CollectionRecord (
    collection_id INT PRIMARY KEY,
    household_id INT,
    collector_id INT,
    type_id INT,
    collection_date DATE,
    quantity INT,
    FOREIGN KEY (household_id) REFERENCES Household(household_id),
    FOREIGN KEY (collector_id) REFERENCES WasteCollector(collector_id),
    FOREIGN KEY (type_id) REFERENCES WasteType(type_id)
);

-- Sample Data
INSERT IGNORE INTO Household VALUES (1, 'A-101 Green Park', 'North');
INSERT IGNORE INTO Household VALUES (2, 'B-202 Lake View', 'South');
INSERT IGNORE INTO Household VALUES (3, 'C-303 City Center', 'East');

INSERT IGNORE INTO WasteCollector VALUES (1, 'Ramesh', '9876543210');
INSERT IGNORE INTO WasteCollector VALUES (2, 'Suresh', '9876543220');

INSERT IGNORE INTO WasteType VALUES (1, 'Organic');
INSERT IGNORE INTO WasteType VALUES (2, 'Plastic');
INSERT IGNORE INTO WasteType VALUES (3, 'Metal');

INSERT IGNORE INTO RecyclingCenter VALUES (1, 'Industrial Area', 500);
INSERT IGNORE INTO RecyclingCenter VALUES (2, 'Eco Plant', 300);

INSERT IGNORE INTO CollectionRecord VALUES (1, 1, 1, 1, CURDATE(), 12);
INSERT IGNORE INTO CollectionRecord VALUES (2, 2, 2, 2, CURDATE(), 8);
INSERT IGNORE INTO CollectionRecord VALUES (3, 3, 1, 3, CURDATE(), 15);

-- View
CREATE OR REPLACE VIEW collection_summary AS
SELECT household_id, SUM(quantity) AS total_collected
FROM CollectionRecord
GROUP BY household_id;

-- Trigger (MySQL syntax)
DROP TRIGGER IF EXISTS check_quantity;
DELIMITER $$
CREATE TRIGGER check_quantity
BEFORE INSERT ON CollectionRecord
FOR EACH ROW
BEGIN
    IF NEW.quantity <= 0 THEN
        SIGNAL SQLSTATE '45000'
        SET MESSAGE_TEXT = 'Quantity must be positive';
    END IF;
END$$
DELIMITER ;
