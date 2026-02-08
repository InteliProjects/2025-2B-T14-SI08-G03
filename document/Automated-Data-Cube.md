# Data Cube (Sprinnt 3)

# Table of Contents
[1. Overview of the Artifact](#1-overview-of-the-artifact)  

[2. Renewing Pipeline](#2-renewing-pipeline)
- [2.1 Last Version of Pipeline](#21-last-version-of-the-pipeline)
- [2.2 New Version of Pipeline](#22-new-version-of-the-pipeline)
- [2.3.  Bronze Layer — Raw Data (OCR Outputs)](#23-bronze-layer--raw-data-ocr-outputs)
- [2.4. Data Extraction (Bronze Layer)](#24-data-extraction-bronze-layer)
- [2.5. Data Transformation and Enrichment (Silver Layer)](#25-data-transformation-and-enrichment-silver-layer)
    - [2.5.1.  First LLM Extraction Pass](#251-first-llm-extraction-pass)
    - [2.5.2. Missing-Value Analysis (Statistical Diagnostics)](#252-missing-value-analysis-statistical-diagnostics)
    - [2.5.3. Intelligent Field Removal](#253-intelligent-field-removal)
    - [2.5.4. Second LLM Pass – Missing-Value Recovery](#254-second-llm-pass--missing-value-recovery)
- [2.6.  Structuring and Loading (Gold Layer)](#26-structuring-and-loading-gold-layer)
- [2.7. Current Limitation and next steps   ](#27-current-limitations-and-next-steps)

[3. Dimensional Modeling](#3-dimensional-modeling)  
- [3.1 Modeling Goals](#31-modeling-goals)
- [3.2 Business Questions](#32-business-questions)
- [3.3 Star Schema Design](#33-star-schema-design)

[4. Implementation in ClickHouse](#4-implementation-in-clickhouse)
- [4.1 View Architecture and JSON Ingestion Source](#41-view-architecture-and-json-ingestion-source)
- [4.2 JSON Parsing Strategy and CAST Logic](#42-json-parsing-strategy-and-cast-logic)
- [4.3 Execution and Validation of Views in ClickHouse](#43-execution-and-validation-of-views-in-clickhouse)

[5. References](#5-references)

## 1. Overview of the Artifact
&emsp; The data cube artifact is part of the Smart Data Warehouse project for an accounting and financial consulting company in São Paulo. Its objective is to design a dimensional model, using either a star schema or a snowflake approach, and to implement this model as ClickHouse views based exclusively on the raw JSON ingestion table. The intention is to provide a data cube that enables multidimensional analysis for the dataApp. It supports compliance and financial analysis, allowing questions such as how many documents will expire in the next 30 days for each client, sector, or region.

&emsp; The artifact requires the definition of a fact table with a clear grain, meaningful metrics, and well-structured keys, as well as the creation of all necessary dimension tables with complete attribute sets and appropriate key relationships to the fact table. The model must be fully implemented in ClickHouse as views, including correct JSON extraction and casting of all data types to ensure consistency and analytical usability. It also includes documentation of the modeling decisions, the JSON parsing strategy, and the execution and validation of the views. A visualization of the designed star schema is provided to represent the structure of the data cube. The following content is structured into two main parts, covering both the dimensional model and the technical implementation in ClickHouse.

## 2. Renewing Pipeline

### 2.1. Last Version of the Pipeline

&emsp;The last version of the SKZ Oberle data pipeline introduces a major evolution from the initial implementation, incorporating data-quality mechanisms and a robust two-pass LLM-based reconstruction workflow. This version preserves all principles of traceability, modularity, and auditability present in Version 1, while significantly improving the pipeline’s ability to enrich and complete unstructured datasets extracted from differents documents.

&emsp;This enhancement was driven by the need to address issues with incomplete, inconsistent, or sparse data commonly found across tax, fiscal, and registration documents. The new pipeline provides an automated, intelligent, and highly auditable missing-value recovery process, resulting in more reliable and analytically useful datasets.

### 2.2. Medallion Architecture

&emsp;The pipeline continues to follow the Medallion Architecture, structured into Bronze, Silver, and Gold layers. However, this version introduces new intermediate steps focused on missing-value detection, statistical validation, and recovery through a second LLM pass.

<div align="center">
<sub>Figure 1 - UML Diagram – Sprint 2 Version 1</sub>
<img src="../assets/Image/Sprint 3/UMLshort.png" width="100%" >
<sup>Source: Material produced by the authors (2025).</sup>
</div>

<div align="center">
<sub>Figure 2 - ML Diagram – Sprint 3 Version</sub>
<img src="../assets/Image/Sprint 3/UMLshort1911.png" width="100%" >
<sup>Source: Material produced by the authors (2025).</sup>
</div>

### 2.3. Bronze Layer — Raw Data (OCR Outputs)

&emsp;The Bronze Layer continues to store raw text extracted from PDFs using OCR. These text files now serve a dual purpose:

1. Input for the first LLM extraction pass

2. Source material for the second LLM pass, which attempts to recover missing values based on the complete textual context

&emsp;This design ensures full transparency and auditability, preserving document fidelity while enabling deeper semantic reconstruction.

### 2.4. Data Extraction (Bronze Layer)

&emsp;Data extraction remains directly integrated with MinIO using optimized download functions to avoid redundant fetching. PDFs are grouped by document type and stored locally to support reproducibility between executions.

&emsp;OCR is performed using pdf2image + Tesseract, generating high-resolution text extractions from both scanned and native PDFs. The outputs form the foundation for all downstream LLM processing.

### 2.5. Data Transformation and Enrichment (Silver Layer)

### 2.5.1. First LLM Extraction Pass

&emsp;In the first transformation stage, each OCR-generated text file is processed using a local LLM (Ollama).
The model extracts structured information according to predefined schemas and rules (e.g., ISO dates, numeric normalization, CNPJ formatting).

&emsp;The result is a standardized JSON file representing the initial document schema.

### 2.5.2. Missing-Value Analysis (Statistical Diagnostics)

&emsp;Once the initial JSON outputs are generated, the pipeline performs a full diagnostic of missing values:

- Counts missing entries per field

- Calculates percentages across all records

- Identifies high-risk fields with low completeness

- Produces a per-document-type quality report

&emsp;This stage introduces data-quality governance and transparency into the process.

### 2.5.3. Intelligent Field Removal

&emsp;Fields exceeding a defined missing-value threshold (default: 70%) are automatically flagged and removed from the schema.
This prevents highly sparse or unreliable fields from polluting the analytical datasets stored in the Data Warehouse.

&emsp;The threshold is configurable depending on business requirements.

### 2.5.4. Second LLM Pass – Missing-Value Recovery

&emsp;This is the core innovation of Pipeline V2.

&emsp;A second LLM pass attempts to recover missing fields by revisiting the complete original document text, extracting:

- Addresses

- Dates

- Numerical identifiers

- Contact data

- Contractual details

- Registration metadata

&emsp;Recovered values are validated, reintegrated into the JSON structure, and logged for auditability.

&emsp;Success metrics such as recovery rate and final completeness percentage are also computed.

### 2.6. Structuring and Loading (Gold Layer)

&emsp;The completed JSONs are converted into Parquet format and ingested into ClickHouse.
Schemas now reflect only reliable fields and incorporate all recovered values, dramatically improving downstream analytics.

&emsp;ClickHouse validations confirm:

- Row counts

- Field consistency

- Data-type integrity

- Schema accuracy post-transformation


### 2.7. Current Limitations and Next Steps

&emsp;The new version of the pipeline introduced major improvements in intelligent handling of missing values, but there are still important areas that require enhancement in the next iterations of the project. One of the main challenges is the “Bank Statement” document type, which performed poorly during processing. This is primarily due to the fact that Brazilian banks do not follow a standardized format, resulting in multiple layouts, varying column structures, different terminology, and inconsistent levels of detail across institutions.

&emsp;Because of this heterogeneity, the current architecture cannot support a single, unified extraction pipeline for all bank statements. A feasible next step is to develop bank-specific extraction strategies or implement an automatic layout detection mechanism capable of identifying the issuing bank and selecting the appropriate parsing logic dynamically.

&emsp;Another improvement opportunity lies in the language model used during the extraction and missing-value recovery stages. Although the current LLM successfully reconstructs a significant amount of incomplete fields, it still faces limitations when dealing with highly fragmented text, ambiguous information, or poorly structured documents.

&emsp;To address these limitations, future versions of the pipeline should consider adopting a more powerful LLM—whether through optimized local deployment or cloud-based inference—allowing for higher semantic accuracy, better consistency, and a reduction in unrecovered values. Strengthening the LLM component will be an essential step toward increasing the overall robustness and reliability of the pipeline.

## 3. Dimensional Modeling
### 3.1 Modeling Goals
&emsp; The dimensional model must follow a defined structure. In our project, there are two possible modeling approaches to choose from. The Snowflake Schema and the Star Schema share certain similarities, but each of them also has specific advantages and disadvantages (KIMBALL, 2013). Both modeling techniques allow multidimensional analysis, but the star schema offers advantages for the objectives of this project. It provides simpler and more intuitive query patterns, which benefits analytical workloads and reduces complexity for the dataApp and its users (STARSCHEMA, 2024). Since ClickHouse is optimized for large fact tables and efficient columnar aggregation, the star schema supports faster response times and high performance in scenarios with frequent grouping and filtering across multiple dimensions (CLICKHOUSE, 2025). The structure also improves usability for non-technical users because relationships between fact and dimension tables are easier to understand, maintain, and visualize. While snowflake schemas can offer higher normalization, this level of abstraction is not necessary for the problem space, which prioritizes analytical speed and clear navigation paths across intelligence domains, including compliance, tax, financial indicators, document lifecycle, sector classification, and geographic segmentation (INMON, 2005). For these reasons, the star schema was selected as the most effective modeling strategy for the data cube.

### 3.2 Business Questions
&emsp; The data cube is designed to answer a broad range of compliance, tax, and financial questions within the accounting and financial consulting domain (AGRAWAL, 1997). Examples of relevant analytical needs include identifying documents that are close to expiration, such as certificates or contracts, and determining how many of these will expire within a specific period, for instance within the next 30 days. Additional questions may address the geographical distribution of clients in order to analyze regions, states, or cities with a higher concentration of expiring obligations or financial activities. The cube also supports questions related to tax and financial performance, including declared taxes, fiscal invoice totals, bank transaction amounts, and other monetary indicators (CHAUDHURI, 1997). Furthermore, it enables assessments of compliance risk, operational status, and historical financial behavior to help advisors better understand the needs of their clients. These examples do not represent a complete list. Many other relevant business questions can be addressed through the data cube, depending on evolving regulatory requirements, client demands, and analytical goals.

### 3.3 Star Schema Design
&emsp; One of our star schemas is structured around the fact table "Compliance Snapshot", which records compliance information for documents associated with a company at a specific point in time (KIMBALL, 2013). Each entry represents a single combination of a date, a company and a specific document. This data is forming a clear and consistent analytical unit. The table stores the several foreign keys, which will form the primary keys in the different tables of dimensions. We have a foreign key of time, realized as a special layout of the expiring date. With this foreign key you can enter the dimension of time, where you can filter for further criteria. In this case it would be possible to filter for a specific year for example (CERNCOURSE, 2018). The next foreign key in this example of our fact table is the Company ID. This key is also the primary key in the company dimension. With for example the CNPJ, the name or the state of the company you have more information about the clients here, for which you can filter. The last foreign key in our example of our fact table is the Document ID. With this ID you can enter the document dimension, where you can filter about the type of document for example. Alongside these keys, the table contains the essential compliance metrics used for analysis. In this case the metrics can analyse the remaining days of validity for every document, for the date of ending validity and the status of compliance. In this fact table the main purpose is to check whether the document is valid, close to expiration, or already non-compliant. This approach aligns with established principles for capturing and querying multidimensional data structures (STOREDIM, 2001). This form of data warehousing supports monitoring of regulatory risks and allows early identification of documents that require attention.

&emsp; The dimensions of our data cube are already barely explained, but after the purpose of our star schema is clear and the structure of the fact table is explained, the dimensions can be clarified more in detail.

#### Dimension of Time
&emsp; The dimension of Time provides the temporal perspective used for monitoring, reporting, and trend evaluation (OLAPGUIDE, 1998). It includes the primary key of Time, the complete calendar date, the day of the week, and a Month plus Year label. The primary key in this case is created out of the expiring dates of the documents. With our criteria we can aggregate for example on a monthly level, and ensure comparison on a seasonal level. These attributes enable analysis of compliance development across different time periods, making it possible to observe daily document status, identify monthly trends, and evaluate quarterly compliance behavior.

&emsp;Additional temporal attributes such as quarter, fiscal period, or holiday indicators are available in the raw JSON ingestion layer. However, these attributes were intentionally excluded from this version of the data cube to keep the analytical scope focused on document compliance timelines and to preserve a simpler and more interpretable dimensional structure.


#### Dimension of Document
&emsp; The dimension of Document offers the descriptive context required to analyze the documents involved in the compliance process. It uses the primary key of the Document ID, which is essentially a running number for each incoming document. Alongside this, the table includes attributes such as the document type, which classifies documents into groups like certificates, licenses, or official registrations. The issuing authority adds additional detail by indicating the institution responsible for the creation of the document. This information helps for example to distinguish regulatory obligations, identify which authorities impose specific requirements, and perform analytical breakdowns by document categories or issuing bodies (KIMBALL, 2013).

&emsp;Additional document-related attributes, including monetary values, issuing city, document reference numbers, and extended categorical classifications, are present in the raw JSON data. These attributes were deliberately not included in this iteration of the data cube to limit dimensional complexity and maintain the primary analytical focus on compliance status and document lifecycle.


#### Dimension of Company
&emsp; The dimension of Company provides the business context necessary to understand compliance at the client level. It contains the primary key of Company, the CNPJ identifier used for official registration in Brazil, the name of the company, and the code of state that specifies the company’s regional location. These attributes support comparisons across states, segmentation by client characteristics, and alignment with local regulatory frameworks (DWHFOUNDATION, 2009). By offering this descriptive detail, the dimension enables meaningful analysis across different companies and geographic areas.

&emsp;Other company attributes such as economic sector, company size, address details, and operational classification are available in the source JSON data. These attributes were excluded from the current dimensional model as a conscious scope decision, prioritizing compliance-oriented analysis while leaving room for future dimensional expansion.


<div align="center">
<sub>Figure 3 - Star Schema - Client Information</sub>
<img src="../assets/Image/Sprint 3/Star-Schema.png" width="100%" >
<sup>Source: Material produced by the authors (2025).</sup>
</div>

&emsp; All dimensions are linked to the fact table through surrogate keys, forming a simple, clean, and high-performance star structure. This arrangement enables fast filtering, grouping, and aggregation while keeping the fact table compact and focused on the measures and indicators that drive compliance analysis (KNUDSENLECTURE, 2019). The structure supports a wide range of analytical queries, whether the goal is to identify upcoming expirations, observe compliance status across time periods, compare document categories, or evaluate company-level compliance behavior across different regions.

## 4. Implementation in ClickHouse
&emsp; This section describes how the dimensional model presented in Section 3 is technically implemented in ClickHouse. All fact and dimension structures are materialized as SQL views, built directly on top of the raw JSON ingestion table produced by the data pipeline. This approach ensures full reproducibility, auditability, and transparency, as all transformations are explicitly defined using ClickHouse SQL and versioned in the repository.

&emsp;  Although Python is used upstream in the pipeline for OCR and LLM-based extraction, no Python-based parsing or transformation logic is applied at the data cube level. All JSON parsing, data typing, and business logic required for analytical use are executed inside ClickHouse using native SQL functions.

### 4.1 View Architecture and JSON Ingestion Source
&emsp;The data cube consumes a single ingestion source table that stores one JSON record per processed document. This table represents the lowest level of structured persistence after the pipeline and acts as the immutable source for all analytical views.

**Raw ingestion table**
- Purpose: store extracted document data in JSON format

- Grain: one row per document

- Core columns:

    - `ingestion_timestamp (DateTime)`: ingestion moment

    - `document_label (String)`: document type (e.g., certificate, registration)

    - `json_payload (String)`: full structured JSON extracted from the document

On top of this table, the dimensional model is implemented using a star schema composed exclusively of views, organized as follows:

- Dimension views

    - `vw_dim_time`

    - `vw_dim_company`

    - `vw_dim_document`

- Fact view

    - `vw_fact_compliance_snapshot`

- The grain of the fact view is defined as:

**one record per (company, document, reference_date)**

&emsp; Where reference_date is derived from the document expiration or validity date when available, or from the ingestion timestamp as a fallback.  All views are created using SQL scripts stored in the repository, ensuring that the entire data cube can be recreated from scratch without manual intervention.

### 4.2 JSON Parsing Strategy and CAST Logic
&emsp; JSON parsing and type standardization are performed entirely inside ClickHouse using built-in functions. This design decision avoids opaque transformations in application code and guarantees that the analytical logic is fully inspectable and auditable.

### JSON extraction strategy

  Fields are extracted from json_payload using ClickHouse JSON functions:

- **Text fields:**
``JSONExtractString(json_payload, 'field_name')``

- **Numeric fields:**
``toFloat64OrNull(JSONExtractString(json_payload, 'field_name'))``

- **Integer fields:**
``toInt32OrNull(JSONExtractString(json_payload, 'field_name'))``

- **Date fields:**
``parseDateTimeBestEffortOrNull(JSONExtractString(json_payload, 'field_name'))``

  Because different document types expose different schemas, the parsing logic includes:

- ``coalesce()`` to unify equivalent fields across document types

- conditional parsing based on ``document_label``

- normalization of empty or malformed values using ``nullIf()`` and trimming

### CAST and business-rule standardization

  After extraction, explicit CAST rules are applied to ensure analytical consistency:

- Company identifiers (e.g., CNPJ): stored as `String`

- Dates: stored as `Date`

- Numeric measures: stored as `Int32` or ``Float64``

- Derived metrics:

    - `days_to_expire`: computed from expiration date

    - `document_status`: derived as valid, expiring, or expired based on business thresholds

 &emsp; This guarantees that all fact and dimension views expose stable and predictable schemas suitable for aggregation, filtering, and downstream consumption by the dataApp.

### 4.3 Execution and Validation of Views in ClickHouse
&emsp;To ensure correctness and reproducibility, the implementation includes a minimal but systematic validation process executed directly in ClickHouse.

### Execution process

1. Run the SQL script responsible for view creation:

````sql/01_create_views.sql````

2. Verify view definitions using:

`SHOW CREATE VIEW vw_fact_compliance_snapshot`;

### Validation strategy

  The following validation checks are executed after deployment:

- Row count validation

     - Compare document counts between the raw ingestion table and the fact view, grouped by document type.

- Key integrity

    - Ensure surrogate keys for time, company, and document dimensions are not null.

- Type validation

    - Confirm correct parsing of date and numeric fields.

- Grain validation

    - Detect duplicates by checking uniqueness of (company, document, reference_date) combinations.

  These validation queries are stored in:

`sql/02_validation_queries.sql`

  Query outputs and screenshots serve as execution evidence, ensuring the data cube can be independently validated and reproduced by evaluators or future maintainers.

## 5. References
- AGRAWAL, Agrawal, Sanjay; Chaudhuri, Surajit. Data Warehousing and OLAP Technology. ACM SIGMOD Record, 1997. Available at: https://dl.acm.org/doi/10.1145/248603.248608 . Accessed on: 12 Nov. 2025.
- CERNCOURSE, CERN School of Computing. Introduction to Data Warehousing and OLAP. CERN Academic Lecture Notes, 2018. Available at: https://indico.cern.ch/. Accessed on: 12 Nov. 2025.
- CHAUDHURI, Chaudhuri, Surajit; Dayal, Umeshwar. An Overview of Data Warehousing and OLAP Technology. ACM SIGMOD Record, 1997. Available at: https://dl.acm.org/doi/10.1145/248603.248606 . Accessed on: 12 Nov. 2025.
- CLICKHOUSE, ClickHouse Inc. ClickHouse Documentation: Architecture and SQL Reference. ClickHouse Official Documentation, 2025. Available at: https://clickhouse.com/docs. Accessed on: 12 Nov. 2025.
- DWHFOUNDATION, Golfarelli, Matteo; Rizzi, Stefano. Data Warehouse Design: Modern Principles and Methodologies. McGraw-Hill, 2009. Available at: https://www.mheducation.com/. Accessed on: 12 Nov. 2025.
- INMON, Inmon, W. H. Building the Data Warehouse. John Wiley & Sons, 2005. Available at: https://www.wiley.com/en-us/Building+the+Data+Warehouse-p-9780764599446. Accessed on: 12 Nov. 2025.
- KIMBALL, Kimball, Ralph; Ross, Margy. The Data Warehouse Toolkit: The Definitive Guide to Dimensional Modeling. John Wiley & Sons, 2013. Available at: https://www.kimballgroup.com/books/the-data-warehouse-toolkit/. Accessed on: 12 Nov. 2025.
- KNUDSENLECTURE, Knudsen, Torben Bach. Introduction to Dimensional Modeling. University Lecture Slides, Aarhus University, 2019. Available at: https://pure.au.dk/portal. Accessed on: 12 Nov. 2025.
- OLAPGUIDE, Chaudhuri, Surajit; Dayal, Umeshwar. OLAP and Data Warehousing Concepts Overview. Hewlett-Packard Technical Lecture Notes, 1998. Available at: http://www.hpl.hp.com. Accessed on: 12 Nov. 2025.
- STARSCHEMA, Microsoft Corporation. Dimensional Modeling Concepts: Star Schema and Snowflake Schema. Microsoft Learn, 2024. Available at: https://learn.microsoft.com/en-us/analysis-services/. Accessed on: 12 Nov. 2025.
- STOREDIM, Pedersen, Torben; Jensen, Christian; Dyreson, Curtis. A Foundation for Capturing and Querying Complex Multidimensional Data. Information Systems Journal, 2001. Available at: https://www.sciencedirect.com/science/article/pii/S0306437900000230. Accessed on: 12 Nov. 2025.