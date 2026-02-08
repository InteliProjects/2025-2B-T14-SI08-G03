# Strategic Data Visualization (Sprint 2)

## Table of Contents
 [1. Introduction](#1-introduction)

[2. Strategic Objective of the Visualization](#2-strategic-objective-of-the-visualization)

[3. Relevant Indicators and Strategic Dimensions](#3-relevant-indicators-and-strategic-dimensions)

[4. DIKW Model - Structure for Understanding Information](#4-dikw-model---structure-for-understanding-information)

[5. Stages of the DIKW Pyramid in the Context of SKZ Oberle](#5-stages-of-the-dikw-pyramid-in-the-context-of-skz-oberle)

   [6. Visualization's Insight](#6-visualizations-insight)

- [6.1. Data Used to Build the Visualizations](#61-data-used-to-build-the-visualizations)

- [6.2.Interpretation of the Visualizations](#62-interpretation-of-the-visualizations)

-  [6.3. Transparency and Interpretation Choices](#63-transparency-and-interpretation-choices)

- [6.4. Avoiding Misleading Visual Practices](#64-avoiding-misleading-visual-practices)
- [6.5. Interpretation Reasoning for the Intended Audience](#65-interpretation-reasoning-for-the-intended-audience)
-  [6.6. Interpretation Boundary](#66-interpretation-boundary)
-  [6.7. Work in Progress and Next Steps](#67-work-in-progress-and-next-steps)

[7. Conclusion](#conclusion)

 [8. References](#references)

# 1. Introduction

&emsp;This report presents the strategic data visualization developed within the SKZ Oberle Data Foundation project. The project’s goal is to consolidate accounting, tax, and financial information into a unified, reliable, and auditable structure.

&emsp; The sections below demonstrate how integrated organizational data can be transformed into visual assets with strategic value, supporting decision-making for accounting and financial professionals. The focus is on operational efficiency, fiscal governance, and transparency, aligned with the practical needs of the SKZ Oberle team and the challenges identified in their current data-management process.

# 2. Strategic Objective of the Visualization

&emsp;The objective of this visualization is to support SKZ Oberle’s accounting and tax team—especially the profile represented by Camila Silva—in monitoring compliance and improving the operational efficiency of fiscal workflows.


&emsp; The proposed solution consolidates data from certificates, contracts, CNPJ records, service invoices, and bank statements into a single dashboard. Its purpose is to reduce rework and inconsistencies caused by spreadsheets, increase traceability of fiscal obligations, and enable preventive decision-making related to the regularity of client companies.

# 3. Relevant Indicators and Strategic Dimensions

&emsp;Defining relevant indicators is essential to ensure the dashboard reflects SKZ Oberle’s operational and fiscal challenges. Each indicator represents a domain of the organization’s ecosystem, with emphasis on compliance, efficiency, and risk management.

 The domains below were selected for their ability to convert dispersed, technical records into actionable insights across accounting, tax, and finance.

&emsp;The indicators below were selected based on their potential to transform dispersed and technical information into strategic insights that support decision-making across accounting, tax, and financial departments.

- **Corporate Identification**  
 **Data source**: CNPJ (e.g., `id`, `nome_empresarial`, `cnae_principal_codigo`, `data_abertura`, `situacao_cadastral`).
This domain provides baseline legal and registration context (company status, CNAE classification, and company age), supporting interpretation of all other compliance signals.

- **Fiscal Compliance**  
  Uses the `CND_RFB`, `CRF_FGTS`, and `CNDT` tables.  
  The focus is on the validity of tax, labor, and debt certificates. This domain allows continuous monitoring of fiscal obligations and the early detection of expired or soon-to-expire documents, reducing the risk of penalties.
  A subdomain of Fiscal Compliance is Municipal Compliance, which focuses on municipal registration regularity:

  Based on the CCM table (data_inscricao, ccm_numero, ccm_centralizador).  
  This domain verifies the status of municipal registrations, ensuring that companies are properly registered and active within municipal systems. It supports the detection of inactive or inconsistent records that may affect local compliance.

- **Financial Compliance**  
  Integrates the Extrato_Bancario (saldo_atual, periodo_inicio, valor_operacao) and NFTS (valor_total, aliquota, imposto) tables.  
  This dimension assesses the consistency between financial transactions and declared tax obligations, identifying discrepancies, anomalies, or irregular patterns that may impact financial governance.

- **Contractual Compliance**  
  Based on the Contrato_Social (data_abertura, socios, prazo_duracao) and Contrato_Locacao (data_inicio, data_fim, finalidade) tables.  
  This domain enables monitoring of contract validity and duration, identifying pending renewals and preventing potential legal or operational irregularities.

- **Professional Compliance**  
  Derived from the CREMESP table (validade, responsavel_tecnico).  
  This domain ensures verification of professional licenses and technical responsibles associated with each client, guaranteeing that all operations are supported by duly certified professionals.

&emsp;Together, these domains and indicators form the analytical core of the strategic visualization. They allow SKZ Oberle to understand, in an integrated and traceable way, the compliance status of its client base-identifying risks, anticipating expirations, and improving efficiency in fiscal and operational management processes.

# 4. DIKW Model - Structure for Understanding Information

&emsp;The DIKW Pyramid (Data, Information, Knowledge, Wisdom) is a conceptual framework widely used in data visualization and decision-making projects. It represents the evolution of raw data into organizational wisdom, showing how information gains context, meaning, and applicability as it is processed and interpreted.
<a href="#ref-DIKW">[ref-DIKW]</a>

&emsp;In the context of the SKZ Oberle project, this structure helps explain how accounting, fiscal, and financial data undergo continuous refinement, moving from dispersed operational records to strategic insights that guide decisions on compliance and efficiency.

&emsp;The model was adopted to illustrate the reasoning behind the strategic compliance visualization, connecting the data processing flow to the value delivered to the end user  represented by Camila Silva, an accounting and tax professional who must interpret large volumes of data quickly and act with precision.


<div align="center">
<sub>Figure 1 - DIKW Pyramid</sub>  
<img src="../assets/Image/Sprint 2/DIKW_pyramid.png" width="100%">  
<sup>Source: Material produced by the authors (2025).</sup>  
</div>

# 5. Stages of the DIKW Pyramid in the Context of SKZ Oberle

### 1. Data - The Starting Point
&emsp;At the base are the raw records originating from various systems and documents.  
They are unprocessed and lack context, such as:
- Fiscal and labor certificates (CND RFB, CNDT, CRF FGTS);  
- Corporate and registration data (CNPJ, CCM);  
- Financial and operational records (bank statements, NFTS);  
- Social contracts, lease agreements, and professional records (CREMESP).

&emsp;These data points represent isolated signals, not yet interpretable. Their role in the project is to serve as the raw material for the transformation that follows.


### 2. Information - Organization and Context
&emsp;In this stage, the data becomes structured, cleaned, and organized.  
Duplicates are removed, formats are standardized, and unique identifiers (such as CNPJ) link different datasets.  
Records are grouped into compliance domains: Fiscal, Municipal, Financial, Contractual, and Professional.

&emsp;This step gives meaning and coherence to the data, making it possible to interpret and compare.  
At this level, data gains form and usability.



### 3. Knowledge - Insight and Learning
&emsp;Structured information generates strategic indicators, revealing patterns and behaviors that were previously hidden.  
At this layer, insights are produced such as:
- Percentage of clients with all certificates valid;  
- Number of documents nearing expiration;  
- Compliance risk index;  
- Correlation between financial flow and tax obligations;  
- Average time for document verification.

&emsp;These analyses help explain why certain inconsistencies occur and where improvement opportunities exist.  
This layer marks the transition between technical understanding and strategic awareness.


### 4. Wisdom - Action and Strategic Decision
At the top of the pyramid, insights are transformed into practical and strategic decisions.  
Here, knowledge is applied in an integrated manner to guide actions such as:
- Prioritizing clients with higher non-compliance risk;  
- Anticipating certificate renewals before expiration;  
- Directing audits toward critical areas;  
- Supporting fiscal and operational planning for SKZ Oberle.

&emsp;This stage represents the final value of strategic visualization: transforming information into real decisions aligned with governance, efficiency, and transparency. Through dashboards and visual interfaces that combine bar charts, heat maps, and compliance trend lines, the organization can clearly identify patterns, critical domains, and historical progress.

&emsp;It reflects the project’s core purpose  to create an information structure that guides the user from complexity to clarity, enabling SKZ Oberle to operate more strategically, efficiently, and transparently.


# 6. Visualization's Insight

Strategic Visualization Justification and Interpretation

&emsp;At this stage of the project, we have chosen to focus specifically on the dimension of Fiscal Compliance, based primarily on the expiration dates of mandatory documents. This decision reflects the practical reality of the accounting team’s daily activities: one of the most recurring and time-sensitive tasks is tracking the validity of certificates and official documentation required for companies to remain in good legal standing. Missing deadlines or overlooking expired documents can lead to fines, blocked operations, and delays in administrative procedures.

&emsp;Therefore, the current version of the dashboard (NEXUS Dashboard v2) concentrates on a unified timeline view, enabling continuous, proactive monitoring. The idea here is not to solve the entire complexity of compliance all at once, but to start with a subset of data that already delivers immediate operational value.


<div align="center">
<sub>Figure 2 - General View of the DashBoard</sub>
<img src="../assets/Image/Sprint 2/Dashboard.png" width="100%" >
<sup>Source: Material produced by the authors (2025).</sup>
</div>

&emsp; Note on artifact readability (current version): the dashboard’s current export (Figure 2) does not yet meet the “at-a-glance” readability standard due to small font sizes and limited resolution in the exported image. For evaluation clarity, individual chart extractions (Figures 3–4) are provided. In the next iteration, the dashboard will be re-exported in high resolution and with increased typography to ensure full readability in the main artifact.


## 6.1. Data Used to Build the Visualizations

 To construct the fiscal compliance visualizations, we extracted expiration dates from the following datasets:

For each documents used: (Document Type,   Field Used, Purpose )
| Document Type        | Field(s) Used               | Purpose |
|----------------------|-----------------------------|---------|
| CNDT                 | validade                    | Proof of labor regularity |
| CRF_FGTS             | validade                    | Employer FGTS compliance |
| CREMESP              | validade                    | Professional license validity |
| CND_RFB              | validade                    | Federal tax clearance |
| Contrato_Locacao     | data_fim                    | Contract end-date monitoring |
| NFTS                 | data_emissao + validity rule| Service tax note compliance |


&emsp;These dates were used to determine the status of each document. The system categorizes documents into three distinct statuses:
- **EXPIRED**: The document is no longer valid (Days Remaining < 0).
- **CRITICAL**: The document is valid but expires within 30 days.
- **VALID**: The document is valid for more than 30 days.

## 6.2. Interpretation of the Visualizations

#### 1. KPI Cards (Summary Metrics)

&emsp;At the top of the dashboard, four key performance indicators provide an immediate snapshot of the system's health:
- **Total Documents**: The total volume of tracked records.
- **Expired**: The count of documents that require immediate action.
- **Critical**: The count of documents that need attention in the short term (next 30 days).
- **Valid**: The count of documents that are compliant.

&emsp;These cards serve as the primary alert mechanism for the accounting team.

#### 2. Document Volume by Type

<div align="center">
<sub>Figure 3 - Document Volume by Type</sub>
<img src="../assets/Image/Sprint 2/Proportion_documents.png" width="100%" >
<sup>Source: Material produced by the authors (2025).</sup>
</div>

&emsp;This vertical bar chart displays the total number of documents for each category (e.g., CNDT, NFTS, CND_RFB). It allows the team to understand the volume of work associated with each document type and identify which areas generate the most administrative load.

#### 3. Status Distribution

&emsp;A donut chart visualizes the proportional distribution of document statuses (Expired, Critical, Valid). This provides a quick "health check" of the client base. If the "Expired" or "Critical" segments grow significantly, it signals a systemic issue in the renewal process that needs to be addressed.

#### 4. Document Expiration Timeline

<div align="center">
<sub>Figure 4 - Timeline</sub>
<img src="../assets/Image/Sprint 2/Timeline.png" width="100%" >
<sup>Source: Material produced by the authors (2025).</sup>
</div>

&emsp;The timeline visualization is the core of the dashboard. It plots each document as a point along a chronological axis.
- **Red points** indicate expired documents.
- **Orange points** indicate critical documents (expiring soon).
- **Green points** indicate valid documents.

&emsp;This scatter plot allows the team to visually detect clusters of expirations and plan their workload accordingly. Instead of reacting to individual deadlines, they can see "waves" of renewals approaching and allocate resources proactively.

## 6.3. Transparency and Interpretation Choices

&emsp;Each visualization was selected to emphasize clarity and operational relevance. The choice of a **Timeline** as the central view reinforces the shift from reactive to preventive work. By seeing the "Critical" (orange) documents approaching the expiration line, the team can act before they become "Expired" (red).

&emsp;The **KPI Cards** provide immediate situational awareness without requiring deep analysis, while the **Bar Chart** offers context on the volume of data being managed.

## 6.4. Avoiding Misleading Visual Practices

&emsp;In constructing these visualizations, we avoided techniques that could distort interpretation. For example:

- We used consistent color coding (Red for Expired, Orange for Critical, Green for Valid) across all charts to reduce cognitive load.
- We avoided 3D charts or distorting effects that make data comparison difficult.
- The timeline uses a linear scale to accurately represent time intervals.

&emsp;These choices support ethical and transparent communication. The dashboard serves as an analytical tool to support workflow planning, not to dramatize the compliance situation.

## 6.5. Interpretation Reasoning for the Intended Audience

&emsp;The intended audience for this dashboard is the accounting team and supervisory roles who manage compliance across several client companies. These users require tools that:

- Make it possible to identify urgency quickly (via KPI Cards and Red/Orange indicators).
- Provide clear justification for prioritizing tasks (via the Timeline view).
- Support consistent operational routines.

## 6.6. Interpretation Boundary

&emsp;Finally, it is important to acknowledge that "Expired" does not automatically mean non-compliant in every scenario. Some companies may be in the process of renewal, temporarily inactive, or subject to delayed public registry updates. However, showing these documents as "requiring attention" ensures they are not overlooked. The dashboard therefore encourages review, not judgment.

## 6.7. Clarity and Visual Execution

While the dashboard’s conceptual design and chart selection are aligned with decision-support best practices, the current visual execution presents readability limitations.

Planned improvements for the next iteration:
- Increase font sizes for KPI values, titles, axis labels, and legends.
- Re-export the dashboard in high resolution.
- Enforce a single color palette so the same document type always uses the same color.
- Improve contrast and spacing to support at-a-glance reading.

Acceptance Criteria:
1. The dashboard is readable at 100% zoom.
2. KPI values are legible without zooming.
3. Colors are consistent across all charts.
4. The main dashboard export is sufficient without separate chart extractions.


## 6.7. Work in Progress and Next Steps

&emsp;This dashboard represents an initial operational layer of the broader SKZ Oberle compliance monitoring system. For now, we are focusing on Fiscal and Document Compliance, because it delivers the highest immediate value.

However, the data model and visual structure we designed are scalable. The next phases will include:

- **Municipal Compliance**: Deeper integration of CCM data.
- **Financial Cross-Validation**: More advanced correlation between NFTS and Bank Statements.
- **Corporate Governance**: Tracking changes in Social Contracts and Partners.

&emsp;By progressively integrating these dimensions, the dashboard will evolve into a comprehensive Compliance and Operational Risk Monitoring System, aligned with the DIKW logic - moving from data extraction, to structured insight, to actual managerial decision-making support.

# 7. Conclusion

&emsp;This strategic data visualization demonstrates how fragmented accounting, fiscal, and financial records can be transformed into a coherent decision-support tool aligned with SKZ Oberle’s operational reality. By focusing initially on Fiscal Compliance and document expiration monitoring, the dashboard delivers immediate, practical value to the accounting team, particularly to the user profile represented by Camila Silva.

&emsp;Throughout the project, the DIKW model guided the transformation from raw operational data to actionable insight. Isolated records were structured into meaningful information, translated into compliance indicators, and ultimately converted into knowledge that supports prioritization, preventive action, and governance-oriented decision-making. In this sense, the dashboard is not a reporting artifact, but a mechanism for operational learning and strategic awareness.

&emsp;Equally important, the project acknowledges its current limitations. While the conceptual design and visualization choices are aligned with decision-support best practices, the present dashboard export still requires improvements in visual clarity and readability. These limitations were identified, documented, and translated into concrete design corrections and acceptance criteria, reinforcing a mature and reflective development process.

&emsp;As the dashboard evolves, the planned integration of Municipal, Financial, and Corporate Governance dimensions will expand its analytical scope without compromising clarity or focus. This incremental approach ensures scalability while preserving usability and strategic relevance.

&emsp;In conclusion, this visualization establishes a solid foundation for a compliance intelligence environment at SKZ Oberle—one that supports transparency, reduces operational risk, and enables a shift from reactive control to preventive, data-informed decision-making.


# 8. References

<a id="ref-DIKW"></a>[ref-DIKW]CONTOTEXT. DIKW Pyramid. Available in: https://www.ontotext.com/knowledgehub/fundamentals/dikw-pyramid. Accessed in: 7 Nov. 2025.


