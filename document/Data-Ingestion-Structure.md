# Data Ingestion (Sprint 2)

# Table of Contents 
[1. System Architecture](#1-system-architecture)  
- [1.1 Extract, Transform and Load](#11-extract-transform-and-load)
     - [1.1.1. Data Pipeline Diagram](#111-data-pipeline-diagram)
- [1.2 OLAP Database](#12-olap-database)
- [1.3 Needs](#13-needs)

[2. Unified Modeling Language](#2-unified-modeling-language)  
- [2.1 UML Components Diagram](#21-uml-components-diagram)

[3. Project Architecture](#3-project-architecture)
- [3.Medallion Architecture](#31-medallion-architecture)

[4. Data Extraction (Bronze Layer)](#4-data-extraction-bronze-layer)
- [4.1. Incremental Extraction and Integrity Controls](#41-incremental-extraction-and-integrity-controls)

[5. Data Transformation (Silver Layer)](#5-data-transformation-silver-layer)
- [5.1. Optical Character Recognition OCR](#51-optical-character-recognition-ocr)

- [5.2. Larger Language Model LLM](#52-large-language-model-llm-extraction)

- [5.3. Data Quality Validation and Consistency Rules](#53-data-quality-validation-and-consistency-rules)

 [6. Data Structuring and Loading Gold Layer ](#6-data-structuring-and-loading-gold-layer)

[7. Pipeline Orchestration](#7-pipeline-orchestration)

[8. Operational Guide](#8-operational-guide)
- [8.1. Setup Guide](#81-setup-guide)
- [8.2. How to Run](#82-how-to-run)
- [8.3. Troubleshooting playbook](#83-troubleshooting-playbook)
- [8.4. Perfrmance Tuning and Scalability Guide](#84-performance-tuning-and-scalability-guide)

 [9. Security Compliance and Governance](#9-security-compliance-and-governance)

 [10. Conclusion](#10-conclusion-and-future-outlook)

 [11. References](#11-references)




# 1. System Architecture
&emsp;This section presents the overall system architecture designed for the SKZ Oberle Big Data pipeline. The objective of this architecture is to support the ingestion, transformation, storage, and consumption of accounting, tax, and financial documents in a structured, scalable, and auditable manner.

&emsp;The architecture was designed to address key challenges identified in the company’s current data landscape, such as the fragmentation of information across multiple sources, the predominance of unstructured documents (PDFs and scanned files), and the lack of centralized analytical access. To overcome these limitations, the proposed solution integrates object storage, document processing, semantic extraction, and analytical storage into a unified data pipeline.

&emsp;This section introduces the main architectural components, the Extract–Transform–Load (ETL) flow, and the technologies adopted throughout the pipeline. The design follows modern data engineering principles, emphasizing modularity, traceability, and alignment with the Medallion Architecture, ensuring that data evolves consistently from raw ingestion to curated analytical assets.
## 1.1 Extract, Transform and Load
&emsp; The ETL process in our project takes data from MinIO and prepares it for ClickHouse. In this case MinIO represents our Bucket and Clickhouse is our Data warehouse [(KIMBALL, 2004)](#10-references). Each document type like a CCM, a CNDT, a CNPJ or many other can be uploaded as a PNG or PDF file. Since the OCR system only works with PNG images, all PDF files have to be converted into the PNG format first. The OCR then reads the images and extracts the text into text-files [(SMITH, 2007)](#10-references). These text files are then passed to the LLM system, which processes the text and creates JSON files with the needed and structured information. Finally, Python scripts load the structured JSON data into ClickHouse, where it is ready for queries and analysis. This ETL flow ensures that all document types follow the same processing steps and that all information is centralized and reliable.


### 1.1.1 Data Pipeline Diagram

&emsp; The diagram below represents the complete data pipeline developed for SKZ Oberle LTDA. It describes, in an integrated manner, all stages of data ingestion, transformation, storage, and visualization implemented in the project, ensuring traceability, scalability, and governance of the accounting, tax, and financial information processed by the system. For a better visualization of the diagram, please access this link to view the full version: https://miro.com/app/board/uXjVJu-00_Q=/

<div align="center">
<sub>Figure 1 - Data Pipeline Diagram</sub>
<img src="../assets/Image/Sprint 2/Diagrama.jpg" width="100%" >
<sup>Source: Material produced by the authors (2025).</sup>
</div>

&emsp;The process begins with the document ingestion stage, carried out directly from the MinIO repository, a storage service compatible with the S3 protocol. This bucket stores several document types, including CCM, CNDT, CNPJ, CRF, and NFTs, all in PDF format. The choice of MinIO is due to its ability to replicate cloud environments locally and securely, allowing total control over access while providing simple integration through standardized APIs. The file upload marks the start of the pipeline and triggers the automatic data processing sequence.

&emsp;After upload, the PDF document proceeds to the preprocessing stage, which comprises a series of operations responsible for converting unstructured files into readable, structured, and analysis-ready data.

### Preprocessing (Silver Layer)

&emsp;The first substage is the PDF-to-image conversion, performed using the pdf2image library, which converts each page of the document into an image in PNG format. This step is essential because many of SKZ Oberle’s documents are scanned files without embedded text layers, making direct text extraction impossible.

 &emsp; Next, each generated image is submitted to the Optical Character Recognition (OCR) process, executed by the Tesseract engine. This tool, integrated into Python through the pytesseract library, identifies and converts printed or digitized characters into editable text. The OCR result is a .txt file containing the extracted content page by page, preserving the original order and segmentation. This phase is fundamental as it bridges purely visual data and manipulable textual representations, enabling the use of advanced natural language processing techniques in subsequent stages.

  &emsp;Once the text is extracted, the system activates the semantic interpretation stage, powered by a Large Language Model (LLM) — in this case, Gemma 3. The model’s purpose is to understand the textual content and generate a structured representation in JSON format. Unlike rule-based approaches, the LLM interprets information contextually, identifying relevant elements such as CNPJ, dates, values, company names, and document categories, regardless of variations in layout across files. The result is a standardized JSON file with consistent and organized fields, eliminating the need to manually design regular expressions for each document type.

&emsp;  After data extraction and structuring by the language model, the process of normalization and storage begins. This phase is executed in Python with the help of the Pandas library, responsible for standardizing data types, removing redundancies, and handling inconsistencies prior to storage. Each produced JSON file is transformed into a dataset in Parquet format. This format was chosen due to its columnar nature, which reduces file size and significantly increases the efficiency of analytical queries. This step marks the end of the preprocessing stage and corresponds to the Silver Layer of the Medallion Architecture, ensuring that data is clean, normalized, and ready for analytical use.

### Storage and Curation (Gold Layer)

&emsp;Once prepared, the Parquet files are loaded into the analytical database ClickHouse, which serves as the project’s central repository. ClickHouse was selected for its high performance in OLAP (Online Analytical Processing) operations, native support for columnar formats, and horizontal scalability. Each processed document type is stored in a specific table, structured according to its corresponding schema and containing fields such as fiscal identifiers, addresses, monetary values, and issue dates. This repository represents the Gold Layer of the pipeline, where data is already curated, integrated, and available for querying.

### Visualization and Data Consumption
 &emsp; Subsequently, the pipeline connects to the visualization layer, implemented with Streamlit, a framework for building interactive data visualization applications. Streamlit queries the ClickHouse database directly through SQL and displays the results visually and dynamically, allowing users to access dashboards and performance indicators in real time. The integration between ClickHouse and Streamlit was designed to maintain analysis fluidity, with reduced latency and high responsiveness. This layer serves as the final interface of the system, responsible for translating the pipeline’s technical results into strategic business insights.


### End-to-End Integration

&emsp;  The complete flow, therefore, covers everything from the initial storage of documents in MinIO to the delivery of interactive dashboards based on processed and validated data. Each system component was selected to ensure interoperability, efficiency, and security. Tesseract, Gemma 3, and Pandas form the core of textual and semantic processing, while ClickHouse provides the analytical foundation and Streamlit ensures result accessibility.

&emsp;  This architecture follows the principles of the Medallion Architecture — Bronze, Silver, and Gold — ensuring full traceability across stages. The Bronze Layer retains the original PDF files; the Silver Layer contains the extracted and structured text; and the Gold Layer holds the analytical tables. This clear separation facilitates audits, reprocessing, and modular system evolution. In addition, the pipeline was developed with a modular design, allowing the isolated execution of each stage, enabling future integration with orchestrators such as Apache Airflow or Prefect.

 &emsp; In summary, the diagram represents a robust and scalable architecture that transforms unstructured financial documents into organized and visually accessible data. The integration of OCR, LLM, and OLAP technologies establishes the foundation for a modern and secure data ecosystem, ready to support analytical and AI-driven solutions within SKZ Oberle. This structure marks the beginning of a data-centered digital transformation, promoting governance, operational efficiency, and long-term analytical capability.

## 1.2 OLAP Database
&emsp; Our OLAP database is ClickHouse, which is used to store and analyze large amounts of structured data very quickly. In this project, ClickHouse holds the cleaned and structured information extracted from the original documents. Each JSON record created by the LLM is loaded into the database, where it is stored in a tabular format. This structure allows fast aggregation and filtering, so we can easily perform advanced queries and generate reports. Using an OLAP database like ClickHouse helps us to analyze data from different document types together and to get useful insights for business or compliance tasks[(CHAUDHURI, 1997)](#10-references).

## 1.3 Needs
&emsp; The main goal of this system is to create a stable and automated data pipeline that can process many different document types in the same way. It must convert all PDFs to PNGs, extract text with OCR, use the LLM to transform the text into structured JSON, and then load this data into ClickHouse. The process should be easy to maintain, have clear logs for each step, and store results in a consistent structure. The system should also make it possible to reprocess files when needed, and handle errors without losing information. This ensures that the data is always clean, traceable, and ready for analysis in the Data Warehouse [(INMON, 2005)](#10-references).

# 2. Unified Modeling Language

&emsp; Unified Modeling Language, short UML, is a common way to describe and design systems in software development. This language is the standard in visualizing the workflow of a system [(OMG, 2017)](#10-references). In the UML area there are different types of diagrams such as the class, components or sequence diagram. All different types of this language model show a certain way of how the data processed. Even if all diagrams have their own regularities to visualize the system, the main point is to show how the flow in an understandable way. UML is often used in software design to show how data moves and how components interact before coding begins. It helps developers and teams understand the structure, behavior, and flow of information in a project [(BOOCH, 2005)](#10-references). With UML, complex systems can be explained more clearly before they are built.

## 2.1 UML Components Diagram
&emsp; A UML Component Diagram focuses on the parts of the system and how they connect to each other. It gives a high-level overview of what the system does and how its modules communicate [(FOWLER, 2002)](#10-references). The following diagram shows the pipeline from the bucket, through OCR and the different data lake stages, into the warehouse.

&emsp; In our project, the UML component diagram represents the data flow for each document type from the Bucket to the Data Warehouse. Every document type follows the same path. Both PDF and PNG versions of the documents are stored in the Bucket. To enter our process the documents are taken out of MinIO, which represents our Bucket. The main step in our process is to extract the information out of the documents. This information has to be readable for the used software. An OCR system can create text-files out of the information in the documents. Since Tesseract OCR, the system we use, only works with PNGs, the PDFs have to be converted into PNG images first. After the conversion, the PNG files go through the OCR process. All text is extracted and saved in text-files now. These files are then processed by our LLM, which creates structured JSON files containing the information we need. Using Python, the data out of the JSON files is transferred into ClickHouse, our Data Warehouse. 

So regarding the diagram, it is divided into three main sections: Bucket, Data Lake, and Data Warehouse. 
- In the Bucket, all input files are stored. The files can be PDFs or PNGs. PDFs are always converted into PNGs.  
- The Data Lake is divided into two parts: *Centralized Data* and *Structured Data*. Here, the OCR extracts text to text-files, and the LLM transforms this text into structured JSON.  
- Finally, the Data Warehouse receives this structured data via Python scripts. This data is then ready for advanced analysis and visualization.  

<div align="center">
<sub>Figure 2 - UML Component Diagram</sub>
<img src="../assets/Image/Sprint 2/UML0711.png" width="100%" >
<sup>Source: Material produced by the authors (2025).</sup>
</div>

&emsp; During the process the data can be sorted into different layers. First, when the data is still unprocessed in the Bucket, the data is classified in Bronze-Data. The Bronze layer is the first layer of our system. When the process starts and the documents are taken out of the Bucket, the data is defined in Silver-Data. Just when our process line comes to an end in the database the data is defined as Gold-Layer [(INTERWORKS, 2024)](#10-references). 

# 3. Project Architecture
&emsp; The present document describes in detail the data ingestion and transformation process developed for SKZ Oberle LTDA, within the scope of the company’s Big Data modernization initiative. The project aimed to establish a robust, traceable, and scalable data infrastructure to centralize accounting, tax, and financial information that was previously scattered across various systems, including ERP platforms, SQL databases, spreadsheets, and scanned PDF documents.

&emsp; The implementation of this data pipeline represents a crucial step toward SKZ Oberle’s digital transformation. It not only consolidates corporate information but also creates a foundation for the future integration of artificial intelligence systems, such as a natural language–based financial assistant capable of interpreting and analyzing internal data in real time.



## 3.1. Medallion Architecture
&emsp; The data solution was designed following the Medallion Architecture, a layered approach that ensures data is processed in well-defined and auditable stages. The architecture is composed of three main layers — Bronze, Silver, and Gold — each serving a specific role in the data lifecycle.

### Layers Overview

- **Bronze Layer (Raw Data):**
The Bronze Layer is responsible for storing raw data exactly as received from the sources. In this project, it contains the original PDF files extracted directly from MinIO, an S3-compatible object storage platform. The choice of MinIO was driven by its high compatibility with cloud-based storage protocols, its ease of deployment in local environments, and its capability to handle large volumes of unstructured documents securely.

- **Silver Layer (Processed Data):**
The Silver Layer represents the transformation stage. It is at this level that data undergoes extensive processing, including Optical Character Recognition (OCR) to convert image-based documents into readable text, and the application of a Large Language Model (LLM) to interpret and structure the textual content into a standardized JSON format. This layer ensures that all relevant information contained in the documents — such as company identifiers, contract details, and registration data — is extracted accurately and structured consistently.

- **Gold Layer (Curated Data):**
Finally, the Gold Layer consolidates the refined and validated data into optimized analytical storage. At this stage, all structured information is converted into Parquet format and migrated to ClickHouse, which serves as the project’s central Data Warehouse. This architecture was selected because it promotes data lineage, scalability, and high analytical performance, enabling the company to manage its corporate data efficiently and transparently.


# 4. Data Extraction (Bronze Layer)

&emsp; The first stage of the pipeline focuses on data extraction, carried out directly from the MinIO Object Storage. The process is fully automated through the Python function download_from_minio(), which establishes a connection using secure credentials and retrieves documents from the directory “SKZ Oberle – Amostra DOCS”. The system is capable of identifying existing files and skipping redundant downloads, thereby optimizing performance and ensuring idempotence.

&emsp; This extraction process constitutes the Bronze Layer of the pipeline, maintaining the data in its original form to preserve integrity and traceability. Each downloaded document is stored locally in a predefined directory structure that separates the files by type — for example, CCM, CND, or Contract — to facilitate subsequent processing.

&emsp;The use of MinIO as the primary storage solution was a deliberate decision. It allowed the implementation team to replicate the behavior of cloud-based storage systems within a local infrastructure, ensuring full compatibility with standard APIs (such as Amazon S3) while maintaining complete control over data security and network access.


## 4.1. Incremental Extraction and Integrity Controls

&emsp;The data extraction layer was designed to support incremental ingestion of documents stored in MinIO, ensuring efficiency, idempotence, and traceability. The current implementation adopts a file-based incremental strategy, in which documents already downloaded in previous executions are identified locally and skipped in subsequent runs. This mechanism prevents redundant downloads, reduces unnecessary network usage, and guarantees that only new documents are processed during each pipeline execution.

&emsp; Reprocessing occurs explicitly when the local storage is cleaned or when the pipeline is intentionally re-executed from the Bronze Layer, preserving full control over data regeneration. This design aligns with the Medallion Architecture principles, where the Bronze Layer acts as a stable and reproducible source of raw data.

### Current Integrity and Reliability Controls

 &emsp;Connection handling with MinIO includes robust error management mechanisms. The extraction process incorporates retry logic with exponential backoff, ensuring resilience against transient network failures or temporary service unavailability. All download attempts, failures, and retries are logged, enabling full auditability and operational diagnostics.

 &emsp; At its current stage, the pipeline guarantees logical idempotence (skipping existing files), but does not yet implement cryptographic or metadata-based integrity validation. This limitation is explicitly recognized and documented to ensure transparency regarding the current maturity of the extraction layer.

### Planned Enhancements for Incremental and Secure Extraction

 &emsp; To further strengthen extraction efficiency, data integrity, and scalability, the following improvements are defined as planned enhancements for upcoming iterations of the pipeline:

- **Parallel and asynchronous downloads:**  The extraction layer can be extended to support concurrent downloads using threading or asyncio, allowing multiple documents to be fetched simultaneously. This enhancement would significantly reduce extraction time when handling large volumes of documents.

- **Checksum-based integrity verification:** The introduction of checksum generation (e.g., MD5 or SHA-256) at download time would enable file integrity validation by comparing source and destination hashes. This mechanism ensures that files are not corrupted during transfer and supports safe reprocessing decisions.

- **Metadata capture during ingestion:** Additional metadata such as file size, last modification timestamp, and checksum values can be extracted and persisted alongside each document. This metadata would improve auditability, support integrity validation, and enable more advanced incremental strategies.

- **Timestamp-based incremental updates:** Beyond file existence checks, future versions of the pipeline may support incremental ingestion based on file modification timestamps ``(last_modified)``. This approach allows automatic reprocessing of documents that were updated at the source, even if they already exist locally.

&emsp; Together, these enhancements would elevate the extraction layer from basic file-level incrementality to a metadata-driven and integrity-aware ingestion mechanism, aligning the pipeline with enterprise-grade data engineering best practices.

 &emsp;By explicitly documenting both the current implementation and the planned improvements, this section ensures clarity regarding the pipeline’s capabilities, limitations, and evolution roadmap, reinforcing transparency, auditability, and technical rigor.

# 5. Data Transformation (Silver Layer)

&emsp;The transformation process, corresponding to the Silver Layer, is divided into two critical sub-stages: OCR and LLM. Together, these technologies enable the conversion of unstructured image-based documents into structured digital records.

## 5.1. Optical Character Recognition (OCR)

&emsp; The OCR process was implemented using the pdf2image and pytesseract libraries. The first library converts each page of a PDF file into a high-resolution image (300 DPI), while the second extracts textual information from the image using the Tesseract engine. This step was essential because the majority of SKZ Oberle’s documents were scanned images without embedded text, making them inaccessible for conventional parsing or keyword-based search.

&emsp; During processing, each PDF is decomposed into individual pages, and the OCR system reads every page sequentially. The recognized text is stored in plain text format, with clear separation markers between pages for future reference. The extracted text is then saved as .txt files in the folder structure “pipeline_data/02_ocr_txt”.

&emsp; The OCR output serves as the basis for all subsequent steps. It effectively bridges the gap between analog and digital data, ensuring that even legacy paper-based documents can be processed and analyzed automatically.

&emsp; The quality of the OCR results was continuously monitored through validation checks comparing text density, document length, and character recognition accuracy. When needed, additional post-processing routines were applied to remove noise or correct minor errors resulting from low-quality scans. Future improvements may include the implementation of a correction model or a post-OCR linguistic validator to refine the text output.

&emsp; In parallel, an alternative text extraction method was tested using the PyPDF2 library. Unlike the OCR-based pipeline, this approach directly processes native, text-embedded PDFs without converting them into images first. This significantly reduces processing time and resource usage, resulting in a lighter and more efficient workflow. Each page’s textual content is extracted sequentially through the PyPDF2 reader, then stored in plain text format following the same folder structure as the OCR outputs.

&emsp; By combining both extraction strategies—OCR for scanned documents and PyPDF2 for digital-native PDFs—the pipeline becomes more flexible and capable of handling diverse document formats. Our goal for the next sprint will be to evaluate both approaches in practice and determine which one provides the best balance between performance, accuracy, and maintainability for the remainder of the project.


## 5.2. Large Language Model (LLM) Extraction

&emsp; Once the text is available, the next phase involves semantic data extraction using a Large Language Model (LLM). For this project, the team implemented a local instance through the Ollama API, using the model gemma3n:latest. The model was selected for its high precision in structured data generation and its ability to operate within the local SKZ environment, ensuring data confidentiality.

 &emsp;  The extraction process is managed by the function run_llm_extraction(), which iterates through all text files produced during the OCR phase. For each document, a customized prompt is generated by the function create_extraction_prompt(). The prompt provides the LLM with context about the document type, a description of the expected fields, and explicit instructions on formatting the output as a clean JSON object. The prompt also defines strict data rules — for example, date fields must use the ISO format “YYYY-MM-DD”, CNPJs must follow the pattern “00.000.000/0000-00”, and numeric fields must exclude currency symbols.

 &emsp;  This prompt engineering approach ensures that the model’s output is deterministic and reproducible. Each response received from the LLM is parsed using the extract_json_from_response() method, which validates and cleans the response to ensure a valid JSON structure. In cases where the LLM produces malformed or ambiguous responses, the system automatically logs the output in a debug folder for later review.

 &emsp;  The adoption of the LLM was a strategic decision. Traditional rule-based parsing would require the manual creation of extraction patterns for each type of document, an impractical approach given the variability of layouts and structures. The LLM, however, interprets text semantically, understanding the relationships between words, labels, and numerical data. This capability dramatically reduces human effort while increasing extraction accuracy across diverse document types.

## 5.3. Data Quality, Validation, and Consistency Rules
 &emsp; Ensuring data quality is a critical requirement for transforming unstructured financial documents into reliable analytical assets. In the SKZ Oberle pipeline, data quality controls are applied during the Silver Layer processing, after text extraction (OCR or PyPDF2) and during the semantic structuring performed by the Large Language Model (LLM).

 &emsp; The current implementation focuses on syntactic validation, minimum completeness guarantees, and standardization rules, while more advanced quality dimensions are documented as part of the pipeline’s evolution roadmap.


**Implemented Validation Rules**

 The table below summarizes the validation mechanisms currently applied during the transformation stage.

| Validation Rule                                       | Where It Occurs                                   | Action on Failure                           |
| ----------------------------------------------------- | ------------------------------------------------- | ------------------------------------------- |
| Minimum text density (≥ 50 characters)                | After OCR / PyPDF2 extraction                     | Document is discarded or flagged for review |
| Valid JSON structure                                  | LLM response parsing                              | Response is rejected and logged             |
| Minimum number of valid fields (≥ 3)                  | Post-LLM validation (`validate_extracted_data()`) | Record is excluded from Parquet generation  |
| Removal of null, `"null"` or `"none"` values          | Field cleaning stage                              | Field is cleaned or removed                 |
| Whitespace normalization                              | Field cleaning stage                              | Value is standardized                       |
| Date format standardization (ISO 8601 – `YYYY-MM-DD`) | LLM prompt + post-processing                      | Value is normalized or rejected             |
| CNPJ format enforcement                               | LLM prompt + validation rules                     | Invalid records are flagged                 |

  &emsp; These rules ensure that only minimally complete, syntactically valid, and standardized records progress from the Silver Layer to the Gold Layer, preserving analytical reliability and preventing malformed data from entering the OLAP database.

### Current Limitations and Identified Gaps

 &emsp;  While the existing validation layer ensures baseline data quality, some important dimensions are not yet implemented and are explicitly recognized as limitations of the current version of the pipeline:

- **Duplicate detection:**
The pipeline does not currently perform deduplication across documents or within the same ingestion batch. Identical or near-identical records may therefore coexist in the dataset.

- **Cross-field validation:**
Logical consistency between fields (e.g., issue date earlier than expiration date, monetary values within valid ranges, referential consistency between identifiers) is not yet enforced.

- **Data profiling and completeness scoring:**
The system does not compute completeness metrics or profiling statistics (such as percentage of missing fields per document type), limiting visibility into overall data quality.

- **Inconsistent field formats:**
Variations in formatting within the same field type (e.g., numeric representations, textual labels, date notations) may still occur, even after normalization.


### Planned Enhancements for Data Quality

  &emsp; To reach a higher level of data reliability and analytical robustness, the following enhancements are defined as future improvements to the transformation layer:

- **Duplicate and near-duplicate detection:**
Application of fuzzy matching techniques or hash-based comparison to identify repeated documents and duplicated entities across batches.

- **Advanced cross-field consistency rules:**
Validation logic enforcing temporal coherence, value ranges, and referential integrity between related attributes.

- **Statistical outlier detection:**
Identification of anomalous numeric values using statistical methods (e.g., z-score, IQR) to detect potential extraction or interpretation errors.

- **Data profiling and quality metrics:**
Generation of completeness, accuracy, and consistency scores per document type, enabling objective monitoring of transformation quality over time.

- **Field-level data lineage tracking:**
Association of each extracted field with its source document, extraction method (OCR or PyPDF2), and transformation step, improving auditability and explainability.

 &emsp; By clearly documenting both the current validation mechanisms and the planned evolution of data quality controls, the pipeline establishes a transparent and extensible framework for reliable document-driven analytics.

# 6. Data Structuring and Loading (Gold Layer)

 &emsp;After successful extraction, all JSON outputs generated by the LLM are consolidated and converted into Parquet format using PyArrow and Pandas. This conversion was chosen due to Parquet’s columnar structure, which significantly reduces storage size and enhances query performance. Each type of document corresponds to a separate Parquet dataset, simplifying maintenance and improving modularity.

  &emsp; The final and critical stage of the pipeline is loading the processed data into ClickHouse, the analytical database selected to host SKZ Oberle’s corporate Data Warehouse. ClickHouse was chosen for its exceptional OLAP (Online Analytical Processing) performance, native compatibility with Parquet files, and scalability for future data growth.

  &emsp; During migration, the system creates individual tables for each document schema and inserts the Parquet records directly into the database. Each table is designed according to the schema’s specific attributes, such as identification numbers, addresses, monetary values, and issue dates. Validation queries are executed post-ingestion to verify data integrity, ensuring that record counts, data types, and required fields match the expected results.


# 7. Pipeline Orchestration

&emsp;  The entire workflow is automated through the main function run_complete_pipeline(). This function executes all pipeline stages sequentially: downloading files from MinIO, converting them through OCR, structuring them via LLM, transforming them into Parquet files, and loading them into ClickHouse.

&emsp;  This orchestration ensures consistency, prevents redundant processing, and maintains a complete log of all actions performed. Each run of the pipeline is timestamped, and metrics such as the number of documents processed, the duration of each stage, and any errors encountered are recorded automatically.

 &emsp; The pipeline was designed with modularity in mind. Each function can be executed independently for testing or debugging purposes. In the future, this structure will allow for seamless integration with orchestration tools such as Apache Airflow or Prefect to enable scheduled executions and advanced dependency management.

 &emsp; The total runtime of the complete pipeline for a batch of 50 documents was approximately 1 hour and 45 minutes, with performance expected to scale linearly with data volume.

# 8. Operational Guide

 &emsp; This section provides the operational documentation required to configure, execute, and maintain the SKZ Oberle data pipeline. While previous sections describe the architectural and technical design decisions, the Operational Guide focuses on practical usage, ensuring that the system can be reliably deployed, executed, and debugged by technical teams.

 &emsp; The goal of this section is to make the pipeline reproducible, auditable, and maintainable, even by contributors who were not involved in its original development.



## 8.1 Setup Guide

 &emsp; This subsection describes the environment configuration required to run the pipeline locally or in a controlled infrastructure.

### Prerequisites

The following components must be installed and properly configured before executing the pipeline:

- Python 3.10 or higher (recommended)
- Docker (recommended for local MinIO and ClickHouse setup)
- Poppler (`poppler-utils`), required by the `pdf2image` library
- Tesseract OCR engine with Portuguese language pack (`por`)
- Access credentials for MinIO (endpoint, access key, secret key)
- ClickHouse connection parameters (host, port, user, password, database)

### Environment Variables

All sensitive credentials and configuration parameters are managed through environment variables.  
A `.env` file must be created at the root of the project directory and **must not be committed to version control**.

Required variables:

- `MINIO_ENDPOINT`
- `MINIO_ACCESS_KEY`
- `MINIO_SECRET_KEY`
- `MINIO_BUCKET`
- `CLICKHOUSE_HOST`
- `CLICKHOUSE_PORT`
- `CLICKHOUSE_USER`
- `CLICKHOUSE_PASSWORD`
- `CLICKHOUSE_DB`
- `OLLAMA_BASE_URL`
- `OLLAMA_MODEL=gemma3n:latest`

This configuration ensures separation between code and secrets, supporting secure execution and environment portability.

### Folder Structure

 &emsp; The pipeline relies on a predefined directory structure to ensure traceability and reproducibility.  
All directories are automatically created if they do not exist.

Expected structure:

- `pipeline_data/01_raw_pdfs/` — raw PDF files downloaded from MinIO (Bronze)
- `pipeline_data/01_raw_png/` — PNG images generated from PDFs
- `pipeline_data/02_ocr_txt/` — text files produced by OCR or PyPDF2
- `pipeline_data/03_llm_json/` — structured JSON outputs generated by the LLM
- `pipeline_data/04_parquet/` — normalized Parquet datasets (Silver/Gold boundary)
- `pipeline_logs/` — execution logs and error traces

This organization enforces data lineage across the Bronze, Silver, and Gold layers.



## 8.2 How to Run

 &emsp; This subsection explains how to execute the pipeline from end to end.

### Infrastructure Startup

 &emsp; When using Docker, MinIO and ClickHouse should be started before running the pipeline.  
A typical setup uses `docker-compose` to initialize both services locally.

Once running, verify connectivity:
- MinIO console accessible via browser
- ClickHouse responding to SQL queries

### Pipeline Execution

The pipeline is executed through the main orchestration function:

````
python main.py
````

## 8.3 Troubleshooting Playbook
 &emsp; This subsection provides a practical troubleshooting guide to support operational maintenance of the SKZ Oberle data pipeline. It maps common error scenarios to their most likely causes, recommended corrective actions, and the appropriate log sources to investigate. This playbook is intended to reduce downtime, improve incident response, and support auditability.

| Error Scenario                     | Probable Cause                                                     | Recommended Action                                                                 | Logs / Artifacts to Inspect               |
| ---------------------------------- | ------------------------------------------------------------------ | ---------------------------------------------------------------------------------- | ----------------------------------------- |
| MinIO connection failure           | Invalid credentials, endpoint unavailable, network issues          | Verify `.env` variables and MinIO service status                                   | `pipeline_logs/minio.log`                 |
| Files not downloaded               | Files already exist locally (incremental skip) or permission issue | Confirm incremental logic or clear local Bronze folder if reprocessing is required | Execution logs                            |
| PDF-to-PNG conversion error        | Missing Poppler dependency or corrupted PDF                        | Verify Poppler installation and file integrity                                     | `pipeline_logs/pdf_conversion.log`        |
| OCR output empty or too short      | Low-quality scans or incorrect language pack                       | Validate document quality and Tesseract language configuration                     | `pipeline_logs/ocr.log`, OCR `.txt` files |
| LLM JSON parsing error             | Malformed model response or prompt mismatch                        | Review prompt template and inspect raw LLM output                                  | `pipeline_logs/llm_debug/`                |
| Record discarded during validation | Insufficient valid fields or invalid formats                       | Review validation rules and extracted JSON fields                                  | Validation logs                           |
| ClickHouse insertion failure       | Schema mismatch, connectivity issues, batch size limits            | Verify table schema and connection parameters                                      | `pipeline_logs/clickhouse.log`            |
| Unexpected pipeline interruption   | Unhandled exception or resource exhaustion                         | Inspect global execution logs and system resources                                 | `pipeline_logs/run.log`                   |

   &emsp;All pipeline stages generate timestamped logs, enabling traceability across extraction, transformation, and loading phases. This structured logging strategy supports root-cause analysis and operational transparency.


## Pipeline API Reference
 &emsp; This subsection documents the main pipeline functions, providing a high-level API reference to facilitate maintenance, onboarding of new contributors, and reproducibility. The descriptions focus on functional behavior rather than internal implementation details.

### download_from_minio()

- Purpose: Downloads raw PDF and PNG documents from MinIO object storage into the Bronze Layer.

- Inputs: MinIO credentials, bucket name, target directory.

- Outputs: Local raw files stored under pipeline_data/01_raw_*.

- Exceptions: Connection errors, authentication failures.

- Side-effects: Creates local directories, writes raw documents to disk.

### convert_pdf_to_png()

- Purpose: Converts PDF pages into high-resolution PNG images (300 DPI).

- Inputs: PDF file paths.

- Outputs: PNG image files.

- Exceptions: Invalid PDF files, missing Poppler dependency.

- Side-effects: Generates intermediate image files.

### run_ocr_extraction()

- Purpose: Extracts text from PNG images using Tesseract OCR.

- Inputs: PNG images.

- Outputs: Plain text (.txt) files.

- Exceptions: OCR engine errors, unreadable images.

- Side-effects: Writes OCR output files to pipeline_data/02_ocr_txt.

### run_llm_extraction()

- Purpose: Performs semantic extraction using a Large Language Model to generate structured JSON.

- Inputs: OCR or PyPDF2 text files, prompt templates.

- Outputs: Structured JSON files.

- Exceptions: Invalid LLM responses, JSON parsing errors.

- Side-effects: Stores debug outputs for malformed responses.

### validate_extracted_data()

- Purpose: Applies data quality rules to ensure minimum completeness and format validity.

- Inputs: JSON records.

- Outputs: Validated records or rejection flags.

- Exceptions: Validation rule violations.

- Side-effects: Filters invalid records.

### convert_to_parquet()

- Purpose: Normalizes validated JSON records into Parquet datasets.

- Inputs: Validated structured data.

- Outputs: Parquet files.

- Exceptions: Schema inconsistencies.

- Side-effects: Writes columnar datasets to disk.

### load_into_clickhouse()

- Purpose: Loads Parquet datasets into ClickHouse OLAP tables.

- Inputs: Parquet files, database connection parameters.

- Outputs: Persisted analytical records.

- Exceptions: Database connectivity or schema errors.

- Side-effects: Inserts data into ClickHouse tables.

### run_complete_pipeline()

- Purpose: Orchestrates the full end-to-end pipeline execution.

- Inputs: Global configuration.

- Outputs: Fully processed and loaded datasets.

- Exceptions: Propagates stage-level exceptions.

- Side-effects: Executes all pipeline stages sequentially and generates logs.


## 8.4. Performance Tuning and Scalability Guide

&emsp;Pipeline performance is influenced by multiple technical and operational factors. Understanding these variables is essential for efficient execution and future scalability.

### Key Performance Factors

- **OCR resolution (DPI):**
Higher DPI improves text recognition accuracy but increases processing time and memory usage. The current configuration uses 300 DPI as a balance between quality and performance.

- **Document size and complexity:**
Large or multi-page documents significantly impact OCR and LLM processing time.

- **Batch size for database insertion:**
Larger batches improve throughput but may increase memory consumption and failure impact.

- **Retry logic and backoff strategy:**
Aggressive retries may increase execution time under unstable network conditions.

- **Sequential execution:**
Current execution is sequential, which simplifies traceability but limits throughput.

### Practical Optimization Recommendations

- Reduce DPI for documents with consistent print quality.

- Separate large documents into dedicated processing batches.

- Tune ClickHouse batch insertion sizes based on hardware constraints.

- Monitor OCR text density to identify low-quality scans early.

- Use incremental execution to avoid unnecessary reprocessing.

### Known Scalability Limitations

- Absence of parallel extraction and transformation.

- No distributed execution or worker-based scaling.

- LLM inference performed locally, constrained by available compute resources.

&emsp; Future scalability improvements include introducing parallelism, external orchestration, and resource-aware scheduling. These enhancements would allow the pipeline to handle significantly larger document volumes while maintaining reliability and traceability.

# 9. Security, Compliance, and Governance

  &emsp; The pipeline processes sensitive accounting and financial data, therefore security and governance were treated as essential operational requirements.

  &emsp; All credentials and sensitive parameters (MinIO, ClickHouse, LLM) are managed through environment variables defined in a local .env file, which is explicitly excluded from version control via .gitignore. This ensures that secrets are never committed to the repository and allows safe execution across different environments.

  &emsp; Intermediate data generated during pipeline execution (raw PDFs, OCR text files, JSON outputs, and Parquet datasets) is stored locally in controlled directories. Access to these folders is restricted to the execution environment, reducing the risk of unauthorized access to sensitive information.

  &emsp; The pipeline implements centralized logging for auditability and debugging. Execution logs are stored in the pipeline_logs/ directory and record extraction events, transformation steps, validation issues, database loading operations, and execution timestamps. This logging strategy enables full traceability of each document across the Bronze, Silver, and Gold layers.

  &emsp; Together, these mechanisms ensure secure handling of data, operational transparency, and alignment with governance and compliance best practices.

# 10. Conclusion and Future Outlook

 &emsp;This document presented the complete architectural, technical, and operational design of the SKZ Oberle Big Data pipeline, developed to address the challenges of processing and analyzing large volumes of unstructured accounting and financial documents. By integrating object storage, OCR technologies, Large Language Models, and an OLAP analytical database, the project established a robust and scalable data foundation aligned with modern data engineering practices.

&emsp;The adoption of the Medallion Architecture proved fundamental to ensuring data lineage, auditability, and governance across all stages of the pipeline. By clearly separating raw ingestion (Bronze), structured processing (Silver), and curated analytical storage (Gold), the solution enables controlled data evolution while preserving traceability and reprocessing capabilities.

&emsp;From a technical perspective, the combination of OCR and LLM-based semantic extraction significantly reduced manual effort and increased the system’s flexibility in handling heterogeneous document layouts. The use of ClickHouse as an OLAP engine enabled fast analytical queries and created the foundation for real-time dashboards and decision-support tools.

&emsp;Beyond its immediate operational benefits, this pipeline represents a strategic asset for SKZ Oberle. It establishes a data infrastructure capable of supporting advanced analytics, automation, and artificial intelligence initiatives, including intelligent compliance monitoring and natural language–driven data exploration.

&emsp;Future developments will focus on incremental ingestion strategies, improved extraction validation, orchestration through workflow managers such as Airflow or Prefect, and deeper integration with visualization layers. These enhancements will further strengthen the system’s reliability, scalability, and strategic value, positioning SKZ Oberle for continuous data-driven evolution.

# 11. References
- AMAZON. Building Modern ETL Pipelines: Concepts and Design Patterns. AWS Big Data Blog, 2022. Available at: https://aws.amazon.com/blogs/big-data/. Accessed on: 6 Nov. 2025.
- BOOCH, Grady; Rumbaugh, James; Jacobson, Ivar. The Unified Modeling Language User Guide. Addison-Wesley, 2005.
- CLICKHOUSE. ClickHouse Documentation. Available at: https://clickhouse.com/docs. Accessed on: 6 Nov. 2025.
- CHAUDHURI, Surajit; Dayal, Umeshwar. An Overview of Data Warehousing and OLAP Technology. ACM SIGMOD Record, 26(1), 1997. Available at: https://doi.org/10.1145/248603.248616. Accessed on: 7 Nov. 2025.
- FOWLER, Martin. Patterns of Enterprise Application Architecture. Addison-Wesley, 2002.
- INMON, William H. Building the Data Warehouse. John Wiley & Sons, 2005.
- INTERWORKS. The Medallion Data Architecture. InterWorks Blog, 2024. Available at: https://interworks.com/blog/2024/03/26/the-medallion-data-architecture/
. Accessed on: 6 Nov. 2025.
- KIMBALL, Ralph; Caserta, Joe. The Data Warehouse ETL Toolkit: Practical Techniques for Extracting, Cleaning, Conforming, and Delivering Data. Wiley, 2004.
- OMG. Unified Modeling Language (UML) Specification, Version 2.5.1. OMG, 2017. Available at: https://www.omg.org/spec/UML/2.5.1/. Accessed on: 5 Nov. 2025.
- OPENAI. API Reference for Large Language Models. Available at: https://platform.openai.com/docs. Accessed on: 5 Nov. 2025.
- SMITH, Ray. An Overview of the Tesseract OCR Engine. Proceedings of the Ninth International Conference on Document Analysis and Recognition (ICDAR), 2007. Available at: https://tesseract-ocr.github.io/. Accessed on: 6 Nov. 2025.
- ZHAO, Wayne Xin; et al. A Survey of Large Language Models. arXiv preprint arXiv:2303.18223, 2023. Available at: https://arxiv.org/abs/2303.18223. Accessed on: 6 Nov. 2025.