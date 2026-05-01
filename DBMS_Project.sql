-- CREATE TABLE Household (
--     household_id NUMBER PRIMARY KEY,
--     address VARCHAR2(200),
--     zone VARCHAR2(50)
-- );

-- CREATE TABLE WasteCollector (
--     collector_id NUMBER PRIMARY KEY,
--     name VARCHAR2(100),
--     contact_no VARCHAR2(15)
-- );

-- CREATE TABLE WasteType (
--     type_id NUMBER PRIMARY KEY,
--     category VARCHAR2(50)
-- );

-- CREATE TABLE RecyclingCenter (
--     center_id NUMBER PRIMARY KEY,
--     location VARCHAR2(100),
--     capacity NUMBER
-- );

-- CREATE TABLE CollectionRecord (
--     collection_id NUMBER PRIMARY KEY,
--     household_id NUMBER,
--     collector_id NUMBER,
--     type_id NUMBER,
--     collection_date DATE,
--     quantity NUMBER,
--     FOREIGN KEY (household_id) REFERENCES Household(household_id),
--     FOREIGN KEY (collector_id) REFERENCES WasteCollector(collector_id),
--     FOREIGN KEY (type_id) REFERENCES WasteType(type_id)
-- );

--                          SAMPLE DATA

-- INSERT INTO Household VALUES (1, 'A-101 Green Park', 'North');
-- INSERT INTO Household VALUES (2, 'B-202 Lake View', 'South');
-- INSERT INTO Household VALUES (3, 'C-303 City Center', 'East');

-- INSERT INTO WasteCollector VALUES (1, 'Ramesh', '9876543210');
-- INSERT INTO WasteCollector VALUES (2, 'Suresh', '9876543220');

-- INSERT INTO WasteType VALUES (1, 'Organic');
-- INSERT INTO WasteType VALUES (2, 'Plastic');
-- INSERT INTO WasteType VALUES (3, 'Metal');

-- INSERT INTO RecyclingCenter VALUES (1, 'Industrial Area', 500);
-- INSERT INTO RecyclingCenter VALUES (2, 'Eco Plant', 300);

-- INSERT INTO CollectionRecord VALUES (1, 1, 1, 1, SYSDATE, 12);
-- INSERT INTO CollectionRecord VALUES (2, 2, 2, 2, SYSDATE, 8);
-- INSERT INTO CollectionRecord VALUES (3, 3, 1, 3, SYSDATE, 15);

--                          SQL Queries

-- SELECT * FROM Household;

--                          JOIN QUERY

-- SELECT h.address, wc.name, wt.category, c.quantity
-- FROM CollectionRecord c
-- JOIN Household h ON c.household_id = h.household_id
-- JOIN WasteCollector wc ON c.collector_id = wc.collector_id
-- JOIN WasteType wt ON c.type_id = wt.type_id;

--                        AGGREGATE QUERY

-- SELECT SUM(quantity) AS total_waste
-- FROM CollectionRecord;

--                        GROUP BY QUERY

-- SELECT wt.category, SUM(c.quantity) AS total_quantity
-- FROM CollectionRecord c
-- JOIN WasteType wt ON c.type_id = wt.type_id
-- GROUP BY wt.category;

--                        HAVING CLAUSE

-- SELECT collector_id, SUM(quantity) AS total
-- FROM CollectionRecord
-- GROUP BY collector_id
-- HAVING SUM(quantity) > 10;

--                           SUBQUERY

-- SELECT *
-- FROM CollectionRecord
-- WHERE quantity > (
--     SELECT AVG(quantity) FROM CollectionRecord
-- );

--                         VIEW CREATION

-- CREATE VIEW collection_summary AS
-- SELECT household_id, SUM(quantity) AS total_collected
-- FROM CollectionRecord
-- GROUP BY household_id;

-- SELECT * FROM collection_summary;

--                          PL/SQL

--                          TRIGGER
-- CREATE OR REPLACE TRIGGER check_quantity
-- BEFORE INSERT ON CollectionRecord
-- FOR EACH ROW
-- BEGIN
--     IF :NEW.quantity <= 0 THEN
--         RAISE_APPLICATION_ERROR(-20001, 'Quantity must be positive');
--     END IF;
-- END;
-- /

--                           TEST
-- INSERT INTO CollectionRecord VALUES (10,1,1,1,SYSDATE,-5);

--                         PROCEDURE
-- CREATE OR REPLACE PROCEDURE total_waste_proc IS
--     total NUMBER;
-- BEGIN
--     SELECT SUM(quantity) INTO total
--     FROM CollectionRecord;

--     DBMS_OUTPUT.PUT_LINE('Total waste collected: ' || total);
-- END;
-- /

--                           TEST
-- SET SERVEROUTPUT ON;
-- EXEC total_waste_proc;

--                          FUNCTION
-- CREATE OR REPLACE FUNCTION total_waste_func
-- RETURN NUMBER
-- IS
--     total NUMBER;
-- BEGIN
--     SELECT SUM(quantity) INTO total
--     FROM CollectionRecord;

--     RETURN total;
-- END;
-- /

--                            TEST
-- SELECT total_waste_func FROM dual;

--                           CURSOR
-- DECLARE
--     CURSOR c1 IS
--         SELECT collection_id, quantity FROM CollectionRecord;

--     cid CollectionRecord.collection_id%TYPE;
--     qty CollectionRecord.quantity%TYPE;
-- BEGIN
--     OPEN c1;
--     LOOP
--         FETCH c1 INTO cid, qty;
--         EXIT WHEN c1%NOTFOUND;

--         DBMS_OUTPUT.PUT_LINE('ID: ' || cid || ' Qty: ' || qty);
--     END LOOP;
--     CLOSE c1;
-- END;
-- /

-- SET SERVEROUTPUT ON;