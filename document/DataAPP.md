# Data APP (Sprint 5)

# Table of Contents 


[1. Introduction ](#1-introduction)  
[2. DataApp Requirements](#2-dataapp-requirements)<br>
-  [2.1. Functional Requirements](#21-functional-requirements)
- [2.2. Non-Functional Requirements](#22)

[3. System-architecture](#3-system-architecture)

- [3.1. High level Architecture](#31-high-level-architecture)

- [3.2. Components Overview](#32-components-overview)

- [3.3. End to end DataFlow](#33-end-to-end-data-flow)

[4. Filtering logic query mechanics](#4-filtering-logic--query-mechanics)

- [4.1. Star Schema used by the dashboard](#41-star-schema-used-by-the-dashboard)

- [4.2. Core measure days remaining to expiration](#42-core-measure-days-remaining-to-expiration)

- [4.3. How the timeline query works ](#43-how-the-timeline-query-works)

- [4.4. Filters and their effects](#44-filters-and-their-effects)

[5. Connection Between dataAPP and Data Cube](#5-connection-between-dataapp-and-data-cube)

[6. Automated pipeline](#6-automated-pipeline)

- [6.1. Pipeline Objectives](#61-pipeline-objectives)

- [6.2. Pipeline DataFlow](#62-pipeline-data-flow)

- [6.3. Error handling incremental logic](#63-error-handling--incremental-logic)

[7. Execution Instructions](#7-execution-instructions)

- [7.1. Running the pipeline](#71-running-the-pipeline)

- [7.1.1. Dependencies](#711-dependencies)

- [7.1.2. Environment Variables](#712-environment-variables)

[7.1.3. Starting the Infrastructure](#713-starting-the-infrastructure)

- [7.1.4. Triggering the pipeline](#714-triggering-the-pipeline)

- [7.1.5. Expected output ](#715-expected-output-and-logs)

- [7.2. Running the DataAPP](#72-running-the-dataapp)

- [7.2.1.](#721-dependencies)

- [7.2.2. Starting the dashboard](#722-starting-the-dashboard)

- [7.3. End to end validation](#73-end-to-end-validation)

[8. Tecnology Design Decision](#8-technology--design-decisions)

- [8.1. Frontend Streamlit](#81-frontend-streamlit-based-dataapp)

- [8.2. DataWarehouse Choice Clickhouse as analytical engine](#82-data-warehouse-choice-clickhouse-as-analytical-engine)

- [8.3. Why data cube views?](#83-why-data-cube-views)

- [8.4. Safe and Controlled Query Mechanics](#84-safe-and-controlled-query-mechanics)

- [8.5. Pipeline Strategy Incremental Medallion Architecture](#85-pipeline-strategy-incremental-medallion-architecture)

[9. Limitations Future Improvements](#9-limitations--future-improvements)


[10. References](#10-references)



# 1. Introduction
&emsp; The platform was designed to centralize the monitoring of legal, fiscal and operational documents that are critical for compliance and business continuity. Instead of manually tracking expiration dates in spreadsheets or fragmented systems, the solution consolidates different document families—such as CNDT, CND RFB, CRF FGTS, CREMESP registrations, service invoices (NFTS) and rental contracts—into a single analytical environment.

&emsp; In the previous sprint, the team implemented an analytical Data Cube in ClickHouse using a dimensional (Star Schema) model, with fact tables representing document-level measures and dimension tables describing time, businesses, parties and document metadata. Building on that foundation, this sprint focuses on the first functional version of the DataAPP: an interactive analytical dashboard that reads directly from the Data Cube views and exposes key indicators related to document expirations.

&emsp; The objective of this artifact is to document how the DataAPP consumes the analytical model created in the last sprint, how the automated pipeline keeps the data up to date, and which design and technology decisions were made to ensure consistency, performance and maintainability. This documentation also formalizes the functional and non-functional requirements of the DataAPP, the overall system architecture, execution instructions and the current limitations and improvement opportunities identified during implementation.

# 2. DataAPP Requirements

&emsp; Below are the Functional Requirements (what the system does) and Non-Functional Requirements (how it performs).Requirements define what the DataAPP must do and how it should behave from both a functional and operational perspective. They serve as a shared contract between stakeholders, guiding architectural decisions, implementation choices and validation criteria. Clearly defined requirements help prevent scope creep, align expectations, reduce rework and provide an objective basis for assessing whether the delivered solution meets the intended analytical goals.

&emsp;In the context of the Nexus platform, the DataAPP must present a reliable, interactive and up-to-date view of document expirations, always consistent with the Data Cube maintained by the automated pipeline. The following subsections describe the main Functional Requirements (what the system must do) and Non-Functional Requirements (how the system must perform and behave).


## 2.1. Functional Requirements
&emsp; Requirements serve the purpose of clearly defining what the system must do, how it should operate, and which behaviors are expected from the application. They act as the technical and strategic foundation for the development of the DataAPP, guiding all architectural, implementation, and validation decisions.

Establishing requirements in advance is essential because it:
- Ensures alignment with the client’s needs, preventing the development of features that are unnecessary or outside the intended scope.

- Organizes the team’s workflow, enabling better distribution of responsibilities and prioritization of deliverables.

- Reduces rework, as all team members share the same understanding of the final product.

- Defines objective validation criteria, allowing the team to verify whether the DataAPP meets the expected outcomes.

- Supports the system architecture, guiding decisions related to the dimensional model, filter structure, query logic, and interface design.

&emsp;  For these reasons, before implementing the interface, the automated pipeline, or the Data Cube queries, it is crucial to establish what functionalities the DataAPP must include and how each component should behave in order to address the business requirements.

&emsp;The following sections present the Functional Requirements (what the system must do) and the Non-Functional Requirements (how the system must perform), all defined in accordance with the client’s analytical needs and the objectives of this solution.


**RF01 – The DataAPP must retrieve data directly from the Data Cube views.**

The application must correctly connect to the fact and dimension views previously created.
This requirement ensures consistency with the dimensional model and prevents the DataAPP from using raw or unprocessed data.

**RF02 – The DataAPP must provide interactive filters based on the available document types.**

&emsp;The user must be able to apply filters such as CNPJ, Corporate Document (Contrato Social), Month, and Year, enabling precise exploration of the data according to document type and selected time period.
Any change to these filters must automatically trigger a new query to the Data Cube views, dynamically updating all interface components (KPIs, charts, and detailed table).

**RF03 – The DataAPP must dynamically update all components.**

&emsp;When a filter is modified, every element in the interface (charts, tables, and KPIs) must automatically refresh.
This requirement guarantees interactivity and a smooth analytical experience.

**RF04 – The DataAPP must display aggregated metrics (KPIs).**

&emsp;The application must show key business indicators such as totals, averages, counts, or derived metrics.
These metrics must always remain synchronized with the applied filters.

**RF05 – The DataAPP must display dynamic charts.**

&emsp;Charts must represent aggregated metrics, enabling visualizations such as time evolution, category comparison, or dimensional distribution.
They must accurately reflect the results returned by the executed query.

**RF06 – The DataAPP must display a detailed table.**

&emsp;The table must present granular data connected to the fact table and its corresponding dimensions.
It serves as the detailed analytical view for deeper exploration.

**RF07 – The DataAPP must execute parameterized SQL queries.**

&emsp;Queries to the Data Cube must use filter parameters to ensure security and performance.
This avoids SQL injection and supports a clean backend → Data Cube interaction model.

**RF08 – The DataAPP must reflect the data updated by the automated pipeline.**

&emsp;Whenever the pipeline runs and refreshes the Data Cube, the DataAPP must immediately display the updated data without requiring rebuilds, recompilation, or manual system restarts.

## 2.2. Non-Functional Requirements

&emsp; Non-Functional Requirements define how the DataAPP must behave in operational terms (performance, security, reliability, maintainability, etc.). Because the Nexus DataAPP is a read-only Streamlit dashboard that consumes the ClickHouse Data Cube (fed by an Airflow Medallion pipeline), these requirements focus on guaranteeing: (1) fast analytical interaction, (2) safe access to the analytical layer, (3) consistent freshness with the pipeline, and (4) reproducibility for academic and future production contexts.

**NFR01 – Performance (Interactive Response Time)**

The DataAPP must provide a responsive analytical experience.

- Target: KPI/cards and charts should update in ≤ 3 seconds after a filter change under normal dataset size.

- Upper bound: complex timeline queries should complete in ≤ 8 seconds.

- Design implication: prefer ClickHouse-side aggregations; avoid heavy Python-side transformations during interaction.

**NFR02 – Data Freshness & Consistency with the Data Cube**

The DataAPP must always reflect the latest state of the ClickHouse Data Cube produced by the pipeline.

- Target freshness: new/updated data should be visible within ≤ 60 seconds after being loaded into ClickHouse (due to st.cache_data(ttl=60)), or immediately after pressing Refresh.

- Consistency rule: all indicators and visuals must be computed from the same filtered dataset for a given user interaction to avoid mismatched numbers.

**NFR03 – Availability (Operational Uptime)**

The dashboard must be available for analytical access whenever the ClickHouse service is available.

- Target: DataAPP uptime ≥ 99% during working hours in development/staging environments.

- Dependency note: if ClickHouse is down/unreachable, the DataAPP must gracefully degrade (see NFR06).

**NFR04 – Scalability (Growth in Records and Document Types)**

The architecture must support scaling in:

- number of documents (historical growth),

number of companies/clients,

- number of document families (new Fact tables / new dimensions).
Requirement: adding a new document type should require only:

- loading it into the Star Schema / views in ClickHouse, and

- including it in the UNION/query layer (minimal UI changes).


**NFR05 – Security: Safe Querying & Injection Resistance**

The DataAPP must prevent unsafe SQL execution patterns.

- Do not interpolate raw user inputs directly into SQL strings.

- Use parameterized queries (preferred) or strictly controlled filter application (e.g., filtering in pandas after pulling a curated dataset).

- Only SELECT access must be allowed for the DataAPP user in ClickHouse (read-only role).

**NFR06 – Reliability & Graceful Degradation**

The DataAPP must fail safely and informatively.

- If ClickHouse is unreachable or a query fails, the UI must show:

- a clear error message (“database unavailable” / “query failed”),

- a suggestion to retry or use Refresh,

- and must not crash the whole application.

- Partial failures must not corrupt the UI state (e.g., show placeholders instead of broken charts).

**NFR07 – Observability (Logs & Basic Monitoring)**

The system must be diagnosable end-to-end.

- DataAPP must log:

- query execution time,

- query errors,

- refresh actions.

- Pipeline must retain task logs in Airflow for:

- Bronze OCR failures,

- Silver JSON parse/LLM failures,

- Gold ClickHouse insert failures.

- Target: it must be possible to identify which layer failed (Bronze/Silver/Gold/DataAPP) from logs.

**NFR08 – Maintainability (Modular Query and UI Code)**

The codebase must remain easy to extend and audit.

- Data-access logic must be centralized into dedicated functions (e.g., get_timeline_data, get_kpis, get_all_companies).

- SQL must be readable and versioned (preferably stored as .sql files or clearly delimited blocks).

- Business rules (like status thresholds) must be implemented once (or kept strictly consistent in SQL + Python).



# 3. System Architecture

&emsp; This section describes the overall architecture of the Nexus solution, covering the DataAPP, the analytical data layer (Data Cube), and the automated pipeline that keeps the information continuously updated. The goal is to provide a clear view of how documents flow from raw files in the data lake to analytical visualizations in the dashboard. 

## 3.1. High-Level Architecture

&emsp; From a high-level perspective, the system is organized around three main building blocks: the DataAPP implemented in Streamlit, the analytical Star Schema stored in ClickHouse, and the automated document pipeline based on the Medallion architecture.

&emsp; The DataAPP, referred to as “NEXUS Dashboard v2”, is a Python web application built with Streamlit. It provides a single-page analytical view focused on document expirations, exposing KPIs, a timeline chart, status distribution and document type breakdowns. All information shown in the interface is obtained in real time from the analytical database, without any direct interaction with raw files, OCR engines or LLM services.

&emsp; The analytical layer is implemented in ClickHouse, in the db_Nexus_3 database. This layer follows a Star Schema design, with fact tables that store document-level measures (such as remaining validity days and expiry dates) and dimension tables that represent business entities, time and document metadata. For this project, the Star Schema covers multiple document families, including CNDT, CND RFB, CRF FGTS, CREMESP, NFTS and rental contracts.

&emsp; Feeding this analytical model is an automated pipeline managed as a separate project and orchestrated by Apache Airflow. This pipeline follows the Medallion pattern: in the Bronze layer, raw PDFs are stored in MinIO and converted into text via Tesseract OCR; in the Silver layer, the text is processed by a local LLM (via Ollama) to generate structured JSON with null-value analysis and recovery; in the Gold layer, the JSON files are transformed into fact and dimension tables and loaded into ClickHouse. Once data reaches the Gold layer, it becomes immediately available for consumption by the DataAPP.

&emsp; A key architectural decision is that the Streamlit dashboard only communicates with ClickHouse. All interactions with MinIO, OCR and LLM services are encapsulated inside the pipeline. This separation clearly distinguishes the responsibilities: the pipeline prepares and guarantees the quality of the data, while the DataAPP focuses exclusively on querying and visualizing it.

## 3.2. Components Overview

&emsp; The DataAPP component is responsible for presenting the analytical information to the end user. It is implemented as a Streamlit script that configures the page layout, establishes a cached connection to ClickHouse using the `clickhouse_connect` client, and defines the functions that retrieve and transform data for the UI. The application executes SQL queries to obtain the list of companies, the available years, the set of documents with their expiry dates and the global KPIs. The results of these queries are loaded into pandas DataFrames and then used to build the filters, KPIs, timeline and charts. The application is strictly read-only with respect to the database and does not persist any business data.

&emsp; The analytical database in ClickHouse acts as the Data Cube for the solution. It stores fact tables such as `Fact_CNDT_Expiry`, `Fact_CND_RFB_Expiry`, `Fact_CRF_FGTS_Expiry`, `Fact_CREMESP_Expiry`, `Fact_NFTS_Expiry` and `Fact_Rental_Contract_Expiry`. These tables hold measures like `Days_Remaining_Validity` and keys to the corresponding dimensions. Surrounding the facts are several dimension tables, including business dimensions (for companies and establishments), metadata dimensions (for document identifiers and statuses) and the time dimension (`Dim_Time`), which encodes dates, years and months. The DataAPP queries this schema through joins and aggregations, treating it as a logical cube.

&emsp; The automated pipeline, implemented in the `nexus-pipeline` project, is split into Bronze, Silver and Gold layers. The Bronze layer interacts with MinIO to download PDFs, applies OCR using Tesseract and writes OCR text files back into MinIO. The Silver layer consumes these text files, calls the local LLM to perform structured extraction, analyzes and recovers nulls and saves normalized JSONs into a Silver area in MinIO. The Gold layer reads the JSONs, applies business rules and transformations, builds shared dimensions (such as time and geography) and populates the ClickHouse Star Schema. All orchestration is performed by Airflow DAGs dedicated to each layer and, optionally, a full-pipeline DAG that chains Bronze, Silver and Gold.

&emsp; In summary, the DataAPP consumes only ClickHouse; the Gold layer writes to ClickHouse; Bronze and Silver operate on MinIO and external services. This modularization simplifies maintenance and makes it clearer where each type of logic resides.

## 3.3. End-to-End Data Flow

&emsp; End-to-end, the system processes documents through the following sequence:

1. **Raw document ingestion (Data Lake – MinIO):**<br>
New PDFs are stored in MinIO and registered as part of the Bronze layer.

2. **Bronze processing (OCR):**<br>
The Bronze layer downloads PDFs, executes OCR using Tesseract, and uploads OCR-generated text files back to MinIO. At this stage, the content is still unstructured but machine-readable.

3. **Silver processing (LLM extraction and cleaning):** <br>
The Silver layer calls the local LLM to transform text into structured JSON, performs null analysis and recovery, and normalizes fields according to predefined document schemas. The resulting JSONs represent the raw structured records for the analytical model.

4. **Gold processing (Star Schema in ClickHouse):**<br>
The Gold layer reads the Silver JSONs, builds shared dimensions (e.g., `Dim_Time`, `Dim_Geography`), and loads document-level facts into tables such as `Fact_CNDT_Expiry`, `Fact_CND_RFB_Expiry`, `Fact_CRF_FGTS_Expiry`, `Fact_CREMESP_Expiry`, `Fact_NFTS_Expiry` and `Fact_Rental_Contract_Expiry`. At this point, all measures and keys are fully typed and aligned with the dimensional model.

5. **Analytical exposure (Data Cube):**<br>
The combination of fact and dimension tables in db_Nexus_3 acts as the Data Cube for the project. Time keys, business keys and document metadata provide multiple analytical perspectives over the same data.

6. **Consumption by the DataAPP:**<br>
The Streamlit DataAPP connects to ClickHouse and executes read-only queries that join facts and dimensions to retrieve document timelines, statuses and counts. User filters applied in the UI are propagated to the in-memory dataset returned by these queries, driving the timeline, breakdown charts and status distribution.

This flow can be summarized as:

**Raw PDFs → OCR/Text (Bronze) → Structured JSON (Silver) → Fact/Dim Tables (Gold in ClickHouse) → Analytical Queries → DataAPP Filters → KPIs, Timeline and Charts**

# 4. Filtering Logic & Query Mechanics

## 4.1. Star Schema Used by the Dashboard

The DataAPP works on top of a star schema in ClickHouse (database db_Nexus_3) with:

Fact tables (all with an expiration-related date and days remaining):

- Fact_CNDT_Expiry
- Fact_CND_RFB_Expiry
- Fact_CRF_FGTS_Expiry
- Fact_CREMESP_Expiry
- Fact_NFTS_Expiry
- Fact_Rental_Contract_Expiry

Each Fact table stores:

- Foreign keys to business / party dimensions
- Foreign key to the time dimension (Expiry_Time_FK, Due_Time_FK, End_Time_FK…)

- A numeric measure Days_Remaining_Validity (pre-calculated in the pipeline)

Dimension tables actually used by this dashboard:

- Dim_CNDT_Business

- Dim_CNDT_Metadata

- Dim_CND_RFB_Business

- Dim_CND_RFB_Metadata

- Dim_Business_FGTS

- Dim_CRF_FGTS_Metadata

- Dim_CREMESP_Establishment

- Dim_CREMESP_Professional

- Dim_NFTS_Parties

- Dim_Rental_Parties

- Dim_Time

Other dimensions defined in the model (e.g. Dim_Geography, Dim_Rental_Property, Dim_NFTS_Service, etc.) exist in the cube but are not used in this specific timeline dashboard.

## 4.2. Core Measure: Days Remaining to Expiration

The core measure is Days_Remaining_Validity stored directly in each Fact table.
It is calculated in the ETL pipeline and used everywhere in the app:

- In the KPIs (total, expired, critical, valid)

- In the timeline (status per point)

- In the tooltips (“Days: …”)

Status categories are derived from this measure with a simple rule:

- EXPIRED → Days_Remaining_Validity < 0

- CRITICAL → 0 ≤ Days_Remaining_Validity ≤ 30

- VALID → Days_Remaining_Validity > 30

This logic is implemented in:

- SQL (for KPI queries)

- Python (functions get_status_class and get_status_label)

## 4.3. How the Timeline Query Works

The main data source of the timeline is the function get_timeline_data(), which:

Queries all Fact tables at once with a single SQL UNION ALL:

- CNDT block → Fact_CNDT_Expiry + Dim_CNDT_Business + Dim_CNDT_Metadata

- CND_RFB block → Fact_CND_RFB_Expiry + Dim_CND_RFB_Business + Dim_CND_RFB_Metadata

- CRF_FGTS block → Fact_CRF_FGTS_Expiry + Dim_Business_FGTS + Dim_CRF_FGTS_Metadata

- CREMESP block → Fact_CREMESP_Expiry + Dim_CREMESP_Establishment + Dim_CREMESP_Professional

- NFTS block → Fact_NFTS_Expiry + Dim_NFTS_Parties

- RENTAL block → Fact_Rental_Contract_Expiry + Dim_Rental_Parties

For each block it selects:

- Doc_Type (constant string: 'CNDT', 'CND_RFB', 'CRF_FGTS', 'CREMESP', 'NFTS', 'RENTAL')

- Company (name from the relevant business/party dimension)

- Document_ID (certificate number, invoice ID or contract ID)

- Expiry_Date, Expiry_Year, Expiry_Month

- Days_Remaining_Validity as Days_Remaining

- Status (where available)

Expiry dates are obtained in a robust way:

Primary method: join on Dim_Time and use Dim_Time.Full_Date, Dim_Time.Year, Dim_Time.Month.

Fallback: when a Dim_Time row is missing, the date is reconstructed directly from the integer key *_Time_FK encoded as YYYYMMDD using calculations like:

```python
toDate(
  concat(
    toString(intDiv(f.Expiry_Time_FK, 10000)), '-',
    toString(intDiv(f.Expiry_Time_FK % 10000, 100)), '-',
    toString(f.Expiry_Time_FK % 100)
  )
)
```

The combined result is ordered by Expiry_Date and returned to Streamlit as a single DataFrame.

In Python, the app:

- Computes Status_Label from Days_Remaining (EXPIRED, CRITICAL, VALID)

- Draws a scatter Plotly chart with:(X = Expiry_Date, Y = Doc_Type)

- Color = status (expired / critical / valid)

## 4.4. Filters and Their Effects

The dashboard exposes three main filters:

### Company filter

Values come from get_all_companies():

```SQL

SELECT DISTINCT Company_Name      FROM Dim_CNDT_Business

UNION ALL

SELECT DISTINCT Business_Name     FROM Dim_CND_RFB_Business

UNION ALL

SELECT DISTINCT Business_Name     FROM Dim_Business_FGTS

UNION ALL

SELECT DISTINCT Establishment_Name FROM Dim_CREMESP_Establishment
```



For NFTS and RENTAL inside the timeline query:

- Company is Dim_NFTS_Parties.Provider_Name

- Company is Dim_Rental_Parties.Tenant_Name

After loading the full dataset, the filter is applied in pandas as:

```python
df = df[df['Company'].str.contains(company_filter, case=False, na=False)]"
```

### Year filter

Year options are retrieved from Dim_Time:

```SQL

SELECT DISTINCT t.Year

FROM Dim_Time t

WHERE t.Time_PK IN (

    SELECT Expiry_Time_FK FROM Fact_CNDT_Expiry
    UNION ALL SELECT Expiry_Time_FK FROM 
    Fact_CND_RFB_Expiry
    UNION ALL SELECT Expiry_Time_FK FROM Fact_CRF_FGTS_Expiry
    UNION ALL SELECT Expiry_Time_FK FROM Fact_CREMESP_Expiry

)

ORDER BY Year DESC

```

In Python, the filter is applied on the Expiry_Year column:

```python 
df = df[df['Expiry_Year'] == int(year_filter)]"
```

### Month filter

Values are 1–12, mapped to month names in the UI.

Filter applied on Expiry_Month similarly:

```python 
df = df[df['Expiry_Month'] == int(month_filter)]"
```

Result: the filter logic is completely consistent with the star schema:
business/party name from business dimensions, expiry date from time keys, and Days_Remaining_Validity from Fact tables.

# 5. Connection Between DataAPP and Data Cube


### 1. Connection method

The DataAPP is a Streamlit application that connects directly to the ClickHouse database.

* Technology: Streamlit (Python)
* Database: ClickHouse, database "db_Nexus_3"
* Client library: clickhouse_connect
* Protocol: HTTP (ClickHouse HTTP interface)
* Host and port: "10.8.8.10:8123"
* Authentication: ClickHouse user "default" with password (dev setup)
* Mode: direct query (no local copy of data in the app)

Code used to create the client:

```python
@st.cache_resource
def get_client():
    return clickhouse_connect.get_client(
        host="10.8.8.10",
        port=8123,
        username="default",
        password="20254si08",
        database="db_Nexus_3"
    )
```

The connection object is cached with "@st.cache_resource" so it is reused during the session.



### 2. Correspondence between filters and dimensions

The Streamlit filters in the UI are directly connected to specific columns of the dimension tables.

**Company filter**

* Values come from the union of several business / party dimensions:

  * Dim_CNDT_Business.Company_Name
  * Dim_CND_RFB_Business.Business_Name
  * Dim_Business_FGTS.Business_Name
  * Dim_CREMESP_Establishment.Establishment_Name
* In the timeline query, the company name is also taken from:

  * Dim_NFTS_Parties.Provider_Name (for NFTS)
  * Dim_Rental_Parties.Tenant_Name (for RENTAL)
* In the DataFrame, all these names are normalized in one column: Company
* The filter is applied in Python:

```python
if company_filter and company_filter != "All Companies":
    df = df[df['Company'].str.contains(company_filter, case=False, na=False)]
```

Year filter

* Source: Dim_Time.Year
* Years are selected with a query on Dim_Time`, using the time keys present in the Fact tables.
* In the timeline data, the year is available as column Expiry_Year.
* Filter:

```python
if year_filter and year_filter != "All Years":
    df = df[df['Expiry_Year'] == int(year_filter)]
```

Month filter

* Source: Dim_Time.Month or decoded from the integer time key (YYYYMMDD) when Dim_Time is missing.
* In the timeline data, month is available as Expiry_Month.
* Filter:

```python
if month_filter and month_filter != "All Months":
    df = df[df['Expiry_Month'] == int(month_filter)]
```

Status and KPIs (Expired, Critical, Valid)

* Source: measure Days_Remaining_Validity in each Fact table.
* Logic:

  * Days_Remaining_Validity < 0 → **EXPIRED**
  * 0 <= Days_Remaining_Validity <= 30 → **CRITICAL**
  * > 30 → **VALID**
* Used both in SQL (for KPIs) and in Python functions get_status_label / get_status_class.



### 3. How dimensional consistency is guaranteed

Dimensional consistency between the Data Cube and the DataAPP is based on the star schema and foreign keys.

### PK/FK relationships in the star schema

Each Fact table has foreign keys to its dimensions, for example:

-  Fact_CNDT_Expiry.CNDT_Business_FK → Dim_CNDT_Business.CNDT_Business_PK
-  Fact_CND_RFB_Expiry.CND_RFB_Business_FK → Dim_CND_RFB_Business.CND_RFB_Business_PK
-  Fact_CRF_FGTS_Expiry.Business_FK → Dim_Business_FGTS.Business_FGTS_PK
-  Fact_CREMESP_Expiry.Establishment_FK → Dim_CREMESP_Establishment.Establishment_PK
-  Fact_NFTS_Expiry.Party_FK → Dim_NFTS_Parties.NFTS_Party_PK
-  Fact_Rental_Contract_Expiry.Rental_Parties_FK → Dim_Rental_Parties.Rental_Parties_PK

Time dimension:

-  Fact_*_Expiry.Expiry_Time_FK / Due_Time_FK / End_Time_FK → Dim_Time.Time_PK

   The SQL queries in the app always use these keys to join Fact and Dimension tables.

### Shared time dimension

   * All dates related to expiration or due dates use the same Dim_Time.
   * When a Dim_Time row is missing, the date is reconstructed from the integer key (format YYYYMMDD) with the same decoding logic.
   * This guarantees consistent Year and Month across all document types.

#### Unified company concept at UI level

   * Even if the company / business information is stored in different dimensions per document type, the Streamlit app unifies them into a single logical filter “Company”.
   * This is done by unioning the name columns of the different business/party dimensions.
   * This gives a consistent user experience, while keeping the physical model normalized.

#### ETL pipeline responsibility

The ingestion pipeline (Python + LLM + ClickHouse) is responsible for:

 * Creating / updating dimension tables with cleaned and normalized keys.
 * Inserting Fact rows with correct foreign keys to these dimensions.

The DataAPP only reads the cube; it does not change or repair dimensional data.



### 4. How updates in the Data Cube appear in the DataAPP

The link between the pipeline, the cube and the DataAPP works as follows:

### Daily update by Airflow

 Airflow runs the pipeline every day.
   * Steps:

     * Read documents from MinIO (PDF)
     * OCR + LLM extraction
     * Cleaning and null handling
     * Insert / update data in ClickHouse Fact and Dimension tables in db_Nexus_3

#### Direct queries from Streamlit

   * The DataAPP does not store a permanent local copy of the data.
   * Every interaction (page load, filter change, click on “Refresh”) triggers new SQL queries to ClickHouse through clickhouse_connect.

#### Short caching in Streamlit

Data functions use @st.cache_data(ttl=60):

* get_all_companies
* get_timeline_data
* get_available_years
* get_kpis
This means:

* Results are cached for 60 seconds.
* After 60 seconds, the next call reloads data from ClickHouse.

There is also a manual refresh button:

```python
if st.button("Refresh", use_container_width=True):
    st.cache_data.clear()
    st.experimental_rerun()
```

#### Effect for the user**

When the pipeline finishes and the cube is updated in ClickHouse:

The new data is visible in the DataAPP as soon as:

- The 60-second cache expires, or
- The user presses the “Refresh” button.

There is no additional synchronization step: the DataAPP always reads live data from the Data Cube in ClickHouse.


# 6. Automated Pipeline

&emsp; The automated pipeline of the Nexus documents platform is responsible for transforming raw documents into high-quality analytical data that can be consumed by the DataAPP through Data Cube views. It follows a Medallion architecture, organized into Bronze, Silver, and Gold layers, and is fully orchestrated using Apache Airflow running in a Docker-based environment. This design ensures traceability across all stages of the process, from raw PDF ingestion to the final dimensional model in ClickHouse, while providing resilience, observability, and clear separation of responsibilities between layers.

&emsp; At a high level, the Bronze layer manages raw data ingestion and OCR, the Silver layer performs LLM-driven extraction and data quality enhancement, and the Gold layer consolidates the cleansed information into a star schema suitable for analytical queries. Throughout the pipeline, logs and metrics are collected to support monitoring, troubleshooting, and validation activities, and the resulting data structures form the foundation for the Data Cube consumed by the DataAPP.

## 6.1. Pipeline Objectives

&emsp; The primary objective of the automated pipeline is to guarantee that all stages of document processing—ingestion, OCR conversion, structured extraction, validation, transformation, and analytical loading—are executed in a consistent, reliable, and reproducible manner. The pipeline is orchestrated through Apache Airflow, which ensures full automation of the workflow across all layers of the Medallion Architecture. Although the pipeline is scheduled to run once every 24 hours, its execution is entirely automated: once the scheduler is active, no manual triggers, external scripts, or user actions are required for the Bronze, Silver, or Gold layers to process new data and refresh the analytical structures.

&emsp; Within this automated execution model, the pipeline is responsible for reading raw documents from the ingestion layer, parsing and transforming extracted fields, casting values into the appropriate analytical types, and loading validated information into the fact and dimension tables that compose the project’s Star Schema. Following the loading process, the pipeline refreshes the Data Cube views that support the DataAPP, ensuring that the analytical interface remains synchronized with the most recent available data. These objectives collectively ensure operational robustness, minimize human error, and maintain a continuously updated analytical environment for downstream consumption.

## 6.2. Pipeline Data Flow

&emsp; The end-to-end data flow starts when new PDF documents are stored in a designated MinIO bucket for raw files. The Bronze layer, implemented in the BronzeLayer module and orchestrated by the bronze_layer Airflow DAG, downloads these PDFs into a temporary local directory and processes each file with Tesseract OCR. The OCR step converts PDF pages into text, producing `.txt` files that are stored under the Bronze path in MinIO as well as in temporary folders used during processing. This layer is responsible for bridging the gap between binary documents and machine-readable text and for ensuring that already processed files can be identified and skipped in subsequent runs.

&emsp; Once the text files are available, the Silver layer takes over. It reads the OCR outputs from the Bronze storage locations and, for each document, builds an appropriate prompt according to its type and the expected schema. A local LLM, accessed through the LLMClient, is used to transform the unstructured text into structured JSON objects that capture relevant fields for downstream analysis. These JSON objects are cleaned, validated, and temporarily stored in local directories before being uploaded to the Silver path in MinIO. The Silver layer also performs a null analysis to identify fields with a high proportion of missing values and may trigger an additional pass of LLM-based processing to attempt null recovery. Fields that consistently fail to reach a minimum data quality threshold can be removed from the final schema to avoid polluting the Gold layer with low-value attributes.

&emsp; The Gold layer is responsible for modeling and loading the data into ClickHouse. It reads the structured JSON files from the Silver layer, applies business rules and transformations, builds shared dimensions such as time and geography, and generates business-specific dimensions and fact tables for each document domain (for example, NFTS, CRF FGTS, CREMESP, rental contracts, CNDT, and CND RFB). Primary keys and foreign keys are typically derived using hash-based identifiers to ensure uniqueness and reproducibility. Metrics such as expiry dates and days until expiration are calculated during this stage. The transformed data is inserted into ClickHouse using batch operations to optimize performance, and a star schema is established as the foundation for the analytical layer.

&emsp; On top of the star schema, the project defines Data Cube views that encapsulate the logic of aggregations, joins, and filters in a query-friendly way. The DataAPP does not interact directly with raw tables or intermediate structures; instead, it relies exclusively on these views. As a result, any data that successfully passes through the Bronze, Silver, and Gold layers becomes visible to the DataAPP through consistent, versioned views that reflect the latest state of the pipeline.


## 6.3. Error Handling & Incremental Logic

&emsp; The pipeline has been designed to be tolerant to failures and safe to re-execute, supporting incremental processing of new data while minimizing the risk of data duplication or corruption. In the Bronze layer, network issues when connecting to MinIO are handled through Airflow’s retry mechanisms, and any corrupted or unreadable PDF files are logged and skipped without blocking the processing of other documents. OCR timeouts and resource-related failures are treated similarly, with retries and clear logging so that problematic files can be diagnosed later. Idempotency at this stage is achieved by checking whether a given PDF has already been processed and by avoiding re-processing when corresponding OCR outputs already exist.

&emsp; In the Silver layer, the main risks are related to interaction with the LLM and the quality of the extracted JSON. The `LLMClient` implements a retry strategy with exponential backoff for transient failures, such as temporary unavailability of the model or network interruptions. JSON responses are validated and cleaned before being accepted; if a response cannot be parsed or does not conform to the expected structure, the associated document is marked as failed and removed from the current run, while the rest of the pipeline continues. Documents with empty or extremely short OCR output can be flagged and skipped, as they are unlikely to yield meaningful structured data. The null analysis and recovery mechanisms provide a controlled way to attempt improvement of partially extracted data while also allowing the removal of persistently low-quality fields.

&emsp; In the Gold layer, error handling is focused on database connectivity and schema integrity. The ClickHouse client verifies the connection before execution, and DDL operations are designed to be idempotent so that star schema creation can be safely re-run when necessary. Batch insert operations are used to load fact and dimension tables, and any failure at this stage is logged with sufficient detail to identify the offending batch. When possible, individual problematic records are skipped while preserving the consistency of the rest of the dataset. Because the pipeline is structured around clearly separated layers, it is possible to re-run only the Gold DAG after correcting an issue in transformation logic, without re-executing Bronze and Silver.

&emsp; From an incremental perspective, the pipeline is oriented towards processing only new or changed documents, rather than performing full reloads on every run. This is supported by the ability of Bronze and Silver to detect already processed files and by the design of the Gold layer to upsert or reload only the necessary subsets of data. Full reloads remain possible in non-production environments or in special scenarios such as major schema changes or historical corrections, but the default operational mode is incremental, which reduces processing time and resource consumption while keeping the analytical layer up to date.

# 7. Execution Instructions

&emsp; This section describes how to execute the automated data pipeline and the dashboard (DataAPP) in a reproducible way, including prerequisites, environment configuration and basic validation steps to confirm that the end-to-end flow is working as expected.

## 7.1. Running the Pipeline

&emsp; In this project, the data pipeline is not executed via a standalone python `pipeline/run_pipeline.py` script.
Instead, it is fully containerized and orchestrated by Apache Airflow inside the `nexus-pipeline` directory, using Docker and docker-compose.

### 7.1.1. Dependencies

To run the pipeline, the following dependencies are required on the host machine:

- Docker and docker-compose installed and running.

- Access to the nexus-pipeline/ repository, which contains:

    - `docker-compose.yml` (orchestration of Airflow, MinIO, ClickHouse and Postgres),

    - Dockerfile (custom Airflow image),

    - `requirements.txt` (Python dependencies for the pipeline),

    - the `dags`/, `layers`/, `config`/, `connectors`/, `utils`/ and `tests`/ folders.

Python packages such as `apache-airflow`, `minio`, `clickhouse-driver`, pandas and others are installed inside the Airflow container using pip, based on the requirements.txt defined in the project.

### 7.1.2 Environment Variables

Runtime configuration is centralized in the .env file located in the nexus-pipeline/ directory.
Typical variables include (example):

**MinIO**<br>
`MINIO_ACCESS_KEY=your_access_key`<br>
`MINIO_SECRET_KEY=your_secret_key`<br>
**ClickHouse**<br>
`CH_PASSWORD=your_password`<br>
**Airflow**<br>
`AIRFLOW__CORE__LOAD_EXAMPLES=False`
`AIRFLOW__CORE__EXECUTOR=LocalExecutor`

Before starting the pipeline, these values must be set according to the target environment (development, staging or production). The Settings module in config/settings.py reads and validates these variables at startup.

### 7.1.3. Starting the Infrastructure

To start all services required by the pipeline (Airflow Webserver, Airflow Scheduler, MinIO, ClickHouse and Postgres), execute the following command from inside the nexus-pipeline/ directory:

```
docker-compose up -d --build
```

This command builds the custom Airflow image (if necessary) and brings all containers up in detached mode.
After a few seconds, the Airflow Web UI is available at:
```
http://localhost:8081
```

In the `docker-compose.yml`, the Airflow webserver container is typically mapped as 8081:8080, which is why the external port is 8081.

### 7.1.4. Triggering the Pipeline

&emsp;The document pipeline is orchestrated by a full pipeline DAG (for example, full_pipeline) that coordinates the Bronze, Silver and Gold layers. There are two main ways to execute it:

- Automatically: the DAG is scheduled in Airflow (e.g., daily at a certain time). Once the scheduler is running, the pipeline executes according to its configured schedule, requiring no manual intervention.

- Manually (on demand): useful for development, testing or forced reloads. In this case, the DAG can be triggered from the host via the scheduler container:

```
docker exec airflow-scheduler airflow dags trigger full_pipeline
```
&emsp;This command tells the running Airflow scheduler to create a new run of the full_pipeline DAG, which then orchestrates the Bronze → Silver → Gold sequence.

### 7.1.5. Expected Output and Logs

&emsp;When the pipeline runs successfully, the following high-level outcomes are expected:

- New or updated documents are processed in the Bronze layer (OCR applied to PDFs stored in MinIO).

- Structured JSON files are produced and normalized in the Silver layer.

- Fact and dimension tables in ClickHouse (Star Schema) are updated in the Gold layer, inside the db_Nexus_3 database.

Logs can be inspected in two ways:

- Through the Airflow Web UI (http://localhost:8081), by opening the full_pipeline DAG and clicking on each task to view its logs.

- Through container logs on the host, for example:

```
docker logs airflow-scheduler
docker logs airflow-webserver
```

&emsp;Any errors in the OCR process, LLM extraction, JSON parsing or ClickHouse writes are recorded in these logs and in the Airflow task views, enabling debugging of individual layers without impacting the rest of the system.


## 7.2. Running the DataAPP

&emsp; Unlike the generic template that assumes a Node.js/Angular application (`npm install` / `npm start`), the Nexus DataAPP is implemented as a Python Streamlit application. It connects directly to ClickHouse and renders the dashboard “NEXUS – Document Timeline”.

### 7.2.1. Dependencies

To run the DataAPP locally, the following are required:

- Python 3.x installed on the host machine.

- pip (Python package manager).

- The dashboard source code, including the Streamlit script (for example, a file such as nexus_dashboard_v2.py or equivalent).

- Required Python libraries, based on the imports in the code, such as:

    - streamlit

    - clickhouse-connect

    - pandas

    - plotly (both plotly.express and plotly.graph_objects)

If the project provides a dedicated requirements.txt for the dashboard, all dependencies can be installed with:
```
pip install -r requirements.txt
```

```
pip install streamlit clickhouse-connect pandas plotly
```

&emsp;The DataAPP expects the ClickHouse instance (used by the pipeline) to be reachable using the host, port, username, password and database configured in the get_client() function. In the current implementation, the dashboard connects to db_Nexus_3 via clickhouse_connect.get_client(...).

### 7.2.2. Starting the Dashboard

&emsp; From the directory where the Streamlit script is located (for example, where the dashboard file is saved), the application can be started with:
```
streamlit run <your_dashboard_file>.py
```

&emsp; Replacing <your_dashboard_file>.py with the actual file name containing the code you shared (e.g., nexus_dashboard_v2.py).

By default, Streamlit serves the application on:
```
http://localhost:8501
```


&emsp; Once the command is running, opening this URL in the browser displays the full DataAPP interface, including:

- the KPI cards (Total Documents, Expired, Critical, Valid),

- the expiry timeline chart,

- the document type breakdown and status distribution,

- and the filter controls for company, year and month.


## 7.3. End-to-End Validation

&emsp; To validate that the entire solution—from raw documents to the analytical dashboard—is working as intended, the following end-to-end procedure is recommended:
1. **Prepare test input in the raw layer**<br>
Add a small set of representative test documents to the Bronze input location in MinIO (for example, the bucket or prefix used by the Bronze layer to read PDFs). These documents should cover multiple document types (CNDT, CND RFB, CRF FGTS, CREMESP, NFTS, rental contracts) whenever possible.<br>

2. **Run the automated pipeline**<br>
Ensure that the Docker infrastructure is up:
```
cd nexus-pipeline
docker-compose up -d --build
```
Then trigger the full pipeline DAG (if you do not want to wait for the scheduled execution):
```
docker exec airflow-scheduler airflow dags trigger full_pipeline
```
Monitor the DAG run in the Airflow Web UI (http://localhost:8081) until all tasks in Bronze, Silver and Gold complete successfully.

3. **Verify data in ClickHouse (optional but recommended)**<br>
Using a SQL client or ClickHouse console, execute simple SELECT queries on the target ClickHouse tables (for example, Fact_CNDT_Expiry, Fact_CND_RFB_Expiry, etc.) to confirm that new records corresponding to the test documents have been inserted and that dates and remaining validity values are correctly computed.

4. **Open the DataAPP**<br>
Start the dashboard with:
```
streamlit run <your_dashboard_file>.py
```
Then access the application (by default at http://localhost:8501) and wait for the initial load. The DataAPP will connect to db_Nexus_3 and retrieve the updated analytical dataset.

5. **Apply filters and validate the output**<br>
Use the company, year and month filters to locate the test documents that were just ingested.
Validate that:

- The documents appear on the expiry timeline with correct expiry dates and status (EXPIRED, CRITICAL, VALID).

- The KPI counters (Total, Expired, Critical, Valid) reflect the new data.

- The document type breakdown and status distribution include the test records in the expected categories.

If all these checks pass, it confirms that:

- the pipeline is correctly processing raw documents and loading them into ClickHouse, and

- the DataAPP is consuming the refreshed analytical model and updating all visual components based on the latest available data.




# 8. Technology & Design Decisions

&emsp; The solution combines a lightweight Python-based frontend, an analytical database optimized for columnar workloads and a fully automated pipeline orchestrated with Airflow. This section summarizes the main technology and design decisions that shaped the system and explains how they support the functional and non-functional requirements of the DataAPP.

## 8.1. Frontend: Streamlit-Based DataAPP

&emsp; The first version of the DataAPP was implemented in Streamlit instead of a SPA framework (Angular/React/Vue) because it is strongly aligned with data-centric use cases and Python-based teams. It allows fast iteration, native integration with pandas and Plotly, and minimal boilerplate for dashboards.

&emsp; The app is structured as a single Streamlit script that defines the layout, creates a cached ClickHouse client and centralizes data-access functions (e.g. get_all_companies, get_available_years, get_timeline_data, get_kpis). These functions encapsulate the SQL queries and return pandas DataFrames or scalar values used in KPIs and charts. Caching (st.cache_resource and st.cache_data) avoids unnecessary reconnections and repeated queries, balancing performance and data freshness. This keeps the UI layer thin and close to the analytical logic, and the current implementation can later serve as a prototype for a possible React/Angular rewrite without changing the Data Cube or pipeline.

## 8.2. Data Warehouse Choice: ClickHouse as Analytical Engine

&emsp; ClickHouse was selected as the analytical database due to its columnar storage, high-performance OLAP engine and good fit for aggregations over large fact tables. The DataAPP’s main operations—filtering, counting and grouping documents by time and business dimensions—benefit directly from this architecture.

&emsp; The db_Nexus_3 database follows a Star Schema: fact tables store document-level metrics (such as Days_Remaining_Validity), while dimension tables describe time, businesses, parties and metadata. This model simplifies joins and aggregations and allows the DataAPP to treat the schema as a logical Data Cube. ClickHouse’s scalability also supports future growth in clients, document types and historical depth without changing the architectural foundation.


## 8.3. Why Data Cube Views?

&emsp; Although the Star Schema is implemented with physical tables, the solution uses views or standardized query patterns as a stable logical layer for consumers. This separates storage concerns from analytical consumption and brings three main benefits:

- **Consistency:** all consumers use the same curated definitions of measures and dimensions.

- **Performance:** views can be optimized or materialized without changing the interface exposed to the DataAPP.

- **Maintainability:** changes in the physical model can be absorbed behind the view layer, minimizing impact on the dashboard.



## 8.4. Safe and Controlled Query Mechanics

&emsp; Even in an internal context, the DataAPP avoids interpolating user inputs directly into SQL strings. Filters are either applied on a pre-defined dataset in pandas or passed as controlled parameters in SQL. This reduces SQL injection risk, keeps queries more readable and makes it clearer which parts are static versus driven by user interaction, aligning with best practices for analytical applications that may later reach a broader audience.

## 8.5. Pipeline Strategy: Incremental Medallion Architecture

&emsp; The document pipeline follows the Medallion pattern (Bronze → Silver → Gold) with an incremental strategy. Instead of reprocessing all documents on every run, the pipeline detects and processes only new or changed files, leaving successfully processed items untouched.

&emsp; This approach reduces execution time and resource usage (OCR, LLM, database writes), increases stability (each layer can be re-run independently when logic changes) and improves traceability (it is easier to locate in which stage a document failed). Full reloads remain possible in development or in case of major schema changes, but the standard operating mode is incremental, feeding a continuously updated Data Cube that the DataAPP queries daily.

# 9. Limitations & Future Improvements

&emsp; Although the current version of the Nexus DataAPP and pipeline meets the core requirement of monitoring document expirations, there are identified limitations and clear directions for evolution.

&emsp; On the analytical side, the dashboard currently exposes a minimal set of filters (company, year, month). It does not yet provide dedicated filters for document type, status or geography, even though the Data Cube already contains these dimensions. The detailed table is functional but basic, without advanced features such as column search, export options or visual emphasis for high-risk items. Visually, the app is optimized for desktop, with limited responsiveness, accessibility tuning and design system integration.

&emsp; Operationally, the pipeline runs daily under Airflow but still depends on manual monitoring via the Airflow UI and container logs. There is no full alerting setup (e.g. notifications for DAG failures or abnormal error rates), and access control remains coarse: there is no role-based separation of views or row-level security per client beyond what can be modeled in queries.

Future improvements include:

- Expanding filters (document type, status, geography, client groups) and creating new analytical views (e.g. top companies by expirations, upcoming expirations in specific time windows).

- Refining the UI (responsive layout, sorting and export in tables, quick actions like “only expired” or “only critical”, alignment with a design system).

- Adding more advanced KPIs and dashboards (compliance indicators, expiration trends, risk concentration).

- Integrating operational monitoring and alerting for the pipeline.

- Introducing role-based access control (RBAC) and, in a later stage, more granular security mechanisms at the Data Cube level.

&emsp; These points form a roadmap for next sprints, preserving the architectural principles already defined for the DataAPP, the Data Cube and the automated pipeline, while progressively increasing robustness and analytical depth.

# 10. References
Criando Data Apps: https://docs.dadosfera.ai/docs/data-apps

What is a Data App?: https://plotly.com/blog/what-is-a-data-app/

Use AI Via an End-to-End Data Lakehouse to Increase Data Lifecycle Efficiency: https://www.cloudera.com/campaign/use-ai-via-an-end-to-end-data-lakehouse-to-increase-data-lifecycle-efficiency.html?utm_medium=sem&utm_source=google&keyplay=MDA&utm_campaign=AlwaysOn-GLOBAL-CT-Whitepaper-Forrester-Thought-Leadership-Paper&cid=701Hr0000029lOSIAY&xvar=geo_amer&utm_term=data%20mesh%20platform&gad_source=1&gad_campaignid=21109114695&gbraid=0AAAAACcmMQE_XuOlRvqHz1IxERiyXNomj&gclid=Cj0KCQiAo4TKBhDRARIsAGW29beKvfKOhQbJA0taz8Etrg_kj4c-mPwo8H-P0haVqwDyO-EJwFB_gisaAlXPEALw_wcB

Arquitetura medallion: https://www.databricks.com/br/glossary/medallion-architecture

Data Cube: https://datacube.com.br/

What Is a Data Cube? An In-Depth Exploration: https://www.datacamp.com/tutorial/data-cube

DataFlow: https://cloud.google.com/products/dataflow