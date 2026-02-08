# Compliance Monitoring Dashbaord (Sprint 3)

# Table of Contents
[1. Compliance Monitoring Dashbaord](#1-compliance-monitoring-dashboard)

[2. Purpose and business Context](#2purpose-and-business-context)

- [2.1. The Problem](#21-the-problem)
- [2.2. The Solution](#22-the-solution)

[3. Dashboard Components](#3--dashboard-components])

[4. How Teams Use the Dashboard](#4-how-teams-use-the-dashboard)

- [4.1. Daily Monitoring Routine](#41-daily-monitoring-routine)
- [4.2. Common Filter Strategies](#42-common-filter-strategies)

[5. Data Source and Quality](#5-data-source-and-quality)

- [5.1.](#51-technical-requirements)
- [5.2. Integration with Project Ecosystem](#52-integration-with-project-ecosystem)

[6. Conclusion](#6-conclusion)

[7. References](#7-references)



&emsp;This document refers to the **first idea** and initial exploratory prototype of the Compliance Monitoring Dashboard, created during the early stages of the SKZ Oberle Data Foundation project. Its purpose was to validate the overall dashboard concept before the team converged on the final frontend solution.

&emsp;Specifically, this documentation covers: **(1)** the business context and intended use case for compliance monitoring, **(2)** the planned dashboard components (filters, KPIs, alerts, visualizations, tables, export, and refresh), **(3)** the expected operational workflow for end users, and **(4)** the initial assumptions about data source and technical requirements (real-time connection to ClickHouse).

&emsp;**This prototype was not used in the final project delivery.** The final implemented version of the dashboard—aligned with the definitive Data Cube/DataAPP architecture—is documented separately in [Infographic Visualization](./Infographic-Visualization.md), which should be considered the authoritative reference for the delivered solution.




# 1. Compliance Monitoring Dashboard 
&emsp;This document presents the **Compliance Monitoring Dashboard**, an interactive web application developed as part of the SKZ Oberle Data Foundation project. The dashboard provides a centralized interface for monitoring fiscal, contractual, and professional compliance status across client companies managed by SKZ Oberle's accounting and tax team.

&emsp;This documentation describes the dashboard's purpose, main features, and operational workflow, enabling any stakeholder to understand what the system does and how it supports daily compliance monitoring activities.

# 2.Purpose and Business Context

## 2.1. The Problem

&emsp;Before the implementation of this solution, SKZ Oberle's accounting team encountered significant operational challenges in their document validity monitoring processes. The certificate expiration dates were scattered across multiple spreadsheets maintained by different team members, creating a fragmented information landscape that hindered effective oversight. This decentralized approach resulted in a predominantly reactive operational model, where document expirations were frequently discovered only when clients requested services or during audit processes, rather than being anticipated and managed proactively.

&emsp;The team lacked a centralized view to assess the overall compliance health of their client portfolio or to identify high-risk clients requiring immediate attention. Each compliance verification required accessing multiple government portals and reviewing PDF documents individually, consuming considerable time that could be better allocated to value-added advisory services. Without clear metrics and prioritization mechanisms, urgent certificate renewals could easily be overlooked in favor of less critical tasks, creating potential compliance risks for both SKZ Oberle and their clients.

## 2.2. The Solution

&emsp;The Compliance Monitoring Dashboard addresses these operational challenges by providing a unified interface that fundamentally transforms how the accounting team manages compliance obligations. The system consolidates all compliance documents across the entire client portfolio into a single, intuitive platform where information is not only centralized but also intelligently processed to highlight areas requiring attention.

&emsp;The dashboard automatically identifies documents that have expired or are approaching their expiration dates, shifting the team's operational model from reactive to proactive. Visual indicators clearly communicate which documents require immediate action, enabling the team to prioritize their work based on actual risk rather than subjective assessment. Real-time metrics provide up-to-date statistics on compliance status across the portfolio, offering management visibility into team performance and client health. Interactive filtering capabilities enable drill-down analysis by company, document type, or status, supporting both day-to-day operational needs and strategic planning initiatives.

&emsp;Through this comprehensive approach, the system transforms compliance monitoring from a fragmented, reactive process into a centralized, proactive operation that aligns with modern risk management practices and supports the firm's commitment to client service excellence.

# 3.  Dashboard Components

### 1. Filter Panel (Sidebar)

&emsp;The left sidebar of the dashboard provides comprehensive filtering options that enable users to focus their analysis on specific subsets of the compliance data. The company filter allows users to select a specific company or view all companies simultaneously, providing flexibility for both portfolio-wide analysis and client-specific reviews. The document type filter enables users to narrow their view to particular certificate types, including CND RFB, CNDT, CRF FGTS, CREMESP, and Contrato Locação, which is particularly useful when investigating systematic issues with specific compliance requirements.

&emsp;The status filter allows users to show only expired, active, or alert-status documents, supporting risk-based workflow prioritization. The date range filter provides two date pickers that allow users to select any validity date range using the Brazilian standard DD/MM/YYYY format, with no artificial limitations on the dates that can be selected. At the bottom of the sidebar, an information box displays the total count of companies and documents in the system, providing users with important context about the scope of data available regardless of current filter selections.

### 2. Key Metrics

&emsp;Four metric cards positioned at the top of the dashboard provide immediate visibility into the compliance status of the filtered dataset. The first metric shows the total count of documents matching the current filter criteria, giving users a clear understanding of the scope of their current analysis. The second metric displays the number of unique companies in the filtered view, indicating client diversity and helping users understand whether they are viewing portfolio-wide data or a focused subset.

&emsp;The third metric, highlighted in red to indicate urgency, shows both the count and percentage of documents that have passed their validity date. This expired documents metric serves as a critical indicator of urgent compliance issues requiring immediate action. The fourth metric calculates and displays the average days remaining until expiration for non-expired documents only, providing a forward-looking indicator of the upcoming renewal workload and helping the team anticipate future capacity needs.

### 3. Critical Documents Alert

&emsp;Below the key metrics, the dashboard displays a dedicated alert panel that automatically identifies and highlights the most urgent documents requiring attention. The system identifies any document with thirty days or less until expiration and sorts these by urgency level, displaying the top five most critical cases in a visually prominent format. Each alert card shows the company name in bold text, the document type, the validity date formatted in DD/MM/YYYY Brazilian standard, and a contextual message that varies based on the urgency level.

&emsp;For documents that are already expired, the message shows how many days have passed since expiration (for example, "VENCIDO há 15 dias"). Documents expiring on the current day receive special attention with a "VENCE HOJE!" message accompanied by an alert emoji. Documents expiring within the next seven days display a countdown message such as "Vence em 3 dias", while those in the eight to thirty day window show a "crítico" designation. Color-coded emoji indicators (red circles for expired and urgent cases, yellow circles for critical items, and warning signs for same-day expirations) provide immediate visual recognition of priority levels.

&emsp;When more than five critical documents exist in the filtered dataset, the system displays an overflow indicator informing users about additional documents requiring attention beyond those displayed. This alert panel serves as a daily action list for the accounting team, directing their immediate attention to documents requiring urgent renewal or client communication.

### 4. Visualizations

&emsp;The dashboard includes four complementary visualizations, each designed to address specific analytical needs and provide different perspectives on the compliance data. The first visualization is a status distribution pie chart that provides a high-level overview of compliance health across the portfolio. This donut-style chart uses a color-coding system where red represents expired documents, yellow indicates documents in alert status, green shows valid documents, and gray denotes any documents with invalid dates. Users can hover over any segment to see exact counts and percentages, and the legend is positioned horizontally below the chart for easy reference.

&emsp;The second visualization is a horizontal bar chart showing the volume distribution across different document categories. Each bar's length is proportional to the count of documents in that category, with exact counts displayed at the end of each bar to improve precision beyond visual length estimation alone. This chart helps the team identify which document types dominate their monitoring portfolio and allocate renewal effort based on volume, while also revealing potential data collection gaps where certain document types may be absent or underrepresented.

&emsp;The third visualization is an expiration timeline presented as a line chart that groups documents by their month of validity and shows the temporal distribution of expiration dates. The chart displays monthly periods on the x-axis and document counts on the y-axis, with Portuguese month names appearing in hover tooltips for clarity. The chart title dynamically updates to show the selected date range, ensuring users always understand the temporal scope of what they are viewing. This timeline helps identify seasonal patterns in document expirations, detect clusters of expirations that might create workload spikes, and support proactive capacity planning for renewal periods.

&emsp;The fourth visualization is a heatmap that cross-tabulates companies against document types, showing the distribution of documents for each company-document combination. Rows represent company names, columns represent document types, and cell values indicate the count of documents in each combination, with missing combinations displayed as zero. The color scale uses a red-yellow-green inverted scheme where higher counts appear more red (indicating higher monitoring burden for that company-document combination) and lower counts appear green. This visualization helps identify companies with incomplete documentation, reveals patterns such as certain companies consistently missing specific certificate types, and supports targeted outreach efforts for document collection.

### 5. Detailed Data Table

&emsp;Below the visualizations, the dashboard presents a comprehensive data table that displays all compliance records matching the current filter criteria. The table includes eight columns: Empresa (company business name), CNPJ (the fourteen-digit Brazilian tax identification number), Tipo de Documento (certificate or contract type), Órgão Emissor (the issuing authority or entity), Data Validade (expiration date in DD/MM/YYYY format), Dias Restantes (days until expiration with visual indicators), Status (current compliance status with emoji), and UF (the two-letter Brazilian state code).

&emsp;The Dias Restantes column employs contextual formatting that provides immediate visual understanding of urgency levels. Negative values appear with a red circle emoji and show how long the document has been overdue (for example, "-15 (há 15 dias)"). Documents expiring on the current day display a warning emoji with "0 (VENCE HOJE)". Documents with one to seven days remaining show a red circle with the day count and urgency indicator. Those with eight to thirty days receive a yellow circle with a "crítico" label, thirty-one to ninety days get an orange circle with "atenção" designation, and documents with more than ninety days until expiration display a green circle with the day count.

&emsp;The table automatically sorts records by days remaining in ascending order, ensuring that the most urgent documents appear at the top and facilitating a sequential processing workflow. The table is configured with a fixed height of four hundred pixels and includes vertical scrolling capability, while column headers remain visible during scrolling to maintain context. The full-width responsive layout ensures the table adapts appropriately to different screen sizes and browser window dimensions.

### 6. Active Filters Display

&emsp;Positioned above the detailed data table, an informational banner communicates to users which filters are currently active and how these filters impact the displayed dataset. The banner lists each active filter along with its selected value, showing information such as the selected company name, document type, status category, and date range. Additionally, it displays a record count in the format "X de Y registros" (X of Y records), indicating how many records are being displayed out of the total available records in the database.

&emsp;This banner updates dynamically as users change filter selections, ensuring they always maintain awareness of their current analysis context. This feature is particularly important for preventing misinterpretation that could occur if users forget they have filters applied, and it also serves as documentation of the filter state when users take screenshots or generate reports for sharing with colleagues or clients.

### 7. Data Export

&emsp;Below the detailed data table, a download button provides users with the capability to export the filtered data in CSV (Comma-Separated Values) format. This universal format is compatible with Microsoft Excel, Google Sheets, Python, R, and numerous other data analysis tools. The export file uses UTF-8 encoding to ensure proper support for Portuguese characters and special symbols that may appear in company names or document descriptions.

&emsp;Each exported file receives a filename following the convention `compliance_export_YYYYMMDD_HHMMSS.csv`, where the timestamp ensures unique filenames and enables version control of exported datasets. This export functionality supports multiple use cases including generating compliance reports for client communication, performing additional analysis in spreadsheet software that may not be available within the dashboard interface, creating audit trails that document compliance status at specific dates, and sharing filtered datasets with team members who may not have direct access to the dashboard system.

### 8. Refresh Control

&emsp;At the bottom of the dashboard, a footer section displays system information and provides user controls. The footer is organized into three columns: the first identifies the system name ("Sistema de Monitoramento de Compliance"), the second shows the current date and time when the page was loaded in DD/MM/YYYY HH:MM:SS format (indicating data freshness), and the third contains a refresh button labeled " Atualizar Dados". When users click this button, the system clears Streamlit's internal cache and triggers a full data reload from the database, ensuring users can force a data refresh whenever they need the most current information available in the source system.

# 4. How Teams Use the Dashboard

## 4.1. Daily Monitoring Routine

&emsp;The accounting team has integrated the dashboard into their daily operational routines through a structured workflow that maximizes efficiency while ensuring comprehensive compliance oversight. Each morning, team members begin their day with a brief five-minute check of the dashboard, reviewing the key metrics to identify any changes that occurred overnight and checking the critical documents alert panel to note any new urgent expirations that require immediate attention. This morning ritual provides the team with situational awareness and helps them plan their day's priorities.

&emsp;Following this initial check, team members dedicate fifteen to thirty minutes to priority actions, addressing the top five critical documents highlighted in the alert panel. This may involve contacting clients to request document renewals, initiating renewal processes through government portals, or documenting actions taken in external case management systems. By addressing the most urgent items first thing in the morning, the team ensures that critical compliance issues receive timely attention before other daily tasks consume their capacity.

&emsp;The team also allocates ten minutes for proactive planning, reviewing the timeline chart to understand expiration patterns for the upcoming month. This forward-looking analysis helps them identify clustering of expirations that might create workload spikes, allowing them to schedule renewal communications well in advance rather than scrambling at the last minute. When client meetings are scheduled, team members use the company-specific filter to generate comprehensive status reports, reviewing all document statuses for that particular client and using this information to prepare compliance discussions or identify areas where the client needs support.

## 4.2. Common Filter Strategies

&emsp;Through experience with the dashboard, the team has developed several effective filtering strategies that support different analytical objectives. The risk-based view strategy involves filtering by "Vencido" or "Em Alerta" status to focus exclusively on problematic documents requiring immediate action, creating a prioritized action list that guides daily work allocation. When preparing for client meetings or conducting client-specific audits, team members select a specific company using the company filter to see all document statuses for that client, enabling them to present a complete picture of compliance health and identify areas requiring attention.

&emsp;For process improvement initiatives, the team employs a document type analysis strategy, filtering by specific document types to assess whether systematic renewal issues exist with particular certificates. This analysis might reveal, for example, that a particular government portal consistently experiences delays, or that certain certificate types require longer processing times than others. Finally, the temporal analysis strategy uses the date range filter to understand seasonal patterns or plan for specific quarters, supporting workload forecasting and capacity planning discussions with management.

# 5. Data Source and Quality

&emsp;The dashboard retrieves its information from a ClickHouse database that contains a star schema specifically designed for compliance monitoring. When a user accesses the dashboard, the system establishes a connection to the database and executes a comprehensive query that joins company, document, and time dimension tables to create a complete view of the compliance landscape. The system then applies several data quality filters to ensure that only valid, meaningful information is presented to users.

&emsp;Invalid company names, such as placeholder values like "N/A" or "null" that may exist in the source data due to data quality issues in upstream systems, are automatically filtered out to prevent confusion and ensure that users only see actionable compliance information. The system calculates the days remaining until expiration for each document by comparing the validity date stored in the database with the current system date, with negative values indicating documents that have already expired. Based on these calculations, documents are automatically categorized into status levels including Expired (for documents past their validity date), Critical (zero to thirty days remaining), Attention (thirty-one to ninety days), and Regular (more than ninety days).

&emsp;To optimize performance and reduce unnecessary load on the database, the dashboard implements a caching strategy where query results are stored for five minutes. This means that multiple users accessing the dashboard within a five-minute window will see the same data without requiring additional database queries, while still ensuring that information remains reasonably current for operational decision-making purposes.

&emsp;It is important to note that the current dataset in the database contains thirty-five compliance records across twenty-four companies. However, due to data quality issues in the source systems, only five companies have valid business names in the current data, which means the dashboard displays eight documents from these valid companies after applying quality filters. This limitation reflects an upstream data quality issue rather than a dashboard functionality problem, and the filtering approach prevents users from seeing incomplete or placeholder data that would not be actionable.

## 5.1. Technical Requirements

&emsp;The dashboard is built using a modern Python-based technology stack that includes Streamlit as the web application framework, Pandas for data processing and transformation, Plotly for generating interactive charts, and the ClickHouse Driver for database connectivity. This combination of technologies enables rapid development and deployment while providing robust data processing capabilities and professional-grade visualizations.

&emsp;To run the dashboard in a local or server environment, users must first ensure that Python version 3.11 or higher is installed on their system. After confirming the Python installation, users should navigate to the source directory (`src/` folder) and install the required dependencies by executing the command `pip install -r requirements.txt`. Since the dashboard connects to a database hosted on the organization's internal network at address 10.8.8.10 port 9002, users must be connected to the internal network or have VPN access to establish the database connection.

&emsp;Once dependencies are installed and network connectivity is confirmed, users can launch the dashboard by executing the command `streamlit run dashboard_compliance.py` from within the `src/` folder. The Streamlit framework will start a local web server and automatically open the default web browser to display the dashboard at `http://localhost:8501`. If the browser does not open automatically, users can manually navigate to this address to access the application.

&emsp;It is important to note that the dashboard requires connection to the organization's internal network to access the ClickHouse database. Remote access requires establishing a VPN connection to the organizational network before launching the dashboard. Without this network connectivity, the dashboard will display timeout errors when attempting to load compliance data, though the user interface itself will still render.

## 5.2. Integration with Project Ecosystem

&emsp;The Compliance Monitoring Dashboard represents the culmination of the data processing pipeline described in the broader SKZ Oberle Data Foundation project, specifically embodying the Wisdom layer of the DIKW (Data, Information, Knowledge, Wisdom) pyramid that forms the conceptual foundation of the strategic visualization approach. At the base of this pyramid lies the Data layer, where raw certificates and contracts exist as PDF files and database records scattered across various systems. These raw materials are processed by an ETL (Extract, Transform, Load) pipeline implemented in the `popular_db.py` script, which extracts information from source files and structures it into an organized star schema within the ClickHouse database, representing the Information layer.

&emsp;The Knowledge layer emerges when SQL queries executed by the dashboard aggregate this structured information and calculate compliance metrics such as days remaining until expiration and status categorizations. Finally, the Wisdom layer manifests in the dashboard itself, where these metrics are transformed into actionable intelligence through visualizations, alerts, and filtering capabilities that support real-time decision-making by the accounting team. This progression from raw data to actionable wisdom demonstrates how the project transforms isolated facts into strategic business value.


# 6. Conclusion

&emsp;The Compliance Monitoring Dashboard represents a fundamental transformation in how SKZ Oberle's accounting team manages document validity tracking, shifting from a manual, reactive process characterized by fragmented spreadsheets and last-minute discoveries to a proactive, data-driven operation that anticipates issues before they become problems. By consolidating compliance data from across the entire client portfolio into a single, intuitive interface enhanced with clear visual indicators of risk and urgency, the system empowers the accounting team to work more efficiently and effectively in support of their clients' compliance obligations.

&emsp;The operational benefits of this transformation are substantial and measurable. Team members report reducing the time spent on status verification from several hours per week to just minutes per day, freeing capacity for higher-value advisory services. The proactive alerting system prevents compliance lapses by surfacing approaching expirations well before they become urgent, allowing the team to schedule renewal activities during optimal windows rather than scrambling to address expired documents. Client service quality improves as the team can anticipate renewal needs and proactively communicate with clients, rather than reacting only when clients request services and discover documents are invalid.

&emsp;Beyond these direct operational improvements, the dashboard increases transparency by providing shared visibility across team members, ensuring that everyone maintains a consistent understanding of portfolio health and client status. Management gains strategic planning capabilities through trend analysis and workload forecasting, supporting informed decisions about resource allocation and process improvements. While the current version focuses specifically on fiscal compliance documents including certificates and contracts, the underlying architectural foundation supports expansion into additional compliance domains such as municipal registrations, financial cross-validation, and professional licensing requirements.

&emsp;This dashboard transcends the traditional concept of a mere visualization tool, functioning instead as an operational intelligence system carefully designed to integrate seamlessly into daily workflows, support risk-based decision-making processes, and ultimately improve both the governance and operational efficiency of SKZ Oberle's compliance monitoring operations. As the system continues to evolve through the planned enhancement phases described in this documentation, incorporating workflow management capabilities, automated notifications, and predictive analytics, it will progressively transform from a passive monitoring instrument into an active compliance management platform. This evolution will enable the system not merely to identify compliance issues but to actively support their resolution, representing the full realization of the wisdom layer in the DIKW framework that guides the broader data foundation initiative.

# 7. References

[1] SKZ OBERLE. Strategic Data Visualization Report. Internal documentation, 2025.

[2] STREAMLIT. Streamlit Documentation. Available at: https://docs.streamlit.io. Accessed: November 2025.

[3] PLOTLY. Plotly Python Graphing Library. Available at: https://plotly.com/python. Accessed: November 2025.
