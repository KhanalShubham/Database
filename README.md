# Database

Coursework artifacts and executable database scripts for **STW7086CEM Data Management Systems** (September Intake 2026), submitted by **Shubham Khanal**, **Pasang Yangchen Lama**, and **Nima Lama** to **Ritesh Singh (Module Leader)**.

## Repository Structure

- **Part A (Entity Relationship Modeling):**
  - `Regional_Airport_Network_Chen_ERD_Corrected.drawio` - Editable Complete Chen Notation ER diagram XML (draw.io)
  - `Regional_Airport_Network_Chen_ERD_Corrected.png` - High-resolution Complete Chen ERD export
  - `generate_corrected_chen_erd.py` - Generator script for the 12-entity Chen ERD
- **Part B (Oracle 19c SQL Programming - QuickBite Platform):**
  - `part_b_quickbite.sql` - Complete Oracle 19c DDL, sample data `INSERT` statements, `DESC`, and Analytical Queries 1-6 with `SPOOL` capture
  - `part_b_oracle_spool.txt` - Verified live Oracle 19c `SPOOL` transcript
- **Part C (Sequential SQL and Distributed MapReduce - Smart Electricity Grid):**
  - `part_c_smartgrid.sql` - Oracle 19c schema, quarter-aligned sample telemetry data, and monthly aggregation query
  - `part_c_oracle_spool.txt` - Verified live Oracle 19c `SPOOL` transcript
  - `generate_mapreduce_diagram.py` & `mapreduce_diagram.png` - Distributed 5-stage MapReduce architecture diagram
- **Part D (MongoDB NoSQL CRUD Queries - FreshCart):**
  - `part_d_freshcart_mongodb.js` - Executable `mongosh` script for seeding collections and running CRUD Queries 1-4
