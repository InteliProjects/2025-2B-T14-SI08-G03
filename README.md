# Inteli  - Instituto de Tecnologia e Liderança

<p align="center">
<a href= "https://www.inteli.edu.br/"><img src="./assets/Image/inteli-logo.png" alt="Inteli - Instituto de Tecnologia e Liderança" border="0" width="200"></a>
</p>

# Construction of a data pipeline for analysis and decision-making in high-volume data environments

## Company: SKZ Oberle
<p align="center">
<a href= "https://skzoberle.com//"><img src="./assets/Image/skz-logo.webp" alt="SKZ" border="0" width="200"></a>
</p>
   
## Name Group: Nexus
<p align="center">
<a href= ""><img src="./assets/Image/nexus.png" alt="SKZ" border="0" width="200"></a>
</p>
   

## Group Members
<div align="center">
<table>
  <tr>
    </td>
    <td align="center">
      <a href="https://www.linkedin.com/in/augustin-regnouf-de-vains/">
        <img src="./assets/Image/augustin.jpg" width="100px;" alt="Foto de Augustin Max" style="border-radius:50%"/>
        <br />
        <b>Augustin Max</b>
      </a>
      <br />
      <a href="https://github.com/Augustininin">
        <img src="https://img.shields.io/badge/GitHub-%23121011.svg?logo=github&logoColor=white)" alt="GitHub" height="25"/>
      </a>
      <a href="https://www.linkedin.com/in/augustin-regnouf-de-vains/">
        <img src="https://custom-icon-badges.demolab.com/badge/LinkedIn-0A66C2?logo=linkedin-white&logoColor=fff" alt="LinkedIn" height="25"/>
      </a>
    <td align="center">
      <a href="https://www.linkedin.com/in/igor-sampaio-silva/">
        <img src="./assets/Image/igor.jpg" width="100px;" alt="Foto de Ricardo Planas" style="border-radius:50%"/>
        <br />
        <b>Igor Sampaio</b>
      </a>
      <br />
      <a href="https://github.com/Igorsampa">
        <img src="https://img.shields.io/badge/GitHub-%23121011.svg?logo=github&logoColor=white)" alt="GitHub" height="25"/>
      </a>
      <a href="https://www.linkedin.com/in/igor-sampaio-silva/">
        <img src="https://custom-icon-badges.demolab.com/badge/LinkedIn-0A66C2?logo=linkedin-white&logoColor=fff" alt="LinkedIn" height="25"/>
      </a>
    </td>
        <td align="center">
      <a href="https://www.linkedin.com/in/isadoragatto/">
        <img src="./assets/Image/isadora.jpg" width="100px;" alt="Foto de Isadora Gatto" style="border-radius:50%"/>
        <br />
        <b>Isadora Gatto</b>
      </a>
      <br />
      <a href="https://github.com/Isadoragatto">
        <img src="https://img.shields.io/badge/GitHub-%23121011.svg?logo=github&logoColor=white)" alt="GitHub" height="25"/>
      </a>
      <a href="https://www.linkedin.com/in/isadoragatto/">
        <img src="https://custom-icon-badges.demolab.com/badge/LinkedIn-0A66C2?logo=linkedin-white&logoColor=fff" alt="LinkedIn" height="25"/>
      </a>
    </td>
     <td align="center">
      <a href="https://www.linkedin.com/in/kaiovittor/">
        <img src="./assets/Image/Kaio.jpg" width="100px;" alt="Foto de Kaio Vittor" style="border-radius:50%"/>
        <br />
        <b>Kaio Vittor</b>
      </a>
      <br />
      <a href="https://github.com/KaioVittor2">
        <img src="https://img.shields.io/badge/GitHub-%23121011.svg?logo=github&logoColor=white)" alt="GitHub" height="25"/>
      </a>
      <a href="https://www.linkedin.com/in/kaiovittor/">
        <img src="https://custom-icon-badges.demolab.com/badge/LinkedIn-0A66C2?logo=linkedin-white&logoColor=fff" alt="LinkedIn" height="25"/>
      </a>
    </td>
      <td align="center">
      <a href="https://www.linkedin.com/in/leo-hinners-386a48284/">
        <img src="./assets/Image/Leo.jpg" width="100px;" alt="Foto de Leo" style="border-radius:50%"/>
        <br />
        <b>Leo Hinners  </b>
      </a>
      <br />
      <a href="https://github.com/leohinners-creator">
        <img src="https://img.shields.io/badge/GitHub-%23121011.svg?logo=github&logoColor=white)" alt="GitHub" height="25"/>
      </a>
      <a href="https://www.linkedin.com/in/leo-hinners-386a48284/">
        <img src="https://custom-icon-badges.demolab.com/badge/LinkedIn-0A66C2?logo=linkedin-white&logoColor=fff" alt="LinkedIn" height="25"/>
      </a>
    <td align="center">
      <a href="https://www.linkedin.com/in/marcelo-rossignolli/">
        <img src="./assets/Image/Marcelo.jpg" width="100px;" alt="Foto de MArcelo" style="border-radius:50%"/>
        <br />
        <b>Marcelo Rossignolli </b>
      </a>
      <br />
      <a href="https://github.com/Marchelo-Rossignolli">
        <img src="https://img.shields.io/badge/GitHub-%23121011.svg?logo=github&logoColor=white)" alt="GitHub" height="25"/>
      </a>
      <a href="https://www.linkedin.com/in/marcelo-rossignolli/">
        <img src="https://custom-icon-badges.demolab.com/badge/LinkedIn-0A66C2?logo=linkedin-white&logoColor=fff" alt="LinkedIn" height="25"/>
      </a>
    </td>
    
    
    
</table>
</div>

## Description

&emsp;This project focuses on the design and implementation of an automated Big Data platform for compliance monitoring, developed in partnership with SKZ Oberle. The main objective is to centralize, process, and analyze legal, fiscal, and operational documents that are critical to business continuity, replacing manual controls based on spreadsheets and fragmented systems with a scalable, data-driven solution.

&emsp;The initiative addresses the challenge of monitoring document expirations across multiple domains—such as tax certificates, labor compliance documents, service invoices, professional registrations, and rental contracts—by building a robust analytical foundation. Raw documents are ingested from a data lake, processed through OCR and local LLM-based extraction, and transformed into structured analytical data using a Medallion Architecture (Bronze, Silver, Gold). The final output is a dimensional Data Cube (Star Schema) stored in ClickHouse, optimized for analytical queries and real-time consumption.

&emsp;On top of this analytical layer, the project delivers a DataAPP (interactive analytical dashboard) that connects directly to the Data Cube and allows users to explore document expirations through filters, KPIs, and visual timelines. The dashboard enables multidimensional navigation by company and time, providing clear visibility into expired, critical, and valid documents, and supporting proactive compliance management.

&emsp;Beyond solving an operational problem, the project also has a strong architectural and educational component. It demonstrates the end-to-end application of Big Data concepts—data ingestion, automated pipelines, dimensional modeling, analytical querying, and visualization—while emphasizing modularity, scalability, and maintainability. The resulting platform establishes a solid foundation for future expansions, such as additional compliance domains, advanced analytics, alerting mechanisms, and access control, positioning data as a strategic asset for compliance and risk management.


## Folder Structure

&emsp; The repository is organized following a modular structure, designed to facilitate development, maintenance, and overall understanding of the project.

```
├── assets/
│   └── Image/
│       ├── Sprint 1/
│       ├── Sprint 2/
│       ├── Sprint 3/
│       ├── Sprint 4/
│       ├── Sprint 5/
|       ├── Video
│
├── document/
│   ├── apresentacao/
│   ├── data_model_canvas/
│   ├── docs-DOCX/
│   ├── docs-PDF/
│   ├── Automated-Data-Cube.md
│   ├── Business-Deliverables.md
│   ├── Dashboard-Compliance-Documentation.md
│   ├── Data-Ingestion-Structure.md
│   ├── Data-Narrative-Oriented-to-the-DMC.md
│   ├── data-visualization.md
│   ├── DataAPP.md
│   ├── Infographic-Visualization.md
│   ├── Market-and-Risk-Analysis-Workbook.md
│   └── Summary.md
│
├── src/
│   ├── nexus-pipeline/
│   │   ├── connectors/
│   │   ├── config/
│   │   ├── utils/
│   │   └── tests/
│   ├── app.py
│   ├── app_v2.py
│   ├── etl_utils.py
│   └── __init__.py
│
└── 
```


##  Release History

* **0.5.0 – 12/19/2025**
  * Fifth delivery: DataAPP - Final Version, Final Presentation, and Final Documentation

* **0.4.0 – 12/05/2025**
  * Fourth delivery: DataAPP First Version, Infographic and Business Deliverables

* **0.3.0 – 11/19/2025**
  * Third delivery: Automated Data Cube

* **0.2.0 – 11/07/2025**
  * Second delivery: Data Ingestion Stucture and Strategic Data Visualization

* **0.1.0 – 10/24/2025**
  * First delivery: Market and Risk Analysis Workbook, Data Discovery with Data Model Canvas and Data Narrative Oriented to the DMC

## Installation and Development Setup

&emsp;This project is composed of an automated data pipeline and a Streamlit-based DataAPP.

To run the solution locally, the following requirements must be met:
- Python 3.x
- Docker and Docker Compose
- Access to ClickHouse and MinIO services

&emsp;Detailed execution instructions for the pipeline and the DataAPP are available in the technical documentation under the /document directory.


## Requirements

&emsp;The solution was designed to meet both functional and non-functional requirements defined throughout the project.

At a high level, the DataAPP must:
- Retrieve analytical data directly from the Data Cube (ClickHouse)
- Support interactive filtering and KPI visualization
- Reflect updates automatically after pipeline execution

Non-functional requirements include:
- Performance suitable for analytical queries
- Data consistency with the dimensional model
- Automated and incremental data refresh

&emsp; Detailed functional and non-functional requirements are documented in the technical files under the /document directory.


## Module Content

&emsp;This project was developed within the Big Data Integration, Management, and Analysis module. Throughout the module, the team worked on the complete lifecycle of a data-driven solution, covering data discovery, ingestion, transformation, modeling, and analytical consumption.

&emsp;The project artifacts include market and risk analysis, data discovery using the Data Model Canvas, design of a Medallion Architecture (Bronze, Silver, Gold), implementation of an automated data pipeline, construction of a dimensional Data Cube (Star Schema), and the development of an interactive DataAPP for analytical visualization.

&emsp;Each sprint focused on a specific stage of the Big Data process, resulting in incremental deliveries that together compose an end-to-end analytical platform aligned with the module’s learning objectives.


## References

- Kimball, R. (2013). *The Data Warehouse Toolkit*. Wiley.
- ClickHouse Documentation. https://clickhouse.com/docs
- Apache Airflow Documentation. https://airflow.apache.org/docs/
- Streamlit Documentation. https://docs.streamlit.io/
- Medallion Architecture – Databricks. https://www.databricks.com/glossary/medallion-architecture

## License

<img style="height:22px!important;margin-left:3px;vertical-align:text-bottom;" src="https://mirrors.creativecommons.org/presskit/icons/cc.svg?ref=chooser-v1"><img style="height:22px!important;margin-left:3px;vertical-align:text-bottom;" src="https://mirrors.creativecommons.org/presskit/icons/by.svg?ref=chooser-v1"><p xmlns:cc="http://creativecommons.org/ns#" xmlns:dct="http://purl.org/dc/terms/"><a property="dct:title" rel="cc:attributionURL" href="https://github.com/Inteli-College/2025-2B-T14-SI08-G03">Nexus</a> _by_ <a rel="cc:attributionURL dct:creator" property="cc:attributionName" href="https://www.inteli.edu.br/">Inteli, <a href="https://github.com/Augustininin">Augustin Max</a>, <a href="https://github.com/Igorsampa">Igor Sampaio</a>, <a href="https://github.com/Isadoragatto">Isadora Gatto</a>, <a href="https://github.com/KaioVittor2">Kaio Vittor</a>, <a href="https://github.com/leohinners-creator">Leo Hinners</a> , <a href="https://github.com/Marchelo-Rossignolli">Marcelo Rossignolli</a> _is_ _licensed_ _under_ <a href="http://creativecommons.org/licenses/by/4.0/?ref=chooser-v1" target="_blank" rel="license noopener noreferrer" style="display:inline-block;">Attribution 4.0 International</a>.</p>
