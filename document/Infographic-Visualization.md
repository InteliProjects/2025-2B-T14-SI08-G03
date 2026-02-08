# Infographic Visualization (Sprint 4)

# Table of Contents
[1. Overview of the Infographic Deliverable](#1-overview-of-the-infographic-deliverable)

[2.  Visual Structure and Choice of Analytical Components](#2-visual-structure-and-choice-of-analytical-components)

[3. Design Decisions: Colors, Layout, and Visual Hierarchy](#3-design-decisions-colors-layout-and-visual-hierarchy)

[4. Analytical and Ethical Considerations](#4-analytical-and-ethical-considerations)

[5. Storytelling and Decision-Support Narrative](#5-storytelling-and-decision-support-narrative)

[6. Persona Alignment and Business Context](#6-persona-alignment-and-business-context)

[7. References](#7-references)

# 1. Overview of the Infographic Deliverable

&emsp;The infographic developed in this sprint represents the final analytical interface of the Nexus platform, serving as the primary bridge between the automated Big Data pipeline and human decision-making in compliance management. Rather than functioning as a static report, the dashboard operationalizes the analytical outputs of the Data Cube, transforming structured compliance data into actionable visual insights.

&emsp;The visualization consolidates multiple document domains—such as fiscal certificates, labor-related documents, invoices, and professional registrations—into a unified analytical environment. This integration is essential in compliance contexts, where risks do not emerge in isolation but from the combined effect of multiple document expirations across companies and time periods.

&emsp;From a technical perspective, the dashboard consumes curated data from the Gold layer of the Medallion Architecture, modeled as a Star Schema and queried directly from ClickHouse. This ensures that all visual elements are grounded in a consistent analytical model, preserving metric integrity and dimensional coherence across filters and views. The infographic, therefore, is not an aesthetic add-on, but the final layer of an end-to-end data product.

&emsp;The primary objective of the infographic is to support rapid identification of compliance risks, highlight time-sensitive issues, and enable prioritization of corrective actions. To achieve this, the dashboard was designed to balance overview and detail, allowing users to move seamlessly from high-level indicators to granular, document-level patterns.

<div align="center">
<sub>Figure 1 - Dashbaord 1</sub>
<img src="../assets/Image/Sprint 5/dashboard1.png" width="100%" >
<sup>Source: Material produced by the authors (2025).</sup>
</div>


<div align="center">
<sub>Figure 1 - Dashbaord 2</sub>
<img src="../assets/Image/Sprint 5/dashboard2.png" width="100%" >
<sup>Source: Material produced by the authors (2025).</sup>
</div>

# 2. Visual Structure and Choice of Analytical Components

The analytical structure of the dashboard was intentionally designed around three complementary visualization layers: summary indicators, temporal analysis, and categorical distribution. This structure reflects best practices observed in professional BI tools such as Looker Studio, where dashboards are organized to answer progressively deeper analytical questions rather than presenting isolated charts.

&emsp;The first analytical layer consists of KPI indicators summarizing the total number of documents and their compliance status. These indicators were chosen because compliance professionals typically begin their analysis by assessing overall risk exposure. Absolute numbers provide immediate situational awareness, allowing users to quickly determine whether the current compliance state is acceptable or requires urgent intervention. This approach aligns with dashboard design principles that emphasize fast cognition and minimal interaction for critical information.

&emsp;The second and central analytical layer is the document expiration timeline. The choice of a temporal visualization was driven by the nature of the compliance problem itself. Compliance risk is inherently time-based: documents are not simply valid or invalid, but transition through states as expiration dates approach. A timeline allows users to visually detect clusters of upcoming expirations, identify peak risk periods, and anticipate future workload. Importantly, the decision to preserve document-level granularity avoids excessive aggregation, which could obscure critical outliers—an issue frequently highlighted in data visualization ethics discussions.

&emsp;The third analytical layer focuses on categorical distribution through bar and donut charts. These visualizations address structural risk by revealing how compliance exposure is distributed across document types and statuses. The bar chart supports direct comparison between categories, enabling users to identify document types that consistently generate higher compliance burden. The donut chart complements this view by emphasizing proportional relationships, reinforcing whether expired or critical documents represent a marginal issue or a systemic problem within the portfolio.

&emsp;Together, these components form a cohesive analytical system rather than a collection of disconnected charts. Each visualization answers a specific question while reinforcing insights generated by the others.

# 3. Design Decisions: Colors, Layout, and Visual Hierarchy

&emsp;Design decisions were guided by principles commonly applied in professional infographic tools such as those highlighted by Venngage, where clarity, hierarchy, and semantic consistency are prioritized over decorative complexity. The dashboard layout follows a top-down visual hierarchy that mirrors the cognitive workflow of compliance analysis.

&emsp;High-level KPIs are positioned at the top to provide immediate context. Temporal analysis occupies the central area, reflecting its importance in understanding urgency and sequencing of risks. Categorical breakdowns are placed below, supporting deeper diagnostic analysis once critical periods have been identified.

&emsp;Color usage was deliberately restrained and semantically meaningful. Red and orange tones were exclusively associated with expired and critical documents, leveraging widely recognized risk color conventions. This choice reduces cognitive effort, as users do not need to relearn color meanings across different charts. Neutral and cooler tones were used for valid documents to maintain visual balance and avoid unnecessary alarm.

&emsp;Typography, spacing, and alignment were selected to minimize visual noise and maximize readability. The absence of excessive labels, gridlines, or decorative elements ensures that attention remains focused on the data itself. This minimalist approach is particularly appropriate for compliance contexts, where dashboards are used repeatedly and must remain legible under time pressure.

# 4. Analytical and Ethical Considerations

&emsp;Several measures were taken to reduce the risk of misinterpretation or biased analysis. The dashboard avoids misleading aggregations in time-based data by preserving document-level points in the timeline. Consistent color semantics are applied across all visual elements, ensuring that status meanings do not change between charts.

&emsp;Interactive filters allow users to contextualize insights rather than drawing conclusions from overly broad views. This reduces the risk of incorrect generalizations, especially when dealing with multiple companies or document domains.

&emsp;From an ethical perspective, the visualization prioritizes transparency and traceability. Users can move from aggregated indicators to granular document-level information, maintaining trust in the analytical outputs and supporting accountability in compliance decisions.

# 5. Storytelling and Decision-Support Narrative

&emsp;The infographic follows a deliberate storytelling sequence designed to guide users from awareness to action. The narrative begins with an overall assessment of compliance health, then directs attention to when risks will materialize, and finally explains where those risks originate.

&emsp;This sequence aligns with data storytelling frameworks commonly adopted in BI environments, where insight discovery is facilitated through progressive disclosure rather than overwhelming users with all information at once. By subtly guiding attention through layout and visual emphasis, the dashboard supports faster insight generation and more confident decision-making.

&emsp;Rather than acting as a passive visualization, the infographic actively shapes the analytical journey, helping users prioritize tasks and allocate resources more effectively.
# 6. Persona Alignment and Business Context

&emsp; The infographic was explicitly aligned with the Data Consumer Persona defined in Sprint 1, particularly Camila Silva, a tax and finance professional responsible for monitoring compliance across multiple companies. Camila’s profile indicates strong analytical skills, limited time for manual checks, and a need for reliable, up-to-date insights.

&emsp;The dashboard supports her needs by enabling rapid identification of urgent compliance risks, flexible filtering across companies and periods, and clear visual communication of document status. The choice of familiar financial and compliance-oriented visual conventions ensures that insights can be interpreted quickly and confidently, without requiring extensive training.

&emsp;In this context, the infographic functions as a decision-support tool rather than a static report. It empowers the persona to act proactively, prioritize workload, and communicate compliance risks effectively within the organization.

# 7. References
How to Build Dashboards that Persuade, Inform, and Engage : https://www.tableau.com/learn/whitepapers/how-build-dashboards-persuade-inform-and-engage-ungated

Data Storytelling : https://blog.bismart.com/en/data-storytelling-cuadros-de-mando

Data Visualization: https://technologist.mit.edu/deceptive-by-design-data-visualization-and-the-ethics-of-representation/

Looker Studio Tutorial For Beginners: https://www.youtube.com/watch?v=Coe_f79Xc2o

Infographic Tools: https://venngage.com/blog/best-infographic-tools/

15 Best Infographic Tools, According to the Original Infographic Experts: https://venngage.com/blog/best-infographic-tools/
