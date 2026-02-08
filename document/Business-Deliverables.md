# Business Deliverable (Sprint 4)

# Table of Contents
[1. Describtion of the Business Artifact](#1-description-of-the-business-artifact)

[2. Project Budget](#2-project-budget)  
- [2.1 Predictable Costs](#21-needs)
  - [2.1.1 Participating People](#211-participating-people)
  - [2.1.2 Infrastructure Costs](#212-infrastructure-costs)
- [2.2 Pricing](#22-pricing)
  - [2.2.1 Cost Base](#221-cost-base)
  - [2.2.2 Profit Margin](#222-profit-margin)
  - [2.2.3 Taxes](#223-taxes)
  - [2.2.4 Final Project Price](#224-final-project-price)
- [2.3 Recurring Infrastructure Costs](#23-recurring-infrastructure-costs)
  
[3. Communication Plan](#3-communication-plan)
- [3.1 Stakeholders](#31-stakeholders)
  - [3.1.1 Stakeholder Groups](#311-stakeholder-groups)
  - [3.1.2 Stakeholder Summary](#312-stakeholder-summary)
- [3.2 Kay Messages](#32-key-messages)
- [3.3 Communication Channels](#33-communication-channels)
- [3.4 Implementation Plan](#34-implementation-plan)
- [3.5 Measures of Succes](#35-measures-of-success)
- [3.6 Feedback and Continuous Improvement](#36-feedback-and-continuous-improvement)

[4. References](#4-references)

# 1. Description of the Business Artifact

&emsp; The goal of this business artifact is to document and justify the price of implementing a data warehouse and data-bank solution for a client similar to SKZ Oberle. The solution is based on the project that our student team developed: a pipeline to extract information from documents, store them in a compliant data warehouse and provide secure access for employees through dashboards and queries (INMON, 2005).

&emsp;The artifact first identifies all predictable costs that arise during the project (SCHWABER, 2004). These are the costs of the people working on the project and the cloud infrastructure that is required to run the data pipelines and secure network (KIMBALL, 2013). On top of these predictable costs we then apply overhead, profit margin and taxes in order to arrive at a final project price that our young, futuristic company would charge. (PMI, 2017; SCHWABER, 2004)

&emsp; The artifact also explains the regular infrastructure costs that will continue after the project is finished (AWS, 2025). Even when our team is no longer involved, the client must still pay AWS to run the document-processing pipeline and to keep the data warehouse accessible and secure (ISO, 2013).

&emsp; The implementation project is assumed to last twelve weeks of development and four weeks of support, which we treat as a total calendar duration of approximately four months (INTELI, 2025).

---

# 2. Project Budget

&emsp; The project budget is divided into two main parts. First we describe the needs, which are all predictable costs. Afterwards we move to the pricing, where we transform these costs into a final project price by adding overhead, margin and tax, and where we discuss the regular infrastructure costs after the project ends (PMI, 2017).

---

## 2.1. Needs

### 2.1.1. Participating People

&emsp; Our company intentionally hires mostly freshly graduated professionals. For this project, we assume one developer with a few years of professional experience who acts as the technical anchor for the team. The remaining team members are juniors in their respective disciplines. The project is executed over three full months of implementation plus one additional month of support (INTELI, 2025).

#### Experienced Developer

&emsp; The key technical role is the mid-level developer for data and backend. This experienced developer has several years of work in software and data engineering. During the three-month build phase this person works full time and is responsible for the architecture of the data warehouse, the design of the data pipelines, the integration between components and the solution of complex technical problems. In the fourth month, during the support phase, the same developer continues to work full time on the project, solving production issues, tuning performance and mentoring the junior team members while the solution stabilises in the client’s environment (KIMBALL, 2013). We assume a low-end monthly salary in São Paulo of 6,500.00 BRL (GLASSDOOR, 2025).

#### Junior Developer

&emsp; The junior developer is a recently graduated programmer who supports the implementation of ETL and ELT jobs, helps to transform raw data into structured tables and assists in writing tests and monitoring scripts. This person works full time during the three-month build phase and is not directly involved in the support month. For this role we assume a conservative monthly salary of 3,000.00 BRL (GLASSDOOR, 2025).

#### Backend Developer Junior

&emsp; The backend developer junior is responsible for the surrounding infrastructure of the data platform. This includes container images, CI/CD pipelines, small backend services and APIs that expose the data warehouse to other systems or dashboards. This role also works during the build phase and is not required in the support month. For this role we assume a monthly salary of 3,000.00 BRL (GLASSDOOR, 2025).

#### UX / Data Visualization Junior

&emsp; The UX and data visualization junior is responsible for understanding how accountants and consultants at SKZ Oberle will actually interact with the data. Over the build phase this person designs the flows in which users search and filter information, creates dashboard mock-ups and works on naming, labels and visual hierarchy so that complex compliance information becomes easy to interpret (MARR, 2017). For this role we assume a monthly salary of 3,000.00 BRL (NIELSEN, 1994).

#### Experienced Business Analyst (Product Owner)

&emsp;The product owner is an experienced professional who acts as the single point of contact between the client and the technical team. The product owner is responsible for gathering requirements from SKZ Oberle, prioritising features, defining KPIs and success metrics and validating that the implemented data warehouse really supports the intended business use cases. The product owner works full time during the three build months and is not formally allocated in the support month (PMI, 2017). For this role we assume a monthly salary of 6,500.00 BRL (GLASSDOOR, 2025).

&emsp;Because the project is planned as three months of construction and one additional month of support, the cost of each person can be calculated directly from the number of months they are involved. Because not everyone is needed the whole building time, we can be aware of  specific persons sometimes. With a project plan we can estimate the working month of the involved people.

<div align="center">
<sub>Figure 1 - Time Plan</sub>
<img src="../assets/Image/Sprint 4/Time Plan.png" width="100%" >
<sup>Source: Material produced by the authors (2025).</sup>
</div>

&emsp; Beside the business analyst, who is the product owner and has to take care of the project the whole time, just the experienced and the junior developer have to work on the project the whole building time. Temporarely we can build the solution without the UX designer and the Backend developer. With this way of work allocation, we can reduce the salary costs. After the three month of building time, the experienced developer is the only one, who is involved in the implementation in month four.

| Role                               | Involvement in project | Monthly salary (BRL) | Project cost (BRL) |
|------------------------------------|------------------------|----------------------|--------------------|
| Experienced Developer (Data/Backend) | 4 months               | 6,500.00             | 26,000.00          |
| Junior Developer                   | 3 months               | 3,000.00             | 9,000.00           |
| UX / Data Visualization Junior     | 2 months               | 3,000.00             | 6,000.00           |
| Backend Developer Junior           | 1.5 months             | 3,000.00             | 4,500.00           |
| Experienced Business Analyst       | 3 months               | 6,500.00             | 19,500.00          |

The total salary cost for all people participating in the project is therefore:

$$
\text{Salary costs}
= 26{,}000.00 + 9{,}000.00 + 6{,}000.00 + 4{,}500.00 + 19{,}500.00
= 65{,}000.00 \ \text{BRL}
$$

This value represents the predictable human-resource cost of executing the implementation and support activities. (PMI, 2017)

---

### 2.1.2. Infrastructure Costs

&emsp; Before we list the cloud servers, it is important to explain what kind of service we are using. Amazon EC2 (Elastic Compute Cloud) is a cloud service that provides virtual machines on demand. Instead of buying physical servers, we rent computing capacity from AWS and pay per month for the selected configuration. EC2 instances can be configured with different amounts of CPU, memory and storage, and they can be dedicated to a single customer or shared in a larger pool (AWS, 2025).

&emsp; In our architecture we distinguish between machines that must always be available immediately and a machine that can run in a shared environment, as well as the private network required for secure processing of client data (ISO, 2013).

We assume a currency conversion rate (withdraw or exchange rate) of:

$$
1 \ \text{USD} = 5.33 \ \text{BRL}
$$

#### Real-time processing server

&emsp; The first server runs the document-extraction pipeline. Whenever SKZ Oberle uploads new documents, this machine must be free immediately so that the pipeline can start without waiting. Because of this real-time requirement the instance is configured as a dedicated virtual server. The rounded AWS cost estimate for this configuration is 255.00 USD per month, which corresponds to approximately 1,359.15 BRL per month using the exchange rate above (AWS, 2025).

#### Real-time query server

&emsp; The second server answers user queries against the data warehouse. When employees at SKZ Oberle want to check the status of a client, ask questions about expiring certificates or view dashboards, this machine must again be available immediately. Its rounded cost is 210.00 USD per month, or about 1,119.30 BRL per month (AWS, 2025).

#### Nightly update server

&emsp; The third server runs the nightly batch process that updates the data warehouse once per day. Because the exact time of execution is not important, this machine does not need to be dedicated and can be scheduled when shared capacity is available. The rounded monthly cost for this shared instance is 2.50 USD, or approximately 13.33 BRL (AWS, 2025).

#### Private network

&emsp; For security, the solution runs inside a private virtual network with a site-to-site VPN. This allows SKZ Oberle to connect its on-premises or other cloud systems to the data platform through an encrypted channel while keeping the data warehouse and processing machines in private subnets (ISO, 2013). The rounded estimate for the VPN connection, public IP addresses and data transfer used in this network is 75.00 USD per month, equivalent to 399.75 BRL. (AWS, 2025).

These amounts can be summarised as follows:

| AWS component                                                    | Monthly cost (USD) | Monthly cost (BRL) |
|------------------------------------------------------------------|--------------------:|--------------------:|
| Dedicated server for real-time document extraction               | 255.00             | 1,359.15            |
| Dedicated server for real-time data-warehouse queries            | 210.00             | 1,119.30            |
| Shared server for nightly data-warehouse updates                 | 2.50               | 13.33               |
| Private network with VPN                                         | 75.00              | 399.75              |
| Total per month                                                  | 535.00             | 2,851.55            |

&emsp; The infrastructure is needed throughout the entire project duration. For the four months in which we are actively involved with implementation and support, the predictable infrastructure cost is therefore:

$$
\text{AWS project cost} = 2{,}851.55 \times 4 = 11{,}406.20 \ \text{BRL}
$$

&emsp; In addition to the cloud infrastructure, there is a one-time investment in a private local server dedicated to running the large language model. This local server is required for data protection reasons and to keep sensitive client information within a controlled environment (SMITH, 2007). The one-time hardware investment for this private server is:

$$
\text{One-time private local LLM server} = 5{,}000.00 \ \text{BRL}
$$

This amount is paid once at the beginning of the project and is part of the initial project budget, but it does not create a recurring monthly cost (OPENAI, 2023).

---

## 2.2. Pricing

&emsp; Once the predictable costs have been identified, we transform them into a project price by adding overhead, profit margin and taxes (PMI, 2017).

### 2.2.1. Cost Base

&emsp; The starting point is the direct people cost of 65,000.00 BRL. On top of this we add a modest overhead that covers internal administrative and commercial expenses such as HR, accounting, basic tools and some sales effort. Because the costs of cloud infrastructure and the local server are already calculated explicitly, they are not included in overhead (PMI, 2017).

&emsp; We assume an overhead rate of five percent of the direct people cost:

$$
\text{Overhead} = 0.05 \times 65{,}000.00 = 3{,}250.00 \ \text{BRL}
$$

&emsp; The infrastructure cost during the project is the AWS project cost computed above, equal to 11,406.20 BRL for four months. In addition, we have the one-time investment of 5,000.00 BRL for the private local LLM server.

The cost base is the sum of these four components:

| Component                           | Amount (BRL) |
|------------------------------------|-------------:|
| Direct people cost                 |   65,000.00  |
| Overhead (5% of people)            |    3,250.00  |
| AWS cost for 4 months              |   11,406.20  |
| One-time private local LLM server  |    5,000.00  |
|                                    |              |
| Cost base                          |   84,656.20  |

&emsp; This value represents the predictable cost of delivering the solution, without any profit and before taxes (PMI, 2017).

---

### 2.2.2. Profit Margin

&emsp; To ensure that the company remains viable and can invest in improving its services, a profit margin is applied on top of the cost base. For this project we assume a competitive but sustainable margin of fifteen percent (PMI, 2017).

$$
\text{Profit} = 0.15 \times 84{,}656.20 = 12{,}698.43 \ \text{BRL}
$$

Adding this profit gives the revenue before taxes:

| Step                                      | Amount (BRL) |
|-------------------------------------------|-------------:|
| Cost base                                 | 84,656.20    |
| Profit margin (15% of cost base)          | 12,698.43    |
| Revenue before taxes                      | 97,354.63    |

---

### 2.2.3. Taxes

&emsp; In this pricing model, taxes are calculated **por dentro**, meaning that the final project price already includes taxes as an internal component of the total amount charged to the client.

&emsp; We assume an estimated effective tax rate of 15%. In this case, the revenue before taxes represents the net amount that remains after taxes are deducted from the final price.

The final project price is therefore calculated as:

$$
\text{Final price} = \frac{\text{Revenue before taxes}}{1 - \text{Tax rate}}
$$

$$
\text{Final price} = \frac{97{,}354.63}{1 - 0.15} = \frac{97{,}354.63}{0.85} = 114{,}534.86 \ \text{BRL}
$$

&emsp; The tax amount embedded in the final price can be calculated as the difference between the final price and the revenue before taxes:

$$
\text{Taxes (included)} = 114{,}534.86 - 97{,}354.63 = 17{,}180.23 \ \text{BRL}
$$




### 2.2.4. Final Project Price

&emsp; Considering that taxes are calculated **por dentro**, the final project price charged to the client already includes the tax component.

The final project price is therefore:

$$
\text{Final project price} = 114{,}534.86 \ \text{BRL}
$$

&emsp; For communication and negotiation purposes, this value can be rounded and presented as:

The proposed project price is approximately **115,000.00 BRL** (INTELI, 2025).

## 2.3. Recurring Infrastructure Costs

&emsp;When the project finishes and our company is no longer involved, the client still needs to keep the AWS infrastructure running in order to use the data warehouse and document-processing pipeline. These are predictable operational expenses that must be budgeted separately from the project price (AWS, 2025).

&emsp; The ongoing infrastructure consists of the same real-time processing server, real-time query server, nightly update server and private network with VPN. Their total monthly cost is 2,851.55 BRL. This leads to the following regular expenses:

$$
\text{Ongoing AWS monthly cost} = 2{,}851.55 \,\text{BRL}
$$

$$
\text{Ongoing AWS yearly cost} = 2{,}851.55 \times 12 = 34{,}218.60 \,\text{BRL}
$$


&emsp; The one-time investment of 5,000.00 BRL for the private local LLM server is part of the initial project budget and is not repeated after the implementation is finished.

The table below summarises the recurring infrastructure values:

| Metric                                   | Amount (BRL) |
|------------------------------------------|-------------:|
| Ongoing AWS monthly cost                 | 2,851.55     |
| Ongoing AWS yearly cost                  | 34,218.60    |

&emsp; These amounts represent the regular cost for SKZ Oberle to operate the solution after implementation. They ensure that new documents can be processed, that employees can query the data warehouse at any time and that all communication between systems happens inside a secure private network (SKZ, 2024).

---

# 3. Communication Plan

&emsp; The Communication Plan defines how information will flow between everyone involved in the SKZ Oberle Data Platform project (PMI, 2017). Its goal is to keep expectations aligned, reduce misunderstandings and ensure that decisions are taken with the same view of the project reality (KOTTER, 1996).

&emsp; To design this plan, the team used a visual canvas that organizes objectives, stakeholders, messages and channels in a single view (INTELI, 2025).

---

## 3.1. Stakeholders

&emsp; Stakeholders are people or groups that can influence the project or be affected by its results. In this project, we distinguish between **internal stakeholders** (from SKZ Oberle) and **external stakeholders** (from Inteli and the student team) (PMI, 2017).

### 3.1.1. Stakeholder groups

**Internal (SKZ Oberle)**  
- Executive Board: Marcio Tamura (Executive Director), Gustavo Prado (Financial Director), Adalberto Tamura (Operations Director), Aloisio Defensor (Operations Director – Portugal), Fernando Oberle (Technology Director).  
- SKZ’s responsible for Accounting – business representative and main contact for process and usability questions.  
- SKZ’s responsible for IT – technical reference for infrastructure, data and security topics.  
- Operational users – accountants, consultants and analysts who will use the Data Platform in their day-to-day work.

**External**  
- Inteli responsible persons – course and technical coordination (Hermano Peixoto and Afonso Brandão).  
- Project team NEXUS – development squad

### 3.1.2. Stakeholder summary

| Stakeholder / Group              | Category | Main interest | Expectations | Influence on decisions (1–5) |
|----------------------------------|----------|---------------|-------------|-----------------------------|
| Executive Board                  | Internal | Strategic impact of the Data Platform on risk, cost reduction and growth | Short, objective status updates with clear view of risks, benefits and investment decisions | 5 |
| SKZ’s responsible for Accounting | Internal | How the solution supports current processes and improves usability for internal teams | Visibility of features, limitations and open points that affect daily operations | 4 |
| SKZ’s responsible for IT         | Internal | Solution architecture, integration, security and scalability | Transparent technical decisions, documentation of the stack and performance indicators | 4 |
| Operational users                | Internal | Practical use of the platform and changes in daily routines | Simple explanations, practical training and support in the first weeks after go-live | 2 |
| Inteli responsible persons       | External | Alignment with academic goals, planning quality and learning outcomes | Evidence of planning, clean repositories and clarity about difficulties and lessons learned | 3 |
| NEXUS                            | External | Clear expectations, evaluation criteria and scope limits | Structured feedback, access to rubrics and confirmation that deliverables meet stakeholder needs | 3 |

This overview helps define which audiences require more structured and frequent communication (for example, Executive Board, SKZ’s responsible for Accounting and IT, and Inteli responsible persons) (KOTTER, 1996).

---

## 3.2. Key Messages

&emsp; Key messages are thematic blocks that guide what is communicated to each stakeholder group. They ensure that every contact reinforces the same ideas and avoids conflicting information (PMI, 2017).

**Executive management at SKZ**  
Focus: strategic results and overall progress.  
Examples of topics:
- Summary of how the Data Platform reduces manual work, centralises client information and supports compliance decisions.
- Main achievements of the last sprint, current risks and decisions needed for the next iterations (SKZ, 2024).

**SKZ Accounting leadership**  
Focus: processes, scope and impact on teams.  
Examples of topics:
- How the new workflows map to the existing routines of the accounting and consulting areas.
- Which parts of the process are already automated, which are still manual and where the team’s feedback is needed (SKZ, 2024).

**SKZ IT leadership**  
Focus: technical robustness, security and maintainability.  
Examples of topics:
- High-level picture of the pipeline (ingestion, transformation, storage and access layers) and how components interact (AWS, 2025).
- Security controls in AWS and on the private local LLM server, including access management and data protection assumptions (ISO, 2013).

**End users inside SKZ**  
Focus: practical use and benefits in everyday work.  
Examples of topics:
- How the platform makes it easier to find information about clients, deadlines and compliance status.
- What will change in their daily routine and how long training and initial support will be available (SKZ, 2024).

**Inteli coordination team**  
Focus: planning, delivery quality and learning outcomes.  
Examples of topics:
- How sprint goals, planned tasks and actual deliveries are documented and tracked (INTELI, 2025).
- Difficulties faced by the group and how they were addressed, to document learning for future classes (SCHWABER, 2004).

**NEXUS development squad**  
Focus: alignment inside the team and with stakeholders.  
Examples of topics:
- Confirmed scope for each sprint, responsibilities and expected outputs per member.
- Feedback received in reviews and how this feedback is translated into adjustments in the backlog (INTELI, 2025).

---

## 3.3. Communication Channels

&emsp; Different audiences require different formats and rhythms of communication (PMI, 2017). The table below summarises the channels, their main target groups and how often they are used (KOTTER, 1996).

| Channel | Target audience | Purpose | Frequency |
|--------|------------------|---------|-----------|
| SKZ internal email | Executive Board and operational users | Communicate key milestones, announce training sessions and document important decisions | Monthly or whenever a major milestone occurs |
| Sprint review meetings (online or in-person) | SKZ’s responsible for Accounting and IT, Executive Board (when available), Inteli responsible persons | Present features delivered in the sprint, collect feedback and agree on scope adjustments | Every two weeks |
| Squad working meetings | NEXUS, occasionally SKZ’s responsible for Accounting and IT | Clarify requirements, align technical details and resolve open questions | Weekly |
| Daily stand-ups / check-ins | NEXUS and, when needed, Inteli responsible persons | Synchronise activities, highlight blockers and share quick progress updates | On working days |
| Inteli Slack / messaging groups | External stakeholders and NEXUS | Quick exchanges of information, links and documents; informal coordination | Continuous |

---

## 3.4. Implementation Plan

&emsp; The implementation plan describes how the communication strategy will be applied throughout the four months of the project (SCHWABER, 2004).

| Activity | Goal | Responsible | Audience | Channel | Timing / Frequency |
|---------|------|-------------|----------|---------|--------------------|
| Kick-off meeting | Present overall scope, initial architecture sketch, roles and communication rules | NEXUS, SKZ’s responsible for Accounting and IT | Executive Board and key internal contacts | Online meeting with slide deck | Once, in the first project week |
| Sprint planning and review sessions | Define sprint goals and show completed work; adjust priorities based on feedback | NEXUS | SKZ’s responsible for Accounting and IT, Inteli responsible persons | Online meeting with shared board | Every two weeks |
| Mid-project alignment with Executive Board | Validate results obtained so far and confirm priorities for the remaining sprints | Product Owner and Experienced Developer | Executive Board | Presentation with Q&A | Once, around the middle of the project |
| User communication and training preparation | Inform users about upcoming changes, training format and timeline | SKZ’s responsible for Accounting and IT | Operational users | Internal email and simple explanatory material | Once, 3–4 weeks before go-live |
| User training workshops | Demonstrate the platform, simulate real tasks and answer questions | SKZ’s responsible for IT and NEXUS | Operational users | On-site or online workshops | 2–3 sessions around the go-live date |
| Project closing presentation | Present MVP, final architecture and main lessons learned; discuss possible next steps | NEXUS and SKZ’s responsible for Accounting | All internal and external stakeholders | Final sprint review, preferably in person | Once, at the end of the project |
| Post-go-live feedback collection | Measure satisfaction, collect suggestions and identify necessary improvements | SKZ’s responsible for Accounting and IT | Operational users and Executive Board | Online survey followed by email summary | Once, about one month after go-live |

---

## 3.5. Measures of Success

&emsp; To check whether the communication plan is working as intended, the following indicators will be monitored:

- **Resolution of questions**  
  At least 90% of questions raised during reviews, training sessions and emails are answered within two working days.

- **Stakeholder satisfaction**  
  Net Promoter Score (NPS) of 8.0 or higher in the survey applied after the first month of use of the Data Platform.

- **Participation in ceremonies**  
  More than 80% of invited key stakeholders attending sprint reviews and the final presentation.

- **Rework caused by miscommunication**  
  No more than one major rework event in the whole project directly linked to misunderstood requirements or unclear decisions.

- **Adoption by users**  
  At least 70% of the target user group accessing and using the Data Platform at least once per week in the first month after go-live.

&emsp; If the expected values are not reached, NEXUS and SKZ will re-evaluate the communication routines, content and channels (REICHELD, 2003). 

---

## 3.6. Feedback and Continuous Improvement

&emsp; Feedback is a central element of this Communication Plan. It will be collected and used through:

- comments, questions and suggestions raised in sprint reviews and workshops;
- short surveys sent to users and managers after training and after the first month of use;
- internal retrospectives within NEXUS to review what worked well and which adjustments are needed.

&emsp; Based on this feedback, the team will refine messages, adapt the level of detail for each audience and, when necessary, change the format or frequency of meetings (INTELI, 2025). In this way, communication remains dynamic and continues to support the adoption and long-term success of the SKZ Oberle Data Platform (KOTTER, 1996).

---

# 4. References

- AWS. Amazon EC2 – Virtual Server Hosting. Available at: https://aws.amazon.com/ec2/. Accessed on: 6 Nov. 2025.  
- CATHO. Catho Salários – Desenvolvedor de Software. Available at: https://www.catho.com.br/
. Accessed on: 6 Nov. 2025.
- GLASSDOOR. Glassdoor Salaries – Software Developer (Brazil). Available at: https://www.glassdoor.com/
. Accessed on: 6 Nov. 2025.
- INMON, William H. Building the Data Warehouse. 4. ed. Indianapolis: Wiley, 2005.  
- INTELI. Integrated Project – Big Data Integration, Management and Analysis Guidelines. Available at: https://inteli.edu.br/. Accessed on: 6 Nov. 2025.  
- ISO. ISO/IEC 27001:2013 – Information Security Management Systems. Geneva: International Organization for Standardization, 2013.  
- KIMBALL, Ralph. The Data Warehouse Toolkit: The Definitive Guide to Dimensional Modeling. 3. ed. Hoboken: Wiley, 2013.  
- KOTTER, John P. Leading Change. Boston: Harvard Business School Press, 1996.  
- MARR, Bernard. Data Strategy: How to Profit from a World of Big Data, Analytics and the Internet of Things. London: Kogan Page, 2017.  
- NIELSEN, Jakob. Usability Engineering. Boston: Academic Press, 1994.  
- OPENAI. GPT-4 Technical Report. 2023. Available at: https://openai.com/research/gpt-4. Accessed on: 6 Nov. 2025.  
- PMI. A Guide to the Project Management Body of Knowledge (PMBOK® Guide). 6. ed. Newtown Square: Project Management Institute, 2017.  
- REICHELD, Frederick F. The One Number You Need to Grow. Harvard Business Review, v. 81, n. 12, p. 46–54, 2003.  
- SCHWABER, Ken. Agile Project Management with Scrum. Redmond: Microsoft Press, 2004.  
- SKZ. SKZ Oberle – Internal Requirements and Project Briefing for Data Platform. Available at: https://skz-oberle.de/. Accessed on: 6 Nov. 2025.  
- SMITH, Ray. An Overview of the Tesseract OCR Engine. Proceedings of the Ninth International Conference on Document Analysis and Recognition (ICDAR), 2007. Available at: https://tesseract-ocr.github.io/. Accessed on: 6 Nov. 2025.  
