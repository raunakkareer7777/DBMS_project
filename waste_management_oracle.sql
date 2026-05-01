-- ============================================================
-- Oracle SQL Export of: waste_management.db
-- Generated for Oracle Database compatibility
-- ============================================================

-- Drop tables in reverse dependency order (if they exist)
BEGIN EXECUTE IMMEDIATE 'DROP TABLE CollectionRecord'; EXCEPTION WHEN OTHERS THEN NULL; END;
/
BEGIN EXECUTE IMMEDIATE 'DROP TABLE Household'; EXCEPTION WHEN OTHERS THEN NULL; END;
/
BEGIN EXECUTE IMMEDIATE 'DROP TABLE WasteCollector'; EXCEPTION WHEN OTHERS THEN NULL; END;
/
BEGIN EXECUTE IMMEDIATE 'DROP TABLE WasteType'; EXCEPTION WHEN OTHERS THEN NULL; END;
/
BEGIN EXECUTE IMMEDIATE 'DROP TABLE RecyclingCenter'; EXCEPTION WHEN OTHERS THEN NULL; END;
/

-- ============================================================
-- TABLE: Household
-- ============================================================
CREATE TABLE Household (
    household_id NUMBER PRIMARY KEY,
    address       VARCHAR2(200),
    zone          VARCHAR2(50)
);

INSERT INTO Household (household_id, address, zone) VALUES (2, 'B-202 Lake View', 'South');
INSERT INTO Household (household_id, address, zone) VALUES (3, 'C-303 City Center', 'East');
INSERT INTO Household (household_id, address, zone) VALUES (4, 'cbffb', 'cv');

-- ============================================================
-- TABLE: WasteCollector
-- ============================================================
CREATE TABLE WasteCollector (
    collector_id NUMBER PRIMARY KEY,
    name         VARCHAR2(100),
    contact_no   VARCHAR2(15)
);

INSERT INTO WasteCollector (collector_id, name, contact_no) VALUES (2, 'Suresh', '9876543220');
INSERT INTO WasteCollector (collector_id, name, contact_no) VALUES (3, 'frg', '112');
INSERT INTO WasteCollector (collector_id, name, contact_no) VALUES (4, 'Raunak', '8130477611');

-- ============================================================
-- TABLE: WasteType
-- ============================================================
CREATE TABLE WasteType (
    type_id  NUMBER PRIMARY KEY,
    category VARCHAR2(50)
);

INSERT INTO WasteType (type_id, category) VALUES (1, 'Organic');
INSERT INTO WasteType (type_id, category) VALUES (2, 'Plastic');
INSERT INTO WasteType (type_id, category) VALUES (3, 'Metal');

-- ============================================================
-- TABLE: RecyclingCenter
-- ============================================================
CREATE TABLE RecyclingCenter (
    center_id NUMBER PRIMARY KEY,
    location  VARCHAR2(100),
    capacity  NUMBER
);

INSERT INTO RecyclingCenter (center_id, location, capacity) VALUES (1, 'Industrial Area', 500);
INSERT INTO RecyclingCenter (center_id, location, capacity) VALUES (2, 'Eco Plant', 300);

-- ============================================================
-- TABLE: CollectionRecord
-- ============================================================
CREATE TABLE CollectionRecord (
    collection_id NUMBER PRIMARY KEY,
    household_id  NUMBER,
    collector_id  NUMBER,
    type_id       NUMBER,
    collection_date DATE,
    quantity      NUMBER,
    CONSTRAINT fk_cr_household  FOREIGN KEY (household_id)  REFERENCES Household(household_id),
    CONSTRAINT fk_cr_collector  FOREIGN KEY (collector_id)  REFERENCES WasteCollector(collector_id),
    CONSTRAINT fk_cr_wastetype  FOREIGN KEY (type_id)       REFERENCES WasteType(type_id)
);

INSERT INTO CollectionRecord (collection_id, household_id, collector_id, type_id, collection_date, quantity)
    VALUES (1, 1, 1, 1, TO_DATE('2026-05-01', 'YYYY-MM-DD'), 12);
INSERT INTO CollectionRecord (collection_id, household_id, collector_id, type_id, collection_date, quantity)
    VALUES (2, 2, 2, 2, TO_DATE('2026-05-01', 'YYYY-MM-DD'), 8);
INSERT INTO CollectionRecord (collection_id, household_id, collector_id, type_id, collection_date, quantity)
    VALUES (3, 3, 1, 3, TO_DATE('2026-05-01', 'YYYY-MM-DD'), 15);

COMMIT;
