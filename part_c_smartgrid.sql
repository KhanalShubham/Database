-- ============================================================================
-- Part C Task 1: Smart Electricity Grid — Oracle SQL*Plus (Release 19)
-- Follows ST7086CEM Week 5 Oracle Example (SPOOL, DROP PURGE, DESC, SELECT *)
-- Run via: sqlplus system/oracle@localhost:1521/FREEPDB1 @"part_c_smartgrid.sql"
-- ============================================================================
SET LINESIZE 105
SET PAGESIZE 50
SET TAB OFF
SET FEEDBACK ON
SET TRIMOUT ON
SET TRIMSPOOL ON
SET ECHO ON

SPOOL part_c_oracle_spool.lst

DROP TABLE SubstationConsumption PURGE;

CREATE TABLE SubstationConsumption (
    ReadingNo      INTEGER      NOT NULL,
    SubstationNo   INTEGER      NOT NULL,
    UnitsConsumed  NUMBER(10,2) NOT NULL,
    Households     INTEGER      NOT NULL,
    Revenue        NUMBER(10,2) NOT NULL,
    QtrId          INTEGER      NOT NULL CHECK (QtrId BETWEEN 1 AND 4),
    MonthId        INTEGER      NOT NULL CHECK (MonthId BETWEEN 1 AND 12),
    YearId         INTEGER      NOT NULL,
    CONSTRAINT pk_substation_consumption PRIMARY KEY (ReadingNo, SubstationNo)
);

DESC SubstationConsumption;

INSERT INTO SubstationConsumption VALUES (40201,  5, 3240.5, 210, 486.10, 1,  1, 2025);
INSERT INTO SubstationConsumption VALUES (40202,  9, 2985.2, 195, 447.78, 1,  1, 2025);
INSERT INTO SubstationConsumption VALUES (40217,  5, 3110.0, 208, 466.50, 1,  1, 2025);
INSERT INTO SubstationConsumption VALUES (40233,  9, 4025.8, 240, 603.87, 2,  4, 2025);
INSERT INTO SubstationConsumption VALUES (40233, 14, 2870.4, 180, 430.56, 2,  4, 2025);
INSERT INTO SubstationConsumption VALUES (40259,  3, 3560.9, 225, 534.14, 3,  7, 2025);
INSERT INTO SubstationConsumption VALUES (40271, 14, 3890.1, 250, 583.52, 4, 10, 2025);
COMMIT;

SELECT * FROM SubstationConsumption;

COLUMN TotalUnitsConsumed FORMAT 99,990.00

SELECT SubstationNo,
       YearId,
       MonthId,
       SUM(UnitsConsumed) AS TotalUnitsConsumed
FROM SubstationConsumption
GROUP BY SubstationNo, YearId, MonthId
ORDER BY SubstationNo ASC, YearId ASC, MonthId ASC;

SPOOL OFF;
EXIT;
