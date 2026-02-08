# Data Model Canvas (Sprint 1)

# Table of Contents 
  
[1. Data Model Canvas](#1-data-model-canvas-dmc)  
- [1.1.Value Proposition](#11-value-proposition)
- [1.2. Data Structure](#12-data-structure)
- [1.3. User Profile](#13-user-profile)
- [1.4. Data Analysis](#14-data-analysis)
- [1.5. Use case](#15-use-case)

[2. References](#2-references)


# 1. Data Model Canvas (DMC)

&emsp;The Data Model Canvas (DMC) is a visual framework that integrates the main conceptual and technical elements of the data product developed for SKZ Oberle. It allows a structured view of how data is collected, organized, analyzed, and used to generate value for the partner. The model is divided into five main components: Value Proposition, Data Structure, User Profile, Data Analysis, and Use Case, which together illustrate the connection between the project’s value proposition and its technical foundation. Through the DMC, it is possible to understand the logic of the proposed solution, from the origin of the information to the structuring of the data.

<br>
<div align="center">
<sub>Figure 1 - Data Model Canvas (DMC)</sub>
<br>
<img src="../../assets/Image/Sprint 1/data_model_canva.png" width="80%" >
<br>
<sup>Source: Material produced by the authors (2025)</sup>
</div>
<br>

### 1.1 Value Proposition
&emsp;&emsp;The value proposition of the project for SKZ Oberle is to create a corporate data infrastructure that centralizes, organizes, and automates accounting, tax, and financial information. The solution reduces manual rework, ensures data standardization and reliability, and enables more advanced analyses that strengthen decision-making and the company’s market leadership. By automating data ingestion, cleaning, and standardization, the system increases operational efficiency and establishes a foundation for future analytical products and integrations with financial AI solutions.

For a detailed view of the gains, pains, and products/services, refer to the Value Proposition Canvas developed by the team.

&emsp;The value proposition is grounded in empirical observations from the exploratory data analysis. Initial profiling revealed that approximately 15–20% of extracted records contain OCR-induced inconsistencies or format deviations, which directly contribute to manual rework in current processes. By automating detection and correction of these issues, the platform targets measurable reductions in reconciliation time, error rates, and report preparation effort, establishing clear success metrics for future evaluation.


<br>

### 1.2 Data Structure

&emsp;&emsp;This section presents the first version of the data structuring process. The objective of this stage is to establish the initial alignment of the data model, converting originally unstructured information into a coherent tabular format.

&emsp;&emsp;The data used in this version were extracted from PDF documents originating from various sources, such as certificates (CND RFB, CNDT, CRF FGTS), municipal registries (CCM), corporate records (Contracts), and financial documents (bank statements and service invoices).  
Since these are fully unstructured data, the process consisted of identifying and organizing the main fields of information, without yet applying cleaning, normalization, or relationship creation between tables.  

#### Data Collection, Storage, and Use

&emsp;The data ingestion and transformation process follows a Medallion Architecture approach. Raw data extracted from PDF documents are ingested into the Bronze layer in parquet format, preserving original structure and traceability. In the Silver layer, Spark-based transformations are applied to standardize fields, correct OCR-induced inconsistencies, and align formats across document types. The Gold layer will consolidate curated datasets optimized for analytical consumption, dashboards, and downstream AI applications.


&emsp;The initial approach consists of collecting data through an automated PDF extraction process, using optical character recognition (OCR) and local LLMs, in compliance with the LGPD (Brazilian General Data Protection Law). After extraction, each document type is represented as a specific table, stored in .parquet format within a local Data Lake (bronze layer) and later organized into intermediate layers (silver).

&emsp;&emsp;The current model focuses on the structured and traceable storage of information, allowing each corporate document to be consistently represented. In future stages, this data will be used to generate accounting and tax insights, support audits, and feed future financial AI and data governance solutions.

#### Table Structure Examples

CNPJ Table (National Registry of Legal Entities): Central element of the model, representing company registration data and serving as a reference for other records.

<br>

<div align="center">
<sub>Figure 2 - CNPJ Table</sub>
<br>
<img src="../../assets/Image/Sprint 1/CNPJ_table.png" width="30%" >
<br>
<sup>Source: Material produced by the authors (2025)</sup>
</div>
<br>

Main fields:
- numero_inscricao - Full company registration number (CNPJ)  
- nome_empresarial - Legal name of the company  
- cnae_principal_descricao - Main economic activity  
- natureza_juridica_descricao - Legal nature of the organization  
- situacao_cadastral - Current registration status  

<br>

CNDT Table (Labor Debt Clearance Certificate): Represents data extracted from certificates issued by the Superior Labor Court.

<br>
<div align="center">
<sub>Figure 3 - CNDT Table</sub>
<br>
<img src="../../assets/Image/Sprint 1/CNDT_table.png" width="30%" >
<br>
<sup>Source: Material produced by the authors (2025)</sup>
</div>
<br> 

Main fields:
- numero_certidao - Certificate identifier  
- data_expedicao - Issuance date and time  
- validade - Expiration date  
- situacao - Certificate status (e.g., NÃO CONSTA)  
- orgao_emissor - Issuing authority  

#### Structured Data

&emsp;&emsp;The figure below presents an overview of the complete data model developed for SKZ Oberle. It consolidates all the structured tables introduced previously, such as CNPJ, CNDT, CCM, and financial records, into a single integrated entity-relationship view. 

<br>
<div align="center">
<sub>Figure 4 - Data Tables</sub>
<br>
<img src="..\..\assets/Image/Sprint 1/initial_version_of_data_tables.png" width="80%" >
<br>
<sup>Source: Material produced by the authors (2025)</sup>
</div>
<br> 

The structured version of the data is available in the dbdiagram.io environment at the link below:  
[View full model on dbdiagram.io](https://dbdiagram.io/d/68fa90c4357668b7325ba90b)

&emsp;&emsp;This first version of the presented model fulfills the role of converting previously unstructured data originating from various PDF documents into standardized and interpretable tabular entities. Although it does not yet include cleaning, normalization, or relationships between tables, this structure establishes the technical foundation necessary for the next phases of the project, in which it will be possible to deepen the analysis, improve data quality, and explore its analytical potential. As a result, the model will progressively evolve toward the generation of insights and the implementation of artificial intelligence solutions aimed at financial governance and automation at SKZ Oberle.

&emsp; Although the current sprint focuses on the initial structuring of unstructured data, the pipeline design explicitly anticipates future analytical layers. Relationships between entities (e.g., shared CNPJ identifiers across certificates and contracts) were identified during analysis and will be implemented programmatically in subsequent transformation stages.


<br>

### 1.3 User Profile
&emsp;&emsp;The User Profile aims to describe the profile of the main users who interact with the product, in this context, the data product, highlighting their roles, pain points, needs, and expectations regarding the proposed solution. This block connects business understanding with data modeling decisions, ensuring that the platform’s development is centered on real user needs.

&emsp;&emsp;Thus, the main user of the data product is Camila Silva, a tax accountant at SKZ Oberle, a professional with an analytical profile and solid digital skills. Camila works daily on consolidating and interpreting accounting and tax data, being responsible for supporting the financial directors’ strategic decisions. Currently, she faces challenges related to data fragmentation (spread across spreadsheets and ERPs), lack of metric standardization, and rework from manual information validation. These issues reduce the speed and reliability of financial reports and hinder the adoption of analytical tools.

&emsp;&emsp;With this in mind, the proposed product, a platform with unified data, seeks to address these issues by allowing Camila to access already integrated and reliable data, generate reports quickly and automatically, and dedicate more time to strategic analysis instead of manual spreadsheet cleaning.

Complete persona: Camila Silva - Persona Document


&emsp; From a user experience perspective, the platform is designed to support Camila through interactive dashboards and visual summaries, enabling fast access to consolidated indicators such as tax compliance status, certificate validity, and financial document coverage. The transition from manual spreadsheet-based workflows to a centralized analytical interface represents a clear before-and-after shift, reducing operational friction and increasing analytical autonomy.

<br>

### 1.4 Data Analysis

&emsp;This stage was implemented through a programmatic exploratory data analysis (EDA) using Apache Spark, documented in a dedicated analysis notebook. The objective was to empirically evaluate the structure, quality, and analytical potential of the datasets extracted from unstructured PDF documents, moving beyond conceptual description into executable analysis.


&emsp;Approach (observational EDA): review of document samples and extracted tables, schema and field inspection across the 10 developed tables (CNPJ, CNDT, CND RFB, CCM, contracts, invoices, bank statements, etc.), counting of missing values and unique identifiers, and manual checks for obvious OCR/parsing artifacts and format inconsistencies. The process relied on visual profiling and metadata checks (field presence, data types, common masks) rather than programmatic corrections.

&emsp; The analysis was conducted using Apache Spark to handle heterogeneous document-derived tables at scale. Spark DataFrames were used to inspect schemas, profile fields, compute missing-value ratios, validate identifiers (e.g., CNPJ), and detect OCR-related anomalies in numeric and textual fields. The notebook includes reproducible code, tables, and visual summaries supporting each observation.


  Key findings:

1. *Source & format:* data originate from official PDF documents; fields mix structured tokens (IDs, dates, amounts) and free text, requiring contextual parsing.

2. *Variable coverage:* the created tables include the main identifiers and fields needed for accounting and compliance analysis, but coverage is uneven across document types.

3. *Quality indicators:* overall reliability is high due to official sources, yet observable issues include OCR-induced errors (misread characters in numeric and CNPJ fields), inconsistent date/value formats, and sporadic missing fields concentrated in specific document types.

4. *Redundancy & relationships:* multiple documents reference the same entities (e.g., same CNPJ across certificates and contracts), suggesting opportunities for future linking; temporal alignment between documents is inconsistent in some cases.

5. *Primary challenge:* converting varied, unstructured PDF layouts into consistent tabular representations, observed noise and format heterogeneity are the main blockers to immediate automated use.

&emsp;&emsp;Next steps (driven by observation): design cleaning rules informed by the observed error types, build mapping dictionaries for common OCR mistakes, and define a minimal set of normalization steps to be applied in the next (transformative) phase. 
<br>


### 1.5 Use Case

&emsp;&emsp;The Use Cases represent real situations of how the data product is applied in the daily operations of the partner, SKZ Oberle, showing how the developed functionalities meet the users’ needs, in this case, the persona, the tax accountant Camila Silva. They illustrate the tangible value generated by the solution by connecting data analysis results with the direct impact on the company’s operational and strategic routines.

1. Automated Tax Consolidation:
   
&emsp;&emsp;Camila needs to prepare monthly tax obligation reports, a task that previously required several hours of manual spreadsheet processing. With the new platform, the sources (ERP, spreadsheets, and databases) are automatically integrated and validated, generating consistent reports within minutes.

Impact: 80% reduction in preparation time and increased reliability of the data delivered to management.

<br>

2. Integrated Financial Reporting:
   
&emsp;&emsp;Every week, Camila prepares a financial summary for directors, extracting information from multiple systems. With the unified environment, she accesses a consolidated panel with up-to-date data and standardized metrics, eliminating the need for manual cross-checking of spreadsheets.

Impact: saves approximately four hours per week and enables decisions based on integrated and traceable data.

<br>

3. Data Governance and Auditability:
   
&emsp;&emsp;During internal audits, Camila used to manually track the source of inconsistent data. The new platform automatically records the origin and transformation of each dataset, facilitating traceability and ensuring compliance with governance policies.

Impact: faster audits, fewer errors, and greater transparency in accounting and tax processes.

<br>

&emsp;&emsp;Together, these cases demonstrate how the proposed solution transforms SKZ Oberle’s relationship with its data, making accounting and tax processes more agile and reliable. By reducing rework and centralizing information, the solution increases professionals’ analytical autonomy, strengthens data governance, and creates the foundation for future applications of artificial intelligence and automation within the organization.


# 2. References

Data Product Canvas: https://medium.com/@leandroscarvalho/data-product-canvas-cd91f24776b1 

Como criar um data product canvas: https://triggo.ai/blog/data-product-canvas/ 

Data Analysis: 
https://www.alteryx.com/pt-br/products/alteryx-platform?utm_campaign=gg_nb_data-analytics_br_pt_d_e&utm_source=google&utm_medium=cpc&utm_content=&utm_term=an%C3%A1lise%20de%20dados&gad_source=1&gad_campaignid=22491520014&gbraid=0AAAAABb-MKNQwA-frHRb5BC6FqA9gXpox&gclid=Cj0KCQiAo4TKBhDRARIsAGW29bfv6DnpnnADxBkiKAnlsYuxmdwrcOcbQmA_9cmFiJ-jIfAwHm20IsoaAlWsEALw_wcB

What Is Data Analysis?: https://www.coursera.org/articles/what-is-data-analysis-with-examples